import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agents.context.prompts import interface_designer, test_driven_developer, test_generator

PROMPTS = (interface_designer, test_generator, test_driven_developer)
HEADING = "Exact control names"


class ExactNamesPromptTests(unittest.TestCase):
    def test_flag_off_keeps_original_prompts(self):
        with mock.patch.dict(os.environ, {"ARC_EXACT_NAMES": ""}):
            for module in PROMPTS:
                self.assertEqual(module.get_system_prompt(), module._base_system_prompt())
                self.assertNotIn(HEADING, module.get_system_prompt())

    def test_flag_on_appends_policy_to_every_stage(self):
        with mock.patch.dict(os.environ, {"ARC_EXACT_NAMES": "1"}):
            for module in PROMPTS:
                prompt = module.get_system_prompt()
                self.assertTrue(prompt.startswith(module._base_system_prompt()))
                self.assertEqual(prompt.count(HEADING), 1)


if __name__ == "__main__":
    unittest.main()
