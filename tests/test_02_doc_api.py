"""测试案例 2：渐进查询本机真实 API 签名（禁止凭记忆猜 API）。"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.cli_probe import api_search, run_cli  # noqa: E402


class TestDocApi(unittest.TestCase):
    def test_search_drc_returns_pcb_drc(self):
        res = api_search("drc")
        self.assertGreater(res["total"], 0)
        names = [m["name"] for m in res["matches"]]
        self.assertIn("PCB_Drc", names)

    def test_class_method_detail(self):
        res = run_cli(["doc", "api", "--class-name", "PCB_Drc", "--method-name", "check"])
        self.assertTrue(res["ok"])
        self.assertIsNotNone(res["value"])

    def test_format_types_available(self):
        res = run_cli(["doc", "format"])
        self.assertTrue(res["ok"])
        self.assertTrue(res["value"].get("types"))


if __name__ == "__main__":
    unittest.main()
