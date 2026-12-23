# 本机嘉立创EDA CLI 环境核验记录

> 核验时间：2026-12-23（Windows，WorkBuddy 环境）
> 所有结论均来自本机实测，非文档推测。

## 环境事实

| 项目 | 实测值 |
|---|---|
| 可执行文件 | `D:\嘉立创\EDA\lceda-pro\lceda-pro.exe`（已在 PATH：`lceda-pro`） |
| 客户端版本 | `JLCEDA Pro 4.1.128.eafc08c8`（≥ 赛事要求的 4.1.70） |
| `lceda-pro doctor` | `ok: true`, `connected: true`, `bridgeVersion: 4.1.128.eafc08c8`, `versionMatch: true`, `resultChannel: true` |
| 运行模式 | `ONLINE`（在线模式不可由 CLI 切回 half_offline / offline） |
| 现有会话 | 1 个 `origin: user` 的 GUI 会话，`status: alive`，`path: null` |
| MCP 支持 | `lceda-pro --mcp stdio` / `lceda-pro --mcp http --port 3030 [--token ...]` |
| 配套工具 | Python 3.13.14、Node v22.23.4、Git 2.55.0.windows.3 |

## 关键能力（已实测命令）

- `lceda-pro --help` / `lceda-pro --search <关键词>`：命令树与模糊检索
- `lceda-pro doctor` / `mode query` / `session list|close|abort`：端点、模式、会话管理
- `lceda-pro open [--path <.eprj3>] [--headless true]`：打开工程并返回 sessionId；`.eprj3` 文件夹工程与编辑器双向同步
- `lceda-pro invoke --session <id> --code-file <js>`：在编辑器内执行 JS 调用扩展 API；**`ok: true` 仅代表代码执行，业务结果必须再查 `value`**
- `lceda-pro functions`：列出会话可用扩展
- `lceda-pro doc api [--class-name X] [--method-name Y] [--search K]`：渐进查询 `eda` 命名空间 API
- `lceda-pro doc format [--class-name X] [--search K]`：渐进查询 `.eprj3` 设计文件格式
- `lceda-pro format validate --file <path>`：校验完整 `.eprj3` 源文件（结构、JSON、文档头、必填字段、跨原子引用与分组）
- `lceda-pro --mcp stdio|http`：以 MCP Server 模式运行，可被 AI Agent 直接工具化调用

实测 `doc api --search drc` 返回 10 项，含 `PCB_Drc`（check / checkDetailed / getDrcResult / startRealTimeDrc 等）与 `SCH_Drc`（check）。

## 已知坑位（务必遵守）

1. **PowerShell 捕获不到 stdout**：需用 `| Out-String` 或改用 Bash / Python subprocess（本项目封装在 `scripts/cli_probe.py`）。
2. **Electron 噪声行**：命令输出首行可能有 `NODE_OPTIONS` 报错，解析 JSON 时从第一个 `{` 截取。
2b. **双层 ok 语义（实测）**：`format validate` 对非法 `.esch2` 返回顶层 `ok: true`、但 `value.ok: false`、`value.summary.error: 1`、`value.problems[0].code: UNSUPPORTED_FORMAT`。任何命令都必须先查顶层 `ok`，再查 `value` 内的业务结果；把 `value.ok` / `value.summary` 作为验收断言。另注意校验器只接受 DOCHEAD 记录流（`.esch2`/`.epcb2`/`.epan2`/`.ecfg` 或整工程导出），`.eprj3` 文件夹清单索引本身不在校验范围内。
3. **Windows `--code` 约 32 KB 上限**：长脚本一律用 `--code-file`。
4. **路径用正斜杠或短英文路径**：避免中文/空格路径与反斜杠转义问题。
5. **ONLINE 模式不可切回**：但本地 `.eprj3` 工程仍可通过 `open --path` 操作；不要依赖 `mode switch` 改变在线状态。
6. **单实例锁**：若命令只打印版本表并提示 `exit by single instance lock`，关闭多余客户端窗口后重试。
7. **双向同步**：开发期间不要重命名/移动工程目录，也不要手工改正在编辑器中打开的工程文件。
8. **不要凭记忆猜 API**：每次调用前用 `doc api --search` / `--class-name` 查本机真实签名。

## 官方文档

- CLI 指南：https://prodocs.lceda.cn/cn/api/guide/cli.html
- For AI 命令行客户端文档：https://prodocs.lceda.cn/docs/cli-for-ai.md
- 扩展 API 参考：https://prodocs.lceda.cn/cn/api/reference/pro-api.html
- 官方 CLI Skill 仓库：https://github.com/easyeda/easyeda-cli-skill
