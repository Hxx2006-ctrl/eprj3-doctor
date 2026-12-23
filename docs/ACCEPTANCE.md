# 目标验收表（赛事强制要求）

> 项目：eprj3-doctor · 嘉立创EDA 工程体检助手 · 工具生态赛道

## 一、赛事合规验收

| 编号 | 赛事要求 | 验收标准 | 验证方式 | 状态 |
|---|---|---|---|---|
| A1 | 原创开发 | 2026-12-03 之后新立项，非已有成品 | `devlog/` 从启动日起连续记录 + Git 时间线 | 已完成（2026-12-23 启动） |
| A2 | 真实接入 | 实质调用 `lceda-pro` CLI 或读写 `.eprj3` 工程数据，禁止预设结果 | `format validate` / `doctor` / `invoke` 实时调用，19 项测试验证 | 已达成 |
| A3 | 实际可用 | 具备真实功能，按 README 可复现 | `python -m unittest discover -s tests -v` 19/19 通过 | 已达成 |
| A4 | 开源交付 | GitHub 公开仓库 + 中文 README + 本验收表 + ≥3 个可运行测试 | https://github.com/Hxx2006-ctrl/eprj3-doctor （30 个文件，6 个测试文件 / 19 项测试） | 已达成 |
| A5 | 完整演示 | 演示视频展示使用场景、实际操作与运行结果 | `docs/DEMO.md` 分镜脚本 + `scripts/demo_run.py` 一键真实复现；视频待录制 | 素材就绪，待录屏 |
| A6 | 连续开发记录 | 保留从启动阶段起的真实、连续记录 | `devlog/` 每日追加 | 进行中 |

## 二、项目功能验收

| 编号 | 立项目标 | 可量化指标 | 对应测试案例 | 状态 |
|---|---|---|---|---|
| F1 | CLI 环境与版本门槛检查 | 准确识别 bridgeVersion、connected、mode | `test_01_cli_health.py`（3 项） | 已通过 |
| F2 | 渐进查询真实 API / 格式规范 | 不凭记忆猜测，运行时查询 `doc api`/`doc format` | `test_02_doc_api.py`（3 项） | 已通过 |
| F3 | 官方 format validate 通道 | 正确解析双层 `ok` 与 `value.summary`/`problems` | `test_03_format_validate.py`（2 项） | 已通过 |
| F4 | 健康工程通过体检 | 4 文档全通过、0 error / 0 warning、健康分 ≥80 | `test_04_healthy_project.py`（4 项） | 已通过 |
| F5 | 故障工程问题检出 | 检出悬空属性、重复位号、损坏 JSON、网络缺失 | `test_05_broken_project.py`（5 项） | 已通过 |
| F6 | CI 门禁与报告导出 | `--fail-on-error` 退出码正确；JSON/MD 报告完整 | `test_06_cli_gate.py`（2 项） | 已通过 |
| F7 | 可选真实 DRC 检查 | 传入 `--session` 时调用 `PCB_Drc.checkDetailed` 并汇总违规 | 需打开目标工程会话后实测 | 待实测 |

## 三、赛道专项

- 赛道：**工具生态赛道**（规则：须实质接入嘉立创EDA CLI 或 `.eprj3` 工程数据；模型按需接入）
- 模型接入：不需要（作品为确定性工程体检工具，避免模型不稳定导致的复现困难）
- 测试数据工程：`examples/healthy_project` 与 `examples/broken_project`，由 `scripts/make_fixtures.py` 按 `doc format` 真实 schema 生成

## 四、关键时间节点

| 事项 | 日期 | 状态 |
|---|---|---|
| 报名立项 & 作品提交窗口 | 2026-12-03 — 2027-02-12 | 开放中 |
| 本机开发启动 | 2026-12-23 | 已完成 |
| 核心功能与 19 项测试 | 2026-12-23 | 已完成 |
| 报名立项提交 | 建议 2026-12-31 前 | 待办 |
| GitHub 公开仓库 | 2026-12-23 | 已完成 |
| 演示视频录制与提交 | 建议 2027-01-20 前 | 脚本就绪，待录屏 |
| 最终提交（留 1 周缓冲） | 建议 2027-02-05 前 | 待办 |
