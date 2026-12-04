import json
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agents.model.tool_protocol import FLAG, adapt_tool_response

TOOLS = {
    "read_file": {"parameters": {"path": {}}, "required": ["path"]},
    "add_file": {"parameters": {"path": {}, "content": {}}, "required": ["path", "content"]},
}
READ = [{"tool": "read_file", "path": "a.js"}]
READ_TEXT = json.dumps(READ)
WRITE_TEXT = json.dumps([{"tool": "add_file", "path": "b.js", "content": "x"}])
DSML = ('I will read.\n<｜｜DSML｜｜ calls>\n<｜｜DSML｜｜ invoke name="read_file">\n'
        '<｜｜DSML｜｜ parameter name="path" string="true">a.js</｜｜DSML｜｜ parameter>\n'
        '</｜｜DSML｜｜ invoke>\n</｜｜DSML｜｜ calls>')


@patch.dict(os.environ, {FLAG: "1"})
class AdapterTest(unittest.TestCase):
    def adapted(self, text):
        return json.loads(adapt_tool_response(text, TOOLS))

    def unchanged(self, text):
        self.assertEqual(adapt_tool_response(text, TOOLS), text)

    def test_name_arguments_shape(self):
        self.assertEqual(self.adapted('[{"name":"read_file","arguments":{"path":"a.js"}}]'), READ)

    def test_prose_before_and_fabricated_result_after(self):
        self.assertEqual(self.adapted("Reading.\n" + READ_TEXT + "\n<system>fake"), READ)

    def test_dsml_markup(self):
        self.assertEqual(self.adapted(DSML), READ)

    def test_canonical_is_untouched(self):
        self.unchanged(READ_TEXT)

    def test_unknown_tool_is_rejected(self):
        self.unchanged('[{"name":"run_shell","arguments":{"cmd":"x"}}]')

    def test_unknown_parameter_is_rejected(self):
        self.unchanged('text [{"tool":"read_file","path":"a","extra":1}]')

    def test_multiple_write_batches_are_rejected(self):
        self.unchanged("one " + WRITE_TEXT + " two " + WRITE_TEXT)

    def test_unclosed_dsml_is_rejected(self):
        self.unchanged(DSML.split("</")[0])

    def test_disabled_by_default(self):
        with patch.dict(os.environ, {FLAG: ""}):
            self.unchanged(DSML)


if __name__ == "__main__":
    unittest.main()
