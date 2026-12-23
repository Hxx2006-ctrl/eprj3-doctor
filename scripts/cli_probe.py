#!/usr/bin/env python3
"""嘉立创EDA 专业版 CLI 调用封装。

设计要点：
- 统一剥离 Electron 的 NODE_OPTIONS 警告行，保证只输出纯 JSON
- 统一校验顶层 ok 字段；invoke 场景需另行检查 value 中的业务结果
- 支持通过环境变量 LCEDA_PRO_EXE 指定可执行文件；默认从 PATH 查找 lceda-pro
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

NOISE_PREFIXES = ("[", "JLCEDA Pro", "EasyEDA Pro")


def find_cli(exe: str | None = None) -> str:
    candidates = [exe, os.environ.get("LCEDA_PRO_EXE"), shutil.which("lceda-pro"), shutil.which("easyeda-pro")]
    common = [
        r"C:\Program Files\lceda-pro\lceda-pro.exe",
        r"C:\Program Files\easyeda-pro\easyeda-pro.exe",
        r"D:\嘉立创\EDA\lceda-pro\lceda-pro.exe",
    ]
    candidates.extend(common)
    for c in candidates:
        if c and (Path(c).exists() or shutil.which(c)):
            return c
    raise FileNotFoundError("未找到 lceda-pro / easyeda-pro，请安装嘉立创EDA专业版 V4.1.70+ 或设置 LCEDA_PRO_EXE")


def run_cli(args: list[str], timeout: int = 120, exe: str | None = None) -> dict[str, Any]:
    """执行一条 CLI 命令并解析 JSON 响应。"""
    cmd = [find_cli(exe), *args]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    stdout = proc.stdout.strip()
    # 部分版本会因 Electron 单实例锁或 GUI 转发而输出非 JSON 文本
    start = stdout.find("{")
    if start == -1:
        raise RuntimeError(f"CLI 未返回 JSON (rc={proc.returncode}): {stdout[:800]} {proc.stderr[:300]}")
    try:
        payload = json.loads(stdout[start:])
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"CLI 响应 JSON 解析失败: {stdout[:800]}") from exc
    if not isinstance(payload, dict) or "ok" not in payload:
        raise RuntimeError(f"CLI 响应缺少顶层 ok 字段: {payload}")
    return payload


def doctor() -> dict[str, Any]:
    return run_cli(["doctor"])


def mode() -> str:
    return run_cli(["mode", "query"])["value"]["mode"]


def sessions() -> list[dict[str, Any]]:
    return run_cli(["session", "list"])["value"]


def api_search(keyword: str) -> dict[str, Any]:
    return run_cli(["doc", "api", "--search", keyword])["value"]


def validate_file(path: str | Path) -> dict[str, Any]:
    return run_cli(["format", "validate", "--file", str(path)])


def main() -> int:
    """快速体检：输出 CLI 版本、连接状态、运行模式、会话数与 API 检索示例。"""
    d = doctor()
    if not d["ok"] or not d["value"].get("connected"):
        print(json.dumps({"ok": False, "stage": "doctor", "raw": d}, ensure_ascii=False, indent=2))
        return 1
    info = {
        "ok": True,
        "bridgeVersion": d["value"].get("bridgeVersion"),
        "mode": mode(),
        "sessions": [
            {"sessionId": s["sessionId"], "status": s["status"], "origin": s["origin"], "path": s["path"]}
            for s in sessions()
        ],
        "drcApiMatches": api_search("drc").get("total"),
    }
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        sys.exit(1)
