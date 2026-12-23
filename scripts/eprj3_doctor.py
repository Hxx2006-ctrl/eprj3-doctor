#!/usr/bin/env python3
"""eprj3-doctor · 嘉立创EDA 工程体检助手（工具生态赛道参赛作品）

真实接入方式（不使用任何预设结果）：
1. `lceda-pro doctor` / `mode query` / `session list` —— 编辑器环境与桥接体检
2. `lceda-pro format validate --file <doc>` —— 调用客户端内置校验器检查 DOCHEAD 记录流
3. 解析 .eprj3 文档记录流，做引用完整性、元件属性与网表一致性核验
4. 可选：`lceda-pro invoke --session <id> --code-file <js>` 调用 eda.pcb_Drc.checkDetailed
   获取编辑器真实 DRC 结果（无会话时明确标记 skipped，绝不伪造）

用法：
    python scripts/eprj3_doctor.py <工程目录或单个文档文件> [--json out.json] [--md out.md] [--session ID] [--fail-on-error]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cli_probe import doctor, mode, run_cli, sessions, validate_file  # noqa: E402

DOC_EXTENSIONS = {".esch2", ".epcb2", ".epan2", ".ecfg", ".esch", ".epcb"}
SEVERITY_ORDER = {"error": 0, "warning": 1, "info": 2}

DRC_JS = r"""
const result = await eda.pcb_Drc.checkDetailed({});
return {
  state: result?.state ?? null,
  totalCount: result?.totalCount ?? null,
  failedItems: result?.failedItems ?? null,
  groups: result?.groups ?? [],
  violations: (result?.violations ?? []).map(v => ({
    ruleName: v.ruleName,
    errorType: v.errorType,
    layerIds: v.layerIds,
    position: v.position,
    explanation: v.explanation,
    obj1: v.obj1,
    obj2: v.obj2
  }))
};
"""


@dataclass
class Issue:
    severity: str
    code: str
    message: str
    source: str
    file: str = ""
    line: int = 0
    hint: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "severity": self.severity,
            "code": self.code,
            "message": self.message,
            "source": self.source,
            "file": self.file,
            "line": self.line,
            "hint": self.hint,
        }


@dataclass
class Record:
    shell: dict[str, Any]
    body: dict[str, Any]
    line: int
    file: str


@dataclass
class Report:
    target: str
    checked_at: str
    env: dict[str, Any] = field(default_factory=dict)
    files: list[dict[str, Any]] = field(default_factory=list)
    format_summary: dict[str, int] = field(default_factory=dict)
    doc_stats: dict[str, Any] = field(default_factory=dict)
    issues: list[Issue] = field(default_factory=list)
    drc: dict[str, Any] = field(default_factory=dict)
    score: int = 100

    def add(self, issue: Issue) -> None:
        self.issues.append(issue)

    def to_dict(self) -> dict[str, Any]:
        issues = sorted(self.issues, key=lambda i: (SEVERITY_ORDER.get(i.severity, 9), i.code, i.file))
        return {
            "tool": "eprj3-doctor",
            "version": "0.1.0",
            "target": self.target,
            "checkedAt": self.checked_at,
            "env": self.env,
            "files": self.files,
            "formatSummary": self.format_summary,
            "docStats": self.doc_stats,
            "drc": self.drc,
            "score": self.score,
            "counts": {
                "error": sum(1 for i in issues if i.severity == "error"),
                "warning": sum(1 for i in issues if i.severity == "warning"),
                "info": sum(1 for i in issues if i.severity == "info"),
            },
            "issues": [i.to_dict() for i in issues],
        }


def discover_doc_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    if not target.is_dir():
        raise FileNotFoundError(f"目标不存在: {target}")
    return sorted(p for p in target.rglob("*") if p.is_file() and p.suffix.lower() in DOC_EXTENSIONS)


def parse_record_stream(text: str, file: str) -> list[Record]:
    """解析 eprj3 DOCHEAD 记录流：每行形如 {"type":"...","id":"..."}||{...}|"""
    out: list[Record] = []
    for line_no, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if line.endswith("|"):
            line = line[:-1]
        if "||" not in line:
            out.append(Record({"type": "MALFORMED"}, {"raw": line[:200]}, line_no, file))
            continue
        shell_s, body_s = line.split("||", 1)
        try:
            shell = json.loads(shell_s)
            body = json.loads(body_s)
        except json.JSONDecodeError:
            out.append(Record({"type": "MALFORMED"}, {"raw": line[:200]}, line_no, file))
            continue
        if not isinstance(shell, dict) or not isinstance(body, dict):
            out.append(Record({"type": "MALFORMED"}, {"raw": line[:200]}, line_no, file))
            continue
        out.append(Record(shell, body, line_no, file))
    return out


def check_env(report: Report) -> None:
    try:
        d = doctor()
        val = d.get("value", {})
        report.env = {
            "connected": bool(val.get("connected")),
            "bridgeVersion": val.get("bridgeVersion"),
            "versionMatch": val.get("versionMatch"),
            "mode": mode(),
            "sessions": len(sessions()),
        }
        if not report.env["connected"]:
            report.add(Issue("error", "CLI_NOT_CONNECTED", "嘉立创EDA 客户端桥接未连接，请启动专业版客户端", "env"))
        ver = str(val.get("bridgeVersion") or "0.0.0")
        parts = [int(x) for x in ver.split(".")[:3]]
        if tuple(parts) < (4, 1, 70):
            report.add(Issue("error", "CLI_TOO_OLD", f"客户端版本 {ver} 低于 CLI 要求 4.1.70", "env"))
    except Exception as exc:  # noqa: BLE001
        report.env = {"connected": False, "error": str(exc)}
        report.add(Issue("error", "CLI_UNAVAILABLE", f"无法调用 lceda-pro: {exc}", "env"))


def check_format(report: Report, files: list[Path]) -> dict[tuple[str, str, str], list[Record]]:
    records_by_file: dict[tuple[str, str, str], list[Record]] = {}
    total = {"error": 0, "warning": 0, "info": 0}
    for path in files:
        rel = str(path)
        try:
            res = validate_file(path)
        except Exception as exc:  # noqa: BLE001
            report.add(Issue("error", "VALIDATE_CALL_FAILED", f"调用 format validate 失败: {exc}", "format", rel))
            report.files.append({"file": rel, "ok": False, "summary": None})
            continue
        val = res.get("value", {})
        summary = val.get("summary", {}) or {}
        total["error"] += int(summary.get("error", 0))
        total["warning"] += int(summary.get("warning", 0))
        total["info"] += int(summary.get("info", 0))
        report.files.append({
            "file": rel,
            "ok": bool(res.get("ok")) and bool(val.get("ok")),
            "records": (val.get("input") or {}).get("records"),
            "docs": val.get("docs", []),
            "summary": summary,
        })
        for p in val.get("problems", []) or []:
            sev = p.get("severity", "info")
            if sev not in SEVERITY_ORDER:
                sev = "info"
            report.add(Issue(
                severity=sev,
                code=str(p.get("code", "FORMAT_PROBLEM")),
                message=str(p.get("message", "")),
                source="format",
                file=rel,
                line=int(p.get("fileLine") or 0),
                hint=str(p.get("hint") or ""),
            ))
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = path.read_text(encoding="utf-8", errors="replace")
        recs = parse_record_stream(text, rel)
        for r in recs:
            if r.shell.get("type") == "DOCHEAD":
                key = (rel, str(r.body.get("uuid", "")), str(r.body.get("docType", "")))
                records_by_file[key] = recs
                break
    report.format_summary = total
    return records_by_file


def normalize_net(name: str) -> str:
    """按官方语义：~ 是低有效上划线标记，网络名比较需按带 ~ 原文；此处仅去首尾空白。"""
    return name.strip()


def check_integrity(report: Report, records_by_file: dict[tuple[str, str, str], list[Record]]) -> None:
    doc_uuids = {uuid for (_, uuid, _) in records_by_file if uuid}
    doc_types: dict[str, str] = {uuid: dtype for (_, uuid, dtype) in records_by_file if uuid}
    sch_nets: set[str] = set()
    pcb_nets: set[str] = set()
    stats: dict[str, Any] = {"docs": 0, "schPages": 0, "pcbs": 0, "components": 0, "attrs": 0, "nets": set()}

    for (_file, uuid, dtype), recs in records_by_file.items():
        stats["docs"] += 1
        if dtype == "SCH_PAGE":
            stats["schPages"] += 1
        if dtype == "PCB":
            stats["pcbs"] += 1
        rel = recs[0].file
        element_ids = {str(r.shell.get("id")) for r in recs if r.shell.get("id")}
        part_ids = {str(r.body.get("partId")) for r in recs if r.body.get("partId")}
        host_ids = element_ids | part_ids
        attrs_by_parent: dict[str, list[Record]] = {}

        for r in recs:
            t = str(r.shell.get("type"))
            if t == "META":
                for ref_key in ("schematic", "board"):
                    ref = r.body.get(ref_key)
                    if ref and ref not in doc_uuids:
                        report.add(Issue(
                            "warning", "CROSS_DOC_REF_MISSING",
                            f"META.{ref_key}={ref} 指向工程内不存在的文档",
                            "integrity", rel, r.line,
                            "检查工程是否缺少对应的原理图/板子文档，或该文档已损坏。",
                        ))
            elif t == "COMPONENT":
                stats["components"] += 1
            elif t == "ATTR":
                stats["attrs"] += 1
                parent = str(r.body.get("parentId") or "")
                attrs_by_parent.setdefault(parent, []).append(r)
                if parent and parent not in host_ids:
                    report.add(Issue(
                        "error", "DANGLING_ATTR",
                        f"ATTR({r.shell.get('id')}) 的 parentId={parent} 没有对应宿主图元",
                        "integrity", rel, r.line,
                        "COMPONENT 与 ATTR 必须同生命周期；悬空属性会导致位号或网络名丢失。",
                    ))
                key = str(r.body.get("key") or "")
                val = str(r.body.get("value") or "")
                if key == "NET":
                    if val:
                        sch_nets.add(normalize_net(val))
                    else:
                        report.add(Issue("warning", "EMPTY_NET_NAME", "存在空网络名的 ATTR", "integrity", rel, r.line))
            elif t == "NET" and dtype == "PCB":
                # 官方 TNet：网络名在键式行 id ["NET","网络名"] 中，而非 body.name
                rid = r.shell.get("id")
                n = None
                if isinstance(rid, str) and rid.startswith("["):
                    try:
                        parts = json.loads(rid)
                        if isinstance(parts, list) and len(parts) >= 2:
                            n = parts[1]
                    except json.JSONDecodeError:
                        pass
                n = n or r.body.get("name")
                if n:
                    pcb_nets.add(normalize_net(str(n)))
            elif t == "MALFORMED":
                report.add(Issue("error", "MALFORMED_RECORD", "记录流中存在无法解析的行", "integrity", rel, r.line))

        designators: dict[str, int] = {}
        for r in recs:
            if str(r.shell.get("type")) == "COMPONENT":
                cid = str(r.shell.get("id"))
                c_attrs = attrs_by_parent.get(cid, [])
                kv = {str(a.body.get("key")): str(a.body.get("value") or "") for a in c_attrs}
                des = kv.get("Designator", "").strip()
                if not des:
                    report.add(Issue("warning", "MISSING_DESIGNATOR", f"元件 {cid} 缺少 Designator 位号", "integrity", rel, r.line))
                else:
                    designators[des] = designators.get(des, 0) + 1
                if not kv.get("Supplier Part", "").strip():
                    report.add(Issue("info", "MISSING_LCSC_PART", f"元件 {des or cid} 未填写 Supplier Part（立创编号）", "integrity", rel, r.line))
        for des, cnt in designators.items():
            if cnt > 1:
                report.add(Issue("error", "DUPLICATE_DESIGNATOR", f"位号 {des} 重复出现 {cnt} 次", "integrity", rel))

    if sch_nets and pcb_nets:
        missing_in_pcb = sorted(sch_nets - pcb_nets)
        missing_in_sch = sorted(pcb_nets - sch_nets)
        for n in missing_in_pcb:
            report.add(Issue("warning", "NET_MISSING_IN_PCB", f"原理图网络 {n} 未在 PCB 网络配置中出现", "integrity",
                             hint="前瞻性静态提示：请以编辑器工程网络表为准，确认是否已执行导入变更。"))
        for n in missing_in_sch:
            report.add(Issue("info", "NET_MISSING_IN_SCH", f"PCB 网络 {n} 未在原理图网络标签中出现", "integrity",
                             hint="可能是 PCB 侧手动新建的网络或已删除的原理图标签残留。"))
    stats["nets"] = sorted(sch_nets | pcb_nets)
    stats["schNets"] = sorted(sch_nets)
    stats["pcbNets"] = sorted(pcb_nets)
    report.doc_stats = stats


def check_drc(report: Report, session: str | None) -> None:
    if not session:
        report.drc = {"status": "skipped", "reason": "未提供 --session；需要已打开目标工程的编辑器会话才能执行真实 DRC"}
        return
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8", newline="\n") as f:
            f.write(DRC_JS)
            js_path = f.name
        res = run_cli(["invoke", "--session", session, "--code-file", js_path], timeout=180)
        Path(js_path).unlink(missing_ok=True)
        if not res.get("ok"):
            report.drc = {"status": "error", "raw": res}
            report.add(Issue("error", "DRC_CALL_FAILED", f"DRC 调用失败: {res.get('error')}", "drc"))
            return
        val = res.get("value", {})
        if not isinstance(val, dict) or "state" not in val:
            report.drc = {"status": "error", "raw": val}
            report.add(Issue("error", "DRC_BAD_RESULT", "DRC 返回结果缺少 state 字段", "drc"))
            return
        report.drc = {"status": "ok", "session": session, **val}
        for v in val.get("violations", []) or []:
            report.add(Issue("error", "DRC_VIOLATION",
                             f"{v.get('ruleName') or v.get('errorType')}: {v.get('explanation') or ''}",
                             "drc", hint=f"obj1={v.get('obj1')} obj2={v.get('obj2')}"))
    except Exception as exc:  # noqa: BLE001
        report.drc = {"status": "error", "error": str(exc)}
        report.add(Issue("error", "DRC_CALL_FAILED", f"DRC 执行异常: {exc}", "drc"))


def compute_score(report: Report) -> int:
    counts = {
        "error": sum(1 for i in report.issues if i.severity == "error"),
        "warning": sum(1 for i in report.issues if i.severity == "warning"),
        "info": sum(1 for i in report.issues if i.severity == "info"),
    }
    return max(0, 100 - counts["error"] * 15 - counts["warning"] * 4 - counts["info"])


def render_markdown(data: dict[str, Any]) -> str:
    counts = data["counts"]
    lines = [
        "# eprj3-doctor 工程体检报告",
        "",
        f"- 目标：`{data['target']}`",
        f"- 检查时间：{data['checkedAt']}",
        f"- 健康分：**{data['score']} / 100**（error {counts['error']} · warning {counts['warning']} · info {counts['info']}）",
        "",
        "## 环境",
        "",
        "```json",
        json.dumps(data["env"], ensure_ascii=False, indent=2),
        "```",
        "",
        "## 文档概览",
        "",
        f"- 文档数：{data['docStats'].get('docs', 0)}；原理图页：{data['docStats'].get('schPages', 0)}；PCB：{data['docStats'].get('pcbs', 0)}",
        f"- 元件：{data['docStats'].get('components', 0)}；属性：{data['docStats'].get('attrs', 0)}；网络：{len(data['docStats'].get('nets', []))}",
        f"- 官方格式校验问题：error {data['formatSummary'].get('error', 0)} · warning {data['formatSummary'].get('warning', 0)} · info {data['formatSummary'].get('info', 0)}",
        "",
        "## 问题清单",
        "",
    ]
    if not data["issues"]:
        lines.append("未发现问题。")
    else:
        lines.append("| 级别 | 代码 | 来源 | 文件:行 | 说明 |")
        lines.append("|---|---|---|---|---|")
        for i in data["issues"]:
            loc = f"{Path(i['file']).name}:{i['line']}" if i["file"] else "-"
            msg = i["message"].replace("|", "\\|")
            lines.append(f"| {i['severity']} | `{i['code']}` | {i['source']} | {loc} | {msg} |")
    lines += ["", "## DRC", "", "```json", json.dumps(data["drc"], ensure_ascii=False, indent=2), "```", ""]
    return "\n".join(lines)


def run(target: str, session: str | None = None) -> Report:
    path = Path(target).resolve()
    report = Report(target=str(path), checked_at=dt.datetime.now().astimezone().isoformat(timespec="seconds"))
    check_env(report)
    files = discover_doc_files(path)
    if not files:
        report.add(Issue("error", "NO_DOC_FILES", "目标中未找到 eprj3 文档文件（.esch2/.epcb2/.epan2/.ecfg）", "discovery"))
    else:
        records_by_file = check_format(report, files)
        check_integrity(report, records_by_file)
    check_drc(report, session)
    report.score = compute_score(report)
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="eprj3-doctor · 嘉立创EDA 工程体检助手")
    ap.add_argument("target", help=".eprj3 工程目录或单个 DOCHEAD 文档文件")
    ap.add_argument("--json", help="输出 JSON 报告路径")
    ap.add_argument("--md", help="输出 Markdown 报告路径")
    ap.add_argument("--session", help="可选：已打开目标工程的 lceda-pro sessionId，用于执行真实 DRC")
    ap.add_argument("--fail-on-error", action="store_true", help="存在 error 时返回退出码 1（CI 门禁）")
    args = ap.parse_args(argv)
    try:
        report = run(args.target, args.session)
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        return 2
    data = report.to_dict()
    data["ok"] = data["counts"]["error"] == 0
    if args.json:
        Path(args.json).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.md:
        Path(args.md).write_text(render_markdown(data), encoding="utf-8")
    print(json.dumps(data, ensure_ascii=False, indent=2))
    if args.fail_on_error and not data["ok"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
