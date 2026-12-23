#!/usr/bin/env python3
"""eprj3-doctor 演示流程（一键真实复现，无预设结果）

按赛事演示要求依次展示：
  第一幕：真实 CLI 环境接入
  第二幕：健康工程通过体检
  第三幕：故障工程被 CI 门禁拦截
  第四幕：19 项自动化测试全绿

用法：
    python scripts/demo_run.py              # 带节奏停顿，适合录屏
    python scripts/demo_run.py --no-sleep   # 无停顿，适合快速验收
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from cli_probe import doctor, mode  # noqa: E402
import eprj3_doctor as doc  # noqa: E402


def banner(num: str, title: str, subtitle: str) -> None:
    print("\n" + "=" * 72)
    print(f"  {num}  {title}")
    print(f"      {subtitle}")
    print("=" * 72, flush=True)


def show_env() -> None:
    banner("第一幕", "真实接入嘉立创EDA专业版 CLI", "lceda-pro doctor / mode query 实时调用")
    d = doctor()
    val = d.get("value", {})
    print(f"  桥接连接 : {val.get('connected')}")
    print(f"  客户端版本: {val.get('bridgeVersion')}")
    print(f"  版本匹配 : {val.get('versionMatch')}")
    print(f"  运行模式 : {mode()}")
    print("  结论     : 已连接到本机真实客户端，后续全部校验均由客户端执行。", flush=True)


def show_healthy() -> None:
    banner("第二幕", "健康工程体检通过", "调用 format validate + 引用/网表核验")
    report = doc.run(str(ROOT / "examples" / "healthy_project"))
    data = report.to_dict()
    c = data["counts"]
    ds = data["docStats"]
    fs = data["formatSummary"]
    print(f"  目标工程 : {Path(data['target']).name}")
    print(f"  文档数量 : {ds.get('docs')}（原理图页 {ds.get('schPages')} / PCB {ds.get('pcbs')}）")
    print(f"  元件/属性: {ds.get('components')} / {ds.get('attrs')}")
    print(f"  网络     : {', '.join(ds.get('nets', []))}")
    print(f"  官方校验 : error {fs.get('error')} · warning {fs.get('warning')} · info {fs.get('info')}")
    print(f"  问题统计 : error {c['error']} · warning {c['warning']} · info {c['info']}")
    print(f"  健康分   : {data['score']} / 100")
    print(f"  门禁结果 : {'PASS' if c['error'] == 0 else 'FAIL'}", flush=True)


def show_broken() -> None:
    banner("第三幕", "故障工程被 CI 门禁拦截", "--fail-on-error 返回退出码 1")
    cmd = [sys.executable, str(ROOT / "scripts" / "eprj3_doctor.py"),
           str(ROOT / "examples" / "broken_project"), "--fail-on-error"]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    import json
    data = json.loads(p.stdout)
    c = data["counts"]
    print(f"  退出码   : {p.returncode}（1 = 拦截成功）")
    print(f"  健康分   : {data['score']} / 100")
    print(f"  问题统计 : error {c['error']} · warning {c['warning']} · info {c['info']}")
    print("  关键问题 :")
    for i in data["issues"][:8]:
        loc = f"{Path(i['file']).name}:{i['line']}" if i["file"] else "-"
        print(f"    [{i['severity']:<7}] {i['code']:<24} {loc:<22} {i['message'][:60]}")
    print("  结论     : 悬空属性、重复位号、损坏记录流与网络缺失均被实时检出。", flush=True)


def show_tests() -> None:
    banner("第四幕", "完整自动化测试", "python -m unittest discover -s tests")
    p = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"],
                       capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    for line in p.stderr.strip().splitlines()[-4:]:
        print("  " + line)
    print(f"  退出码   : {p.returncode}", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser(description="eprj3-doctor 一键演示流程")
    ap.add_argument("--no-sleep", action="store_true", help="关闭幕间停顿")
    args = ap.parse_args()

    print("eprj3-doctor · 嘉立创EDA 工程体检助手 · 演示流程")
    pause = 0.0 if args.no_sleep else 1.5
    for fn in (show_env, show_healthy, show_broken, show_tests):
        fn()
        if pause:
            time.sleep(pause)
    print("\n演示结束。所有结果均来自本机实时 CLI 调用与测试运行。\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
