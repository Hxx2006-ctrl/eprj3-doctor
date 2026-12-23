"""测试案例 1：CLI 端点连通性与版本门槛（真实调用 lceda-pro doctor）。"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.cli_probe import doctor, mode  # noqa: E402


class TestCliHealth(unittest.TestCase):
    def test_doctor_connected(self):
        res = doctor()
        self.assertTrue(res["ok"], f"doctor 未返回 ok: {res}")
        self.assertTrue(res["value"]["connected"], "编辑器桥接未连接")
        self.assertTrue(res["value"]["versionMatch"], "CLI 与桥接版本不匹配")

    def test_version_at_least_4_1_70(self):
        version = doctor()["value"]["bridgeVersion"]
        parts = [int(x) for x in version.split(".")[:3]]
        self.assertGreaterEqual(tuple(parts), (4, 1, 70), f"版本过低: {version}")

    def test_mode_query(self):
        self.assertIn(mode(), {"ONLINE", "HALF_OFFLINE", "OFFLINE"})


if __name__ == "__main__":
    unittest.main()
