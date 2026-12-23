"""测试案例 5：故障工程检出（悬空属性、位号重复、格式损坏均来自真实校验）。"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import eprj3_doctor as doc  # noqa: E402


class TestBrokenProject(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = doc.run(str(ROOT / "examples" / "broken_project")).to_dict()
        cls.codes = {i["code"] for i in cls.data["issues"]}

    def test_detects_dangling_attr(self):
        self.assertIn("DANGLING_ATTR", self.codes)
        issue = next(i for i in self.data["issues"] if i["code"] == "DANGLING_ATTR")
        self.assertIn("cdeadbeefdeadbeef", issue["message"])

    def test_detects_duplicate_designator(self):
        self.assertIn("DUPLICATE_DESIGNATOR", self.codes)
        issue = next(i for i in self.data["issues"] if i["code"] == "DUPLICATE_DESIGNATOR")
        self.assertIn("R1", issue["message"])

    def test_official_validator_catches_malformed_json(self):
        self.assertIn("DATA_NOT_JSON", self.codes)
        self.assertIn("HEAD_NOT_JSON", self.codes)
        self.assertGreaterEqual(self.data["formatSummary"]["error"], 3)

    def test_detects_net_mismatch(self):
        self.assertIn("NET_MISSING_IN_PCB", self.codes)
        self.assertEqual(self.data["docStats"]["schNets"], ["GND", "SIG_ORPHAN", "VCC"])
        self.assertEqual(self.data["docStats"]["pcbNets"], ["GND"])

    def test_score_penalized(self):
        self.assertLess(self.data["score"], 30)


if __name__ == "__main__":
    unittest.main()
