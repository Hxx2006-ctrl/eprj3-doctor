# eprj3-doctor · 嘉立创EDA 工程体检助手

> 参赛项目：嘉立创EDA「AI驱动硬件开发工具生态热身赛」· **工具生态赛道**
> 状态：核心功能已实现并通过 19 项自动化测试；已开源至 https://github.com/Hxx2006-ctrl/eprj3-doctor
> 报名与提交窗口：2026-12-03 — 2027-02-12

## 解决什么问题

AI Agent 或脚本直接生成 / 修改 `.eprj3` 工程时，经常出现**格式合法但工程不完整**的隐患：属性悬空、位号重复、元件缺立创编号、原理图与 PCB 网络不一致、记录流损坏。这些问题在编辑器里往往要打开工程逐项排查，也容易被自动化流程静默吞掉。

`eprj3-doctor` 在打开工程之前做一次**真实、可复现、可接入 CI 的体检**，一次输出结构化体检报告与健康分，把隐患挡在下游之前。

## 真实接入方式（无预设结果）

| 能力 | 接入方式 |
|---|---|
| 编辑器环境体检 | `lceda-pro doctor`、`mode query`、`session list` |
| 官方格式校验 | 对工程内每个 `.esch2` / `.epcb2` / `.epan2` / `.ecfg` 调用 `lceda-pro format validate --file`，读取 `value.ok` / `value.summary` / `value.problems` |
| 引用与网表核验 | 解析 DOCHEAD 记录流，检查悬空 `ATTR.parentId`、跨文档引用、重复/缺失位号、缺立创编号、原理图/PCB 网络一致性 |
| 可选 DRC 深度检查 | 传入 `--session <id>` 时通过 `lceda-pro invoke --code-file` 调用 `eda.pcb_Drc.checkDetailed({})` 获取真实违规项；未提供会话时明确标记 `skipped` |

> 所有结论均来自本机实时 CLI 调用与记录流解析；不使用任何预设结果或硬编码样例判定。

## 环境要求

- Windows / macOS / Linux，已安装 **嘉立创EDA专业版桌面客户端 V4.1.70+**（本机实测 V4.1.128）
- `lceda-pro` 命令可用（默认在 PATH；或设置 `LCEDA_PRO_EXE` 指向可执行文件）
- Python 3.10+（仅标准库，无第三方依赖）

## 快速开始

```bash
# 1. 生成符合官方 schema 的健康 / 故障示例工程
python scripts/make_fixtures.py

# 2. 对健康工程体检
python scripts/eprj3_doctor.py examples/healthy_project --json report.json --md report.md

# 3. 对故障工程体检并作为 CI 门禁（存在 error 时退出码 1）
python scripts/eprj3_doctor.py examples/broken_project --fail-on-error

# 4. 可选：接入已打开目标工程的编辑器会话执行真实 DRC
python scripts/eprj3_doctor.py <工程目录> --session <sessionId>

# 5. 运行全部 19 项测试
python -m unittest discover -s tests -v

# 6. 一键演示流程（健康通过 → 故障拦截 → 测试全绿）
python scripts/demo_run.py
```

## 目录结构

```
├── README.md                     # 中文项目说明
├── docs/
│   ├── ACCEPTANCE.md             # 目标验收表
│   ├── DEMO.md                   # 演示视频脚本与录屏说明
│   └── CLI_ENV.md                # 本机 CLI 环境实测与避坑记录
├── scripts/
│   ├── cli_probe.py              # CLI 调用封装（双层 ok 校验）
│   ├── eprj3_doctor.py           # 体检助手核心实现
│   ├── demo_run.py               # 一键演示流程（真实复现）
│   └── make_fixtures.py          # 示例工程生成器
├── tests/                        # 6 个测试文件 / 19 个可运行测试案例
├── examples/                     # 健康、故障示例工程与体检报告样例
└── devlog/                       # 从启动日起的连续开发记录
```

## 体检规则一览

| 代码 | 级别 | 来源 | 含义 |
|---|---|---|---|
| `CLI_NOT_CONNECTED` / `CLI_TOO_OLD` | error | env | 客户端未连接或版本不足 |
| 官方 `format validate` 全部问题 | error/warning/info | format | 客户端内置 DOCHEAD 记录流与 schema 校验 |
| `DANGLING_ATTR` | error | integrity | `ATTR.parentId` 指向不存在的宿主图元 |
| `DUPLICATE_DESIGNATOR` | error | integrity | 元件位号重复 |
| `MALFORMED_RECORD` | error | integrity | 记录流存在无法解析的行 |
| `CROSS_DOC_REF_MISSING` | warning | integrity | `META.schematic` / `META.board` 指向缺失文档 |
| `MISSING_DESIGNATOR` | warning | integrity | 元件缺少位号 |
| `NET_MISSING_IN_PCB` | warning | integrity | 原理图网络未出现在 PCB 网络配置中 |
| `NET_MISSING_IN_SCH` | info | integrity | PCB 网络未出现在原理图网络标签中 |
| `MISSING_LCSC_PART` | info | integrity | 元件未填写 Supplier Part（立创编号） |
| `DRC_VIOLATION` | error | drc | 编辑器真实 DRC 违规项（需 `--session`） |

## 示例结果

- `examples/healthy_report.md`：健康分 93，0 error / 0 warning，4 个文档全部通过官方校验
- `examples/broken_report.md`：健康分 0，检出 6 个 error 与 2 个 warning（含悬空属性、重复位号、损坏 JSON、网络缺失）

## 复现与验收

- 验收表：[`docs/ACCEPTANCE.md`](docs/ACCEPTANCE.md)
- 演示脚本与录屏说明：[`docs/DEMO.md`](docs/DEMO.md)

## 许可

MIT，详见 [`LICENSE`](LICENSE)。
