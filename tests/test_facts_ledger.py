import json
import re
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / 'tools'))

from check_facts import LEDGER, due, load, report


class FactLedgerTests(unittest.TestCase):
    def test_every_fact_is_valid_and_linked_in_its_file(self):
        self.assertGreater(len(load()), 0)

    def test_facts_become_due_on_the_recheck_day(self):
        fact = {'id': 'a', 'read_on': '2026-12-01', 'recheck_days': 30}
        self.assertEqual(due([fact], date(2026, 12, 30)), [])
        self.assertEqual(due([fact], date(2026, 12, 31)), [fact])

    def test_report_names_the_fact_file_and_source(self):
        fact = load()[0]
        for value in (fact['id'], fact['file'], fact['source'], fact['read_on']):
            self.assertIn(value, report([fact]))

    def test_a_fact_whose_file_lost_its_source_is_refused(self):
        with tempfile.TemporaryDirectory() as temporary:
            data = json.loads(LEDGER.read_text())
            data['facts'][0]['source'] = 'https://example.test/not-linked'
            path = Path(temporary) / 'ledger.json'
            path.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, 'does not link its source'):
                load(path)


class RepositoryHygieneTests(unittest.TestCase):
    def test_workflow_actions_are_pinned_to_a_commit(self):
        for path in (BASE / '.github/workflows').glob('*.yml'):
            for used in re.findall(r'uses:\s*(\S+)', path.read_text()):
                with self.subTest(path=path.name, used=used):
                    self.assertRegex(used, r'@[0-9a-f]{40}$')

    def test_security_and_change_notes_exist(self):
        for name in ('SECURITY.md', 'CHANGELOG.md'):
            self.assertTrue((BASE / name).is_file(), name)


if __name__ == '__main__':
    unittest.main()
