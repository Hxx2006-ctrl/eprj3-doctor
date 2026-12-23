# eprj3-doctor 工程体检报告

- 目标：`C:\Users\Hxx2006\WorkBuddy\2026-12-23-17-31-15\jlc-eda-ai-contest\examples\broken_project`
- 检查时间：2026-12-23T17:46:35+08:00
- 健康分：**0 / 100**（error 6 · warning 2 · info 9）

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
- 元件：4；属性：11；网络：3
- 官方格式校验问题：error 3 · warning 0 · info 8

## 问题清单

| 级别 | 代码 | 来源 | 文件:行 | 说明 |
|---|---|---|---|---|
| error | `DANGLING_ATTR` | integrity | sch_main.esch2:16 | ATTR(a999999999999999) 的 parentId=cdeadbeefdeadbeef 没有对应宿主图元 |
| error | `DATA_NOT_JSON` | format | pcb_main.epcb2:5 | 载荷不是合法 JSON |
| error | `DUPLICATE_DESIGNATOR` | integrity | sch_main.esch2:0 | 位号 R1 重复出现 2 次 |
| error | `HEAD_NOT_JSON` | format | pcb_main.epcb2:6 | 记录外壳不是合法 JSON 对象 |
| error | `MALFORMED_RECORD` | integrity | pcb_main.epcb2:5 | 记录流中存在无法解析的行 |
| error | `REF_DANGLING` | format | sch_main.esch2:16 | ATTR 的 parentId 为空（父图元必须写出） |
| warning | `NET_MISSING_IN_PCB` | integrity | - | 原理图网络 SIG_ORPHAN 未在 PCB 网络配置中出现 |
| warning | `NET_MISSING_IN_PCB` | integrity | - | 原理图网络 VCC 未在 PCB 网络配置中出现 |
| info | `MISSING_LCSC_PART` | integrity | sch_main.esch2:17 | 元件 R1 未填写 Supplier Part（立创编号） |
| info | `REF_UNVERIFIABLE` | format | pcb_main.epcb2:2 | META.board="3344556677889900" 指向工程内另一份文档；本文件不含该文档，无法校验 |
| info | `REF_UNVERIFIABLE` | format | pcb_main.epcb2:2 | META.parent="3344556677889900" 指向工程内另一份文档；本文件不含该文档，无法校验 |
| info | `REF_UNVERIFIABLE` | format | sch_container.esch2:2 | META.board="3344556677889900" 指向工程内另一份文档；本文件不含该文档，无法校验 |
| info | `REF_UNVERIFIABLE` | format | sch_main.esch2:2 | META.schematic="1122334455667788" 指向工程内另一份文档；本文件不含该文档，无法校验 |
| info | `REF_UNVERIFIABLE` | format | sch_main.esch2:4 | COMPONENT.partId="ie1" 指向的 PART 行在关联的 SYMBOL 文档里；本文件不含该文档，无法校验 |
| info | `REF_UNVERIFIABLE` | format | sch_main.esch2:8 | COMPONENT.partId="ie1" 指向的 PART 行在关联的 SYMBOL 文档里；本文件不含该文档，无法校验 |
| info | `REF_UNVERIFIABLE` | format | sch_main.esch2:12 | COMPONENT.partId="ie1" 指向的 PART 行在关联的 SYMBOL 文档里；本文件不含该文档，无法校验 |
| info | `REF_UNVERIFIABLE` | format | sch_main.esch2:17 | COMPONENT.partId="ie1" 指向的 PART 行在关联的 SYMBOL 文档里；本文件不含该文档，无法校验 |

## DRC

```json
{
  "status": "skipped",
  "reason": "未提供 --session；需要已打开目标工程的编辑器会话才能执行真实 DRC"
}
```
