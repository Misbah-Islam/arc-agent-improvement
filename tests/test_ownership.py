import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agents.runtime.ownership import FLAG, owner_layer
from agents.runtime.plain_codegen import protected_paths

REPOSITORY = "backend/src/notes/notesRepository.js"
GLOBAL_DB = "backend/src/notes/sharedTable.js"
SHARED = "backend/src/shared/identity.js"
GENERATED = "backend/src/database/seed_checks.json"
RECORDS = [
    {"interface_id": "REQ-2.1:FILE:DB:a", "type": "DB", "file_path": REPOSITORY, "req_ids": ["REQ-2.1"]},
    {"interface_id": "GLOBAL:DB:note", "type": "DB", "file_path": GLOBAL_DB, "req_ids": ["REQ-2.3"]},
]


class OwnershipTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        for folder, payload in (("database", {"generated_files": [GENERATED]}),
                                ("shared", {"plan": {"capabilities": [{"files": [SHARED]}]}})):
            target = self.root / ".arc" / folder
            target.mkdir(parents=True)
            (target / "state.json").write_text(json.dumps(payload), encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def blocked(self, node_id, flag):
        with mock.patch.dict(os.environ, {FLAG: flag}):
            return protected_paths(self.root, node_id, RECORDS)

    def test_flag_off_keeps_original_lock(self):
        self.assertIn(REPOSITORY, self.blocked("REQ-2.3", ""))

    def test_flag_on_lets_later_requirement_extend_backend(self):
        self.assertNotIn(REPOSITORY, self.blocked("REQ-2.3", "1"))

    def test_flag_on_keeps_compiler_and_shared_files_locked(self):
        blocked = self.blocked("REQ-2.3", "1")
        self.assertTrue({GLOBAL_DB, SHARED, GENERATED} <= blocked)

    def test_flag_on_does_not_widen_shared_stage(self):
        self.assertIn(REPOSITORY, self.blocked("GLOBAL:SHARED", "1"))

    def test_layer_is_inherited_only_with_flag(self):
        with mock.patch.dict(os.environ, {FLAG: "1"}):
            self.assertEqual(owner_layer(REPOSITORY, RECORDS, "REQ-2.3"), "DB")
            self.assertIsNone(owner_layer(GLOBAL_DB, RECORDS, "REQ-2.3"))
        with mock.patch.dict(os.environ, {FLAG: ""}):
            self.assertIsNone(owner_layer(REPOSITORY, RECORDS, "REQ-2.3"))


if __name__ == "__main__":
    unittest.main()
