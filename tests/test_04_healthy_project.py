"""测试案例 4：健康工程端到端体检（真实 CLI format validate + 记录流核验）。"""
import contextlib
import io
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import eprj3_doctor as doc  # noqa: E402


class TestHealthyProject(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        args = [str(ROOT / "examples" / "healthy_project"), "--json",
                str(ROOT / "examples" / "healthy_report.json"), "--md",
                str(ROOT / "examples" / "healthy_report.md")]
        with contextlib.redirect_stdout(io.StringIO()):
            cls.exit_code = doc.main(args)
        cls.data = doc.run(str(ROOT / "examples" / "healthy_project")).to_dict()

    def test_zero_errors_and_warnings(self):
        self.assertEqual(self.data["counts"]["error"], 0)
        self.assertEqual(self.data["counts"]["warning"], 0)
        self.assertTrue(self.data["env"]["connected"])

    def test_all_files_pass_official_validator(self):
        self.assertEqual(len(self.data["files"]), 4)
        for f in self.data["files"]:
            self.assertTrue(f["ok"], f"官方校验未通过: {f['file']} {f.get('summary')}")

    def test_nets_consistent_and_score_high(self):
        self.assertEqual(self.data["docStats"]["schNets"], ["GND", "VCC"])
        self.assertEqual(self.data["docStats"]["pcbNets"], ["GND", "VCC"])
        self.assertGreaterEqual(self.data["score"], 80)

    def test_drc_skipped_without_session(self):
        self.assertEqual(self.data["drc"]["status"], "skipped")


if __name__ == "__main__":
    unittest.main()
