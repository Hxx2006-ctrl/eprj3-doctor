"""测试案例 3：eprj3 源文件校验通道（真实调用 format validate）。"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.cli_probe import validate_file  # noqa: E402


class TestFormatValidate(unittest.TestCase):
    def test_invalid_source_reports_error(self):
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "broken.esch2"
            bad.write_text("NOT_A_VALID_EPRJ3_STREAM", encoding="utf-8")
            res = validate_file(bad)
            # 顶层 ok 仅表示命令执行成功；业务校验结果在 value.ok / value.summary
            self.assertTrue(res["ok"], f"命令层异常: {res}")
            value = res["value"]
            self.assertFalse(value["ok"], f"非法源文件竟校验通过: {res}")
            self.assertGreaterEqual(value["summary"]["error"], 1)
            self.assertEqual(value["problems"][0]["code"], "UNSUPPORTED_FORMAT")

    def test_missing_file_returns_structured_json(self):
        with tempfile.TemporaryDirectory() as td:
            missing = Path(td) / "does_not_exist.esch2"
            res = validate_file(missing)
            self.assertIn("ok", res)
            self.assertFalse(res["ok"], f"文件不存在应返回命令层失败: {res}")
            self.assertTrue(res.get("error"))


if __name__ == "__main__":
    unittest.main()
