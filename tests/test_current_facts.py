"""Keep retired sources and facts out of the package. Text checks only, no network."""

import re
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
PACKAGE = BASE / 'plugins/ai-marketing-hub-seo'


def text(relative):
    return re.sub(r'\s+', ' ', (PACKAGE / relative).read_text())


class CurrentFactTests(unittest.TestCase):
    def test_moved_or_removed_sources_are_not_linked(self):
        moved = ['developers.google.com/search/docs/appearance/ai-features', 'platform.openai.com/docs/bots']
        for path in PACKAGE.rglob('*.md'):
            for url in moved:
                with self.subTest(path=path.name, url=url):
                    self.assertNotIn(url, path.read_text())

    def test_ai_features_need_the_search_console_inclusion_setting(self):
        self.assertIn('included in Search generative AI features', text('references/current-search-facts.md'))

    def test_separate_generative_ai_report_is_known(self):
        facts = text('references/current-search-facts.md')
        self.assertIn('support.google.com/webmasters/answer/16984139', facts)
        self.assertNotIn('Search Console includes these features in overall Web search reporting. Do not claim', facts)

    def test_agent_discovery_uses_the_current_manifest_name(self):
        self.assertIn('ard.json', text('references/search-ai-agentic.md'))

    def test_review_guidance_covers_undisclosed_incentives(self):
        self.assertIn('undisclosed incentivized', text('references/schema-decisions.md'))

    def test_ai_and_google_skills_route_to_the_generative_ai_report(self):
        for skill in ('seo-geo', 'seo-google'):
            with self.subTest(skill=skill):
                self.assertIn('data-analysis.md#generative-ai-report', text('skills/' + skill + '/SKILL.md'))
        section = text('references/data-analysis.md').split('## Generative AI report')[1].split('## Analytics')[0]
        for fact in ('no position', 'more than 100 impressions', 'scope: "generativeAi"'):
            self.assertIn(fact, section)

    def test_fan_out_pages_are_warned_against(self):
        self.assertIn('scaled content abuse', text('references/search-ai-agentic.md'))

    def test_named_crawlers_and_controls_are_covered(self):
        table = text('references/ai-crawler-controls.md')
        for name in ('OAI-SearchBot', 'GPTBot', 'ChatGPT-User', 'OAI-AdsBot', 'Google-Extended', 'ClaudeBot',
                     'PerplexityBot', 'Search generative AI control', 'nosnippet', 'Signature-Agent'):
            with self.subTest(name=name):
                self.assertIn(name, table)
        for skill in ('seo-geo', 'seo-agentic', 'seo-technical'):
            self.assertIn('ai-crawler-controls.md', text('skills/' + skill + '/SKILL.md'))

    def test_documented_reference_count_matches_the_package(self):
        count = len(list((PACKAGE / 'references').glob('*.md')))
        self.assertIn(f'{count} reference documents', (BASE / 'docs/PRODUCT.md').read_text())
        self.assertIn(f'{count} shared references', (BASE / 'docs/CAPABILITIES.md').read_text())


if __name__ == '__main__':
    unittest.main()
