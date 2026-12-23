"""Public install and status notes must match OpenAI's help page, read 2026-12-23.

https://help.openai.com/en/articles/20001256-plugins-in-chatgpt-and-codex
"""

import re
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]


def text(name):
    return re.sub(r'\s+', ' ', (BASE / name).read_text())


class InstallDocTests(unittest.TestCase):
    def test_install_steps_use_the_documented_personal_import(self):
        for name in ('README.md', 'docs/INSTALL.md'):
            with self.subTest(name=name):
                self.assertIn('Add ZIP file', text(name))
                self.assertNotIn('Upload plugin archive', text(name))

    def test_install_steps_name_the_reasoning_level_and_missing_updates(self):
        for name in ('README.md', 'docs/INSTALL.md'):
            with self.subTest(name=name):
                self.assertIn('**Medium** or higher', text(name))
                self.assertIn('does not receive updates', text(name))


if __name__ == '__main__':
    unittest.main()
