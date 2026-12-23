"""Public install and status notes must match what users see and what OpenAI documents.

Upload label: seen on the ChatGPT web screen of a Pro account on 2026-12-23. The Add menu
had three entries: Create plugin, Upload plugin archive, Add custom MCP server. OpenAI's
help page, read the same day, calls it "Add ZIP file". The screen wins.
https://help.openai.com/en/articles/20001256-plugins-in-chatgpt-and-codex
"""

import hashlib
import json
import re
import sys
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / 'tools'))
from validate_plugin import package_content_digest


def text(name):
    return re.sub(r'\s+', ' ', (BASE / name).read_text())


class InstallDocTests(unittest.TestCase):
    def test_install_steps_use_the_label_seen_on_screen(self):
        for name in ('README.md', 'docs/INSTALL.md'):
            with self.subTest(name=name):
                self.assertIn('select **Add**, then **Upload plugin archive**', text(name))
                self.assertNotIn('select **Add ZIP file**', text(name))

    def test_ledger_records_that_screen_and_help_page_disagree(self):
        facts = json.loads((BASE / 'docs/facts-ledger.json').read_text())['facts']
        fact = next(x['fact'] for x in facts if x['id'] == 'plugin-import')
        for part in ('Upload plugin archive', 'Add ZIP file', 'Pro account', '2026-12-23', 'screen wins'):
            self.assertIn(part, fact)

    def test_install_steps_name_the_reasoning_level_and_missing_updates(self):
        for name in ('README.md', 'docs/INSTALL.md'):
            with self.subTest(name=name):
                self.assertIn('**Medium** or higher', text(name))
                self.assertIn('does not receive updates', text(name))


class StatusDocTests(unittest.TestCase):
    def test_directory_limit_is_stated_where_status_is_stated(self):
        for name in ('README.md', 'docs/PRODUCT.md', 'docs/SUBMISSION.md', 'docs/VERIFICATION.md'):
            with self.subTest(name=name):
                self.assertIn('selected publishers', text(name))
                self.assertNotIn('submission and approval are pending', text(name))

    def test_october_host_test_is_not_presented_as_current(self):
        self.assertIn('merged product has not been tested', text('docs/VERIFICATION.md'))


class ReleaseNoteTests(unittest.TestCase):
    def test_release_note_agrees_with_the_package(self):
        package = BASE / 'plugins/ai-marketing-hub-seo'
        manifest = json.loads((package / 'plugin.json').read_text())
        note = manifest['extensions']['com.openai']['publication']['release_notes']
        self.assertIn(f"{len(list((package / 'skills').glob('*/SKILL.md')))} skills", note)
        self.assertIn(f"{len(list((package / 'references').glob('*.md')))} references", note)
        # Compare with the published ZIP of the same version. A new version has none until it is built.
        path = BASE / f"downloads/{manifest['name']}-{manifest['version']}.inventory.json"
        if not path.is_file():
            return
        published = {x['path']: x['sha256'] for x in json.loads(path.read_text())['files']
                     if x['path'].startswith('scripts/')}
        current = {f'scripts/{p.name}': hashlib.sha256(p.read_bytes()).hexdigest()
                   for p in (package / 'scripts').glob('*.py')}
        if published != current:
            self.assertNotIn('unchanged', note.lower())

    def test_release_note_counts_the_changed_commands(self):
        package = BASE / 'plugins/ai-marketing-hub-seo'
        manifest = json.loads((package / 'plugin.json').read_text())
        note = manifest['extensions']['com.openai']['publication']['release_notes']
        claim = re.search(r'(\w+) of the (\w+) offline commands changed', note)
        if not claim:
            self.skipTest('The release note does not count changed commands')
        commands = {f'scripts/{p.name}': hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in (package / 'scripts').glob('*.py') if "__name__ == '__main__'" in p.read_text()}
        # Newest published ZIP with other commands: the last release, before and after a new build.
        inventories = sorted((BASE / 'downloads').glob('*.inventory.json'), reverse=True, key=lambda p: [
            int(x) for x in re.search(r'(\d+)\.(\d+)\.(\d+)\.inventory', p.name).groups()])
        for path in inventories:
            published = {x['path']: x['sha256'] for x in json.loads(path.read_text())['files']}
            changed = sum(published.get(name) != digest for name, digest in commands.items())
            if changed:
                break
        words = 'zero one two three four five six seven eight nine ten eleven twelve'.split()
        self.assertEqual([x.lower() for x in claim.groups()], [words[changed], words[len(commands)]])


class ReleaseVersionTests(unittest.TestCase):
    HOST_TEST_DOCS = ('README.md', 'CHANGELOG.md', 'docs/INSTALL.md', 'docs/SUBMISSION.md',
                      'docs/VERIFICATION.md', 'tests/behavioral-cases.json')

    def setUp(self):
        self.package = BASE / 'plugins/ai-marketing-hub-seo'
        self.manifest = json.loads((self.package / 'plugin.json').read_text())
        self.version = self.manifest['version']

    def test_published_zip_of_this_version_has_the_current_content(self):
        name = f"{self.manifest['name']}-{self.version}.inventory.json"
        inventory = json.loads((BASE / 'downloads' / name).read_text())
        self.assertEqual(inventory['package_content_sha256'], package_content_digest(self.package))

    def test_docs_name_and_link_the_current_version(self):
        archive = f"downloads/{self.manifest['name']}-{self.version}.zip"
        self.assertEqual(re.findall(r'\[Download SEO-pro [^]]*\]\([^)]*\)', text('README.md')),
                         [f'[Download SEO-pro {self.version}]({archive})'])
        self.assertIn(f'Version: {self.version}.', text('docs/SUBMISSION.md'))
        self.assertIn(f'## {self.version} (', text('CHANGELOG.md'))
        self.assertIn(f'Version {self.version}', text('plugins/ai-marketing-hub-seo/provenance.json'))

    def test_a_version_without_its_own_host_record_is_called_untested(self):
        record = BASE / f'docs/releases/{self.version}.json'
        if record.is_file():
            # A record copied from another version must not pass as a test of this one.
            receipt = json.loads(record.read_text())
            self.assertEqual(receipt['version'], self.version)
            self.assertEqual(receipt['manifest_sha256'],
                             hashlib.sha256((self.package / 'plugin.json').read_bytes()).hexdigest())
            self.assertEqual(receipt['package_content_sha256'], package_content_digest(self.package))
            return
        for name in self.HOST_TEST_DOCS:
            with self.subTest(name=name):
                self.assertIn(f'{self.version} has not been tested in ChatGPT', text(name))


if __name__ == '__main__':
    unittest.main()
