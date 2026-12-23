#!/usr/bin/env python3
"""生成符合 eprj3 DOCHEAD 记录流规范的示例工程（健康 / 带故障两种）。

所有 fixture 均由本脚本按客户端 `doc format` 真实 schema 生成，可直接用于测试与演示；
体检结论全部由 lceda-pro format validate 与记录流解析实时产出，不含任何预设结果。
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "examples"

ATTR_STYLE = {
    "keyVisible": False,
    "valueVisible": True,
    "x": None,
    "y": None,
    "rotation": 0,
    "color": None,
    "fillColor": None,
    "fontFamily": None,
    "fontSize": None,
    "underline": None,
    "italic": None,
    "fontWeight": None,
    "align": "LEFT_BOTTOM",
}
COMPONENT_ATTRS = {
    "DeviceName": "", "Devices": "", "SymbolName": "", "Symbols": "",
    "FootprintName": "", "Footprints": "",
}


def rec(shell: dict, body: dict) -> str:
    return json.dumps(shell, separators=(",", ":")) + "||" + json.dumps(body, separators=(",", ":")) + "|"


def dochead(doc_type: str, uuid: str) -> str:
    return rec({"type": "DOCHEAD"}, {
        "docType": doc_type,
        "uuid": uuid,
        "client": "0123456789abcdef",
        "updateTime": 1766000000000,
        "version": "1",
    })


def attr_row(aid: str, parent: str, key: str, value: str) -> str:
    return rec({"type": "ATTR", "id": aid}, {
        "parentId": parent, "key": key, "value": value, "zIndex": 0, **ATTR_STYLE,
    })


def component_row(cid: str) -> str:
    return rec({"type": "COMPONENT", "id": cid}, {
        "zIndex": 0, "partId": "ie1", "x": 100, "y": 100,
        "rotation": 0, "isMirror": False, "attrs": COMPONENT_ATTRS,
    })


def sch_container(uuid: str, board_uuid: str) -> str:
    return "\n".join([
        dochead("SCH", uuid),
        rec({"type": "META", "id": "META"}, {
            "board": board_uuid, "title": "DemoSchematic", "source": "", "zIndex": None,
        }),
    ]) + "\n"


def board_doc(uuid: str) -> str:
    return "\n".join([
        dochead("BOARD", uuid),
        rec({"type": "META", "id": "META"}, {"title": "DemoBoard", "zIndex": 0}),
    ]) + "\n"


def sch_page(uuid: str, schematic_uuid: str, title: str, *, broken: bool = False) -> str:
    rows = [
        dochead("SCH_PAGE", uuid),
        rec({"type": "META", "id": "META"}, {
            "schematic": schematic_uuid, "title": title, "source": "", "zIndex": 0,
        }),
        rec({"type": "CANVAS", "id": "CANVAS"}, {"originX": 0, "originY": 0, "yAxisDirection": "up"}),
    ]
    components = [
        ("c000000000000001", "R1", "C25804", "VCC"),
        ("c000000000000002", "R2", "C25804", "GND"),
        ("c000000000000003", "U1", "C29382", "VCC"),
    ]
    attr_idx = 1
    for cid, des, lcsc, net in components:
        rows.append(component_row(cid))
        for key, value in [("Designator", des), ("Supplier Part", lcsc), ("NET", net)]:
            rows.append(attr_row(f"a{attr_idx:015d}", cid, key, value))
            attr_idx += 1
    if broken:
        rows.append(attr_row("a999999999999999", "cdeadbeefdeadbeef", "NET", "SIG_ORPHAN"))
        rows.append(component_row("c000000000000004"))
        rows.append(attr_row("a888888888888888", "c000000000000004", "Designator", "R1"))
    return "\n".join(rows) + "\n"


def pcb_doc(uuid: str, board_uuid: str, nets: list[str], *, broken: bool = False) -> str:
    rows = [
        dochead("PCB", uuid),
        rec({"type": "META", "id": "META"}, {
            "board": board_uuid, "parent": board_uuid, "title": "Demo PCB", "source": "", "zIndex": None,
        }),
        rec({"type": "CANVAS", "id": "CANVAS"}, {
            "originX": 0, "originY": 0, "unit": "mm", "gridXSize": 1, "gridYSize": 1,
            "snapXSize": 0.5, "snapYSize": 0.5, "gridType": "LINE", "multiGridType": "DOT",
            "highlightValue": 50, "layerBrightness": {},
        }),
    ]
    for name in nets:
        rows.append(rec({"type": "NET", "id": f'["NET","{name}"]'}, {
            "netType": None, "specialColor": None, "retLine": True,
            "differentialName": None, "isPositiveNet": False, "equalLengthGroupName": None,
        }))
    if broken:
        rows.append('{"type":"NET","id":"BROKEN"}||{NOT_VALID_JSON}|\n')
    return "\n".join(rows) + "\n"


def generate() -> None:
    SCH_UUID = "1122334455667788"
    BOARD_UUID = "3344556677889900"
    for name, broken in [("healthy_project", False), ("broken_project", True)]:
        d = ROOT / name
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{name}.eprj3").write_text(
            json.dumps({
                "name": name,
                "documents": ["sch_container.esch2", "board_doc.ecfg", "sch_main.esch2", "pcb_main.epcb2"],
            }, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        (d / "sch_container.esch2").write_text(sch_container(SCH_UUID, BOARD_UUID), encoding="utf-8", newline="\n")
        (d / "board_doc.ecfg").write_text(board_doc(BOARD_UUID), encoding="utf-8", newline="\n")
        suffix = 0x61 if broken else 0x51
        (d / "sch_main.esch2").write_text(
            sch_page(f"ae038fff0b42ee{suffix:02x}", SCH_UUID, "Main Sheet", broken=broken),
            encoding="utf-8", newline="\n",
        )
        (d / "pcb_main.epcb2").write_text(
            pcb_doc(f"be038fff0b42ee{suffix + 1:02x}", BOARD_UUID, ["GND"] if broken else ["VCC", "GND"], broken=broken),
            encoding="utf-8", newline="\n",
        )
    print("fixtures generated under", ROOT)


if __name__ == "__main__":
    generate()
