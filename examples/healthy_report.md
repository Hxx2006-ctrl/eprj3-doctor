# eprj3-doctor 工程体检报告

- 目标：`C:\Users\Hxx2006\WorkBuddy\2026-12-23-17-31-15\jlc-eda-ai-contest\examples\healthy_project`
- 检查时间：2026-12-23T18:09:46+08:00
- 健康分：**93 / 100**（error 0 · warning 0 · info 7）

## 环境

```json
{
  "connected": true,
  "bridgeVersion": "4.1.128.eafc08c8",
  "versionMatch": true,
  "mode": "HALF_OFFLINE",
  "sessions": 2
}
```

## 文档概览

- 文档数：4；原理图页：1；PCB：1
- 元件：3；属性：9；网络：2
- 官方格式校验问题：error 0 · warning 0 · info 7

## 问题清单

| 级别 | 代码 | 来源 | 文件:行 | 说明 |
|---|---|---|---|---|
| info | `REF_UNVERIFIABLE` | format | pcb_main.epcb2:2 | META.board="3344556677889900" 指向工程内另一份文档；本文件不含该文档，无法校验 |
| info | `REF_UNVERIFIABLE` | format | pcb_main.epcb2:2 | META.parent="3344556677889900" 指向工程内另一份文档；本文件不含该文档，无法校验 |
| info | `REF_UNVERIFIABLE` | format | sch_container.esch2:2 | META.board="3344556677889900" 指向工程内另一份文档；本文件不含该文档，无法校验 |
| info | `REF_UNVERIFIABLE` | format | sch_main.esch2:2 | META.schematic="1122334455667788" 指向工程内另一份文档；本文件不含该文档，无法校验 |
| info | `REF_UNVERIFIABLE` | format | sch_main.esch2:4 | COMPONENT.partId="ie1" 指向的 PART 行在关联的 SYMBOL 文档里；本文件不含该文档，无法校验 |
| info | `REF_UNVERIFIABLE` | format | sch_main.esch2:8 | COMPONENT.partId="ie1" 指向的 PART 行在关联的 SYMBOL 文档里；本文件不含该文档，无法校验 |
| info | `REF_UNVERIFIABLE` | format | sch_main.esch2:12 | COMPONENT.partId="ie1" 指向的 PART 行在关联的 SYMBOL 文档里；本文件不含该文档，无法校验 |

## DRC

```json
{
  "status": "skipped",
  "reason": "未提供 --session；需要已打开目标工程的编辑器会话才能执行真实 DRC"
}
```
