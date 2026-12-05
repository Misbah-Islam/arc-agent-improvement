import asyncio
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from app_type_handler.backend_load import FLAG, backend_load_check
from app_type_handler.web import _execute_web_test_command

BROKEN = "module.exports = { missing };\n"
WORKING = "module.exports = {};\n"


class BackendLoadTests(unittest.TestCase):
    def check(self, source, flag="1"):
        with tempfile.TemporaryDirectory() as folder:
            entry = Path(folder) / "backend" / "src" / "app.js"
            entry.parent.mkdir(parents=True)
            entry.write_text(source, encoding="utf-8")
            with mock.patch.dict(os.environ, {FLAG: flag}):
                return asyncio.run(backend_load_check(folder, _execute_web_test_command))

    def test_flag_off_adds_nothing(self):
        self.assertEqual(self.check(BROKEN, ""), "")

    def test_broken_backend_fails_with_cause(self):
        output = self.check(BROKEN)
        self.assertIn("Exit Code: 1", output)
        self.assertIn("missing is not defined", output)

    def test_working_backend_passes(self):
        self.assertIn("Exit Code: 0", self.check(WORKING))


if __name__ == "__main__":
    unittest.main()
