import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ADAPTER = Path(__file__).resolve().parents[1] / "scripts" / "submission" / "platform_adapter.py"
SPEC = importlib.util.spec_from_file_location("platform_adapter", ADAPTER)
adapter = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(adapter)


class PlatformAdapterTests(unittest.TestCase):
    def run_adapter(self, content: bytes) -> tuple[bool, bool]:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            app = root / "out" / "backend" / "app.js"
            app.parent.mkdir(parents=True)
            (root / "out" / ".arc").mkdir()
            (root / "backup").mkdir()
            app.write_bytes(b"blank\n")
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"backend/app.js": adapter._digest(app)}))
            app.write_bytes(content)
            with mock.patch.object(adapter, "MANIFEST", manifest), mock.patch.object(
                adapter.tempfile, "mkdtemp", return_value=str(root / "backup")
            ):
                adapter.set_aside_blank_scaffold(root / "out")
            return app.exists(), (root / "out" / ".arc").exists()

    def test_blank_scaffold_is_moved_even_with_windows_line_endings(self):
        self.assertEqual(self.run_adapter(b"blank\r\n"), (False, True))

    def test_changed_application_is_preserved(self):
        self.assertEqual(self.run_adapter(b"real application\n"), (True, True))


if __name__ == "__main__":
    unittest.main()
