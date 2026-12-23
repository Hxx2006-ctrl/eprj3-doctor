"""测试案例 6：CLI 门禁与报告产物（--fail-on-error / JSON / Markdown）。"""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import eprj3_doctor as doc  # noqa: E402


class TestCliGate(unittest.TestCase):
    def test_fail_on_error_exit_code_and_reports(self):
        with tempfile.TemporaryDirectory() as td:
            j = Path(td) / "report.json"
            m = Path(td) / "report.md"
            with contextlib.redirect_stdout(io.StringIO()):
                rc = doc.main([str(ROOT / "examples" / "broken_project"), "--fail-on-error",
                               "--json", str(j), "--md", str(m)])
            self.assertEqual(rc, 1)
            data = json.loads(j.read_text(encoding="utf-8"))
            self.assertFalse(data["ok"])
            self.assertGreater(data["counts"]["error"], 0)
            md = m.read_text(encoding="utf-8")
            self.assertIn("eprj3-doctor 工程体检报告", md)
            self.assertIn("DANGLING_ATTR", md)

    def test_healthy_project_gate_passes(self):
        with contextlib.redirect_stdout(io.StringIO()):
            rc = doc.main([str(ROOT / "examples" / "healthy_project"), "--fail-on-error"])
        self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
