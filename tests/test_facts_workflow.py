"""Run the real step of facts.yml offline, against a stand-in for the gh command.

The stand-in copies what gh 2.106.0 returned on 2026-12-23 for public repositories that
have an open issue by the GitHub Actions bot: `--author app/github-actions` finds nothing,
`--author 'github-actions[bot]'` finds the issue, and the JSON author is
{"is_bot": true, "login": "app/github-actions"}. The job itself has not run on GitHub.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
WORKFLOW = BASE / '.github/workflows/facts.yml'
TITLE = 'Recheck outside facts'
BOT = {'is_bot': True, 'login': 'app/github-actions'}
FAKE_GH = r'''#!%s
import json, os, sys
store = os.environ['FAKE_GH_STORE']
state = json.load(open(store))
args = sys.argv[1:]
state['calls'].append(args[:2])
option = lambda name: args[args.index(name) + 1] if name in args else None
code = 0
if args[:2] == ['issue', 'list']:
    if state.get('fail_list'):
        code = 1
    else:
        found = [x for x in state['issues'] if x['state'] == 'open']
        author = option('--author')
        if author == 'github-actions[bot]':
            found = [x for x in found if x['author']['is_bot']]
        elif author:
            found = [x for x in found if x['author']['login'] == author and not x['author']['is_bot']]
        found = sorted(found, key=lambda x: -x['number'])[:int(option('--limit') or 30)]
        if '--jq' in args:
            print(next((x['number'] for x in found if x['title'] == os.environ['TITLE']), ''))
        else:
            print(json.dumps([{k: x[k] for k in option('--json').split(',')} for x in found]))
elif args[:2] == ['issue', 'edit']:
    issue = next(x for x in state['issues'] if str(x['number']) == args[2])
    issue['body'] = open(option('--body-file')).read()
elif args[:2] == ['issue', 'create']:
    state['issues'].append({'number': len(state['issues']) + 1, 'state': 'open', 'title': option('--title'),
                            'body': open(option('--body-file')).read(),
                            'author': {'is_bot': True, 'login': 'app/github-actions'}})
else:
    code = 2
json.dump(state, open(store, 'w'))
sys.exit(code)
''' % sys.executable


def step_script():
    block = WORKFLOW.read_text().split('run: |\n', 1)[1]
    lines = []
    for line in block.splitlines():
        if line.strip() and not line.startswith(' ' * 10):
            break
        lines.append(line)
    return textwrap.dedent('\n'.join(lines))


@unittest.skipUnless(shutil.which('bash'), 'bash is needed to run the workflow step')
class FactsWorkflowTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / 'repo'
        for name in ('docs', 'plugins', 'tools'):
            shutil.copytree(BASE / name, self.root / name, ignore=shutil.ignore_patterns('__pycache__'))
        self.set_read_on('2020-01-01')
        binaries = Path(temporary.name) / 'bin'
        binaries.mkdir()
        (binaries / 'gh').write_text(FAKE_GH)
        (binaries / 'gh').chmod(0o755)
        self.store = Path(temporary.name) / 'store.json'
        self.save(issues=[])
        self.env = {**os.environ, 'PATH': f'{binaries}{os.pathsep}{os.environ["PATH"]}', 'TITLE': TITLE,
                    'GH_REPO': 'example/example', 'GH_TOKEN': 'unused', 'FAKE_GH_STORE': str(self.store),
                    'PYTHONDONTWRITEBYTECODE': '1'}

    def set_read_on(self, day):
        path = self.root / 'docs/facts-ledger.json'
        data = json.loads(path.read_text())
        for fact in data['facts']:
            fact['read_on'] = day
        path.write_text(json.dumps(data))

    def save(self, issues, **extra):
        self.store.write_text(json.dumps({'issues': issues, 'calls': [], **extra}))

    def state(self):
        return json.loads(self.store.read_text())

    def open_issues(self):
        return [x for x in self.state()['issues'] if x['state'] == 'open']

    def run_step(self):
        return subprocess.run(['bash', '-e', '-c', step_script()], cwd=self.root, env=self.env,
                              capture_output=True, text=True, timeout=60).returncode

    def issue(self, number, author=BOT, title=TITLE, state='open'):
        return {'number': number, 'state': state, 'title': title, 'body': 'old text', 'author': author}

    def test_four_weekly_runs_leave_one_open_issue_with_fresh_text(self):
        for week in range(4):
            self.assertEqual(self.run_step(), 0)
            self.assertEqual(len(self.open_issues()), 1, f'week {week + 1}')
        self.save(issues=[self.issue(1)])
        self.assertEqual(self.run_step(), 0)
        self.assertIn('facts-ledger.json', self.open_issues()[0]['body'])

    def test_a_closed_issue_is_followed_by_one_new_issue(self):
        self.save(issues=[self.issue(1, state='closed')])
        for _ in range(2):
            self.assertEqual(self.run_step(), 0)
        self.assertEqual([x['number'] for x in self.open_issues()], [2])

    def test_nothing_is_created_when_the_lookup_fails(self):
        self.save(issues=[self.issue(1)], fail_list=True)
        self.assertNotEqual(self.run_step(), 0)
        self.assertNotIn(['issue', 'create'], self.state()['calls'])

    def test_a_strangers_issue_with_the_same_title_is_left_alone_and_blocks_creation(self):
        self.save(issues=[self.issue(1, author={'is_bot': False, 'login': 'someone'})])
        self.assertNotEqual(self.run_step(), 0)
        self.assertEqual(self.open_issues()[0]['body'], 'old text')
        self.assertEqual(len(self.open_issues()), 1)

    def test_a_title_in_other_letter_case_still_stops_a_second_issue(self):
        for author, succeeds in [(BOT, True), ({'is_bot': False, 'login': 'someone'}, False)]:
            with self.subTest(author=author['login']):
                self.save(issues=[self.issue(1, author=author, title='recheck OUTSIDE facts ')])
                self.assertEqual(self.run_step() == 0, succeeds)
                self.assertEqual(len(self.open_issues()), 1)

    def test_two_own_issues_never_become_three(self):
        # Which of the two gets the new text does not matter, so the test leaves that open.
        self.save(issues=[self.issue(1), self.issue(2)])
        self.assertEqual(self.run_step(), 0)
        self.assertEqual(sorted(x['body'] == 'old text' for x in self.open_issues()), [False, True])

    def test_an_incomplete_list_blocks_creation(self):
        self.save(issues=[self.issue(n, title='Other') for n in range(1, 1002)])
        self.assertNotEqual(self.run_step(), 0)
        self.assertNotIn(['issue', 'create'], self.state()['calls'])

    def test_no_call_is_made_when_no_fact_is_due(self):
        self.set_read_on('9000-01-01')
        self.assertEqual(self.run_step(), 0)
        self.assertEqual(self.state()['calls'], [])

    def test_two_runs_cannot_overlap_and_the_token_is_minimal(self):
        text = WORKFLOW.read_text()
        self.assertRegex(text, r'(?m)^concurrency:\n  group: fact-recheck\n  cancel-in-progress: false$')
        permissions = re.search(r'(?m)^permissions:\n((?:  .*\n)+)', text).group(1).split()
        self.assertEqual(permissions, ['contents:', 'read', 'issues:', 'write'])


if __name__ == '__main__':
    unittest.main()
