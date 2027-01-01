"""Regression tests for the December 2026 audit of the offline helpers."""

import base64
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'plugins/ai-marketing-hub-seo/scripts'))

from analyze_html import analyze_html
from inspect_image import inspect_image
from validate_hreflang import validate_hreflang
from validate_sitemap import validate_sitemap

# Real encoder output (Pillow for WebP, ffmpeg with libaom for AVIF), one flat colour each.
SAMPLES = {
    'webp_lossy': ('WebP', 23, 17, False, base64.b64decode(
        'UklGRkIAAABXRUJQVlA4IDYAAAAQAwCdASoXABEAP3Gy0GA0rimlqAgCkC4JZQDE2BalVAAA/uQBd60Xgv9H/d/6kopUFA54'
        'lAA=')),
    'webp_lossless_alpha': ('WebP', 23, 17, True, base64.b64decode(
        'UklGRh4AAABXRUJQVlA4TBEAAAAvFgAEEAdQhSJXoXiBiOh/AAA=')),
    'webp_extended_alpha': ('WebP', 23, 17, True, base64.b64decode(
        'UklGRmYAAABXRUJQVlA4WAoAAAAQAAAAFgAAEAAAQUxQSAoAAAABB1C8iAhERP8DVlA4IDYAAAAQAwCdASoXABEAP3Gy0GA0'
        'rimlqAgCkC4JZQDE2BalVAAA/uQBd60Xgv9H/d/6kopUFA54lAA=')),
    'avif_alpha': ('AVIF', 64, 48, True, base64.b64decode(
        'AAAAIGZ0eXBhdmlmAAAAAGF2aWZtaWYxbWlhZk1BMUIAAAGobWV0YQAAAAAAAAAvaGRscgAAAAAAAAAAcGljdAAAAAAAAAAA'
        'AAAAAFBpY3R1cmVIYW5kbGVyAAAAAA5waXRtAAAAAAABAAAALGlsb2MAAAAARAAAAgABAAAAAQAAAdAAAAAcAAIAAAABAAAB'
        '7AAAABEAAABCaWluZgAAAAAAAgAAABppbmZlAgAAAAABAABhdjAxQ29sb3IAAAAAGmluZmUCAAAAAAIAAGF2MDFBbHBoYQAA'
        'AAAaaXJlZgAAAAAAAAAOYXV4bAACAAEAAQAAANdpcHJwAAAAsWlwY28AAAAUaXNwZQAAAAAAAABAAAAAMAAAABBwaXhpAAAA'
        'AAMICAgAAAAMYXYxQ4EADAAAAAATY29scm5jbHgAAgACAAIAAAAAFGlzcGUAAAAAAAAAQAAAADAAAAAOcGl4aQAAAAABCAAA'
        'AAxhdjFDgQAcAAAAADhhdXhDAAAAAHVybjptcGVnOm1wZWdCOmNpY3A6c3lzdGVtczphdXhpbGlhcnk6YWxwaGEAAAAAHmlw'
        'bWEAAAAAAAAAAgABBAECgwQAAgQFBocIAAAANW1kYXQKBhgVf72wCDISHIAAAFgAAAAKBY0NWyqQR0SACgYYFX+9tUAyBxyA'
        'AAFgAAM=')),
}


def box(kind, payload):
    return struct.pack('>I', 8 + len(payload)) + kind + payload


class ModernImageHeaderTests(unittest.TestCase):
    def test_webp_and_avif_dimensions_and_alpha(self):
        for name, (fmt, width, height, alpha, data) in SAMPLES.items():
            with self.subTest(name=name):
                result = inspect_image(data)
                self.assertEqual((result['format'], result['width'], result['height'],
                                  result['alpha_channel_in_header']), (fmt, width, height, alpha))

    def test_avif_reports_the_primary_item_and_not_a_tile_or_thumbnail(self):
        def ispe(width, height):
            return box(b'ispe', b'\0' * 4 + struct.pack('>II', width, height))
        # Item 1 links the 100 x 100 property, item 7 the 1200 x 630 one. The primary item is listed
        # first in one case and last in the other, so taking any fixed item fails one of them.
        ipma = b'\0' * 4 + struct.pack('>I', 2) + struct.pack('>HBB', 1, 1, 1) + struct.pack('>HBB', 7, 1, 2)
        for primary, expected in [(1, (100, 100)), (7, (1200, 630))]:
            with self.subTest(primary=primary):
                data = (box(b'ftyp', b'avif' + b'\0' * 4 + b'mif1avif') +
                        box(b'meta', b'\0' * 4 + box(b'pitm', b'\0' * 4 + struct.pack('>H', primary)) +
                            box(b'iprp', box(b'ipco', ispe(100, 100) + ispe(1200, 630)) + box(b'ipma', ipma))))
                result = inspect_image(data)
                self.assertEqual((result['width'], result['height']), expected)

    def avif(self, primary=1, index=1, count=1, wide=False, long_ids=False, brand=b'avif', others=b'',
             meta_box=box):
        """Build a header whose item `primary` links property `index`; only that property is 1200 x 630."""
        def ispe(width, height):
            return box(b'ispe', b'\0' * 4 + struct.pack('>II', width, height))
        ids = '>I' if long_ids else '>H'
        properties = b''.join(ispe(1200, 630) if n == index else ispe(n, n) for n in range(1, count + 1))
        link = struct.pack('>H', 0x8000 | index) if wide else bytes([0x80 | index])
        ipma = (bytes([long_ids, 0, 0, wide]) + struct.pack('>I', 1) + struct.pack(ids, primary) + b'\1' + link)
        pitm = bytes([long_ids, 0, 0, 0]) + struct.pack(ids, primary)
        return (box(b'ftyp', brand + b'\0' * 4 + others) +
                meta_box(b'meta', b'\0' * 4 + box(b'pitm', pitm) +
                         box(b'iprp', box(b'ipco', properties) + box(b'ipma', ipma))))

    def test_avif_layout_variants(self):
        # Layouts from the ISO media box format: wide links, 32-bit ids, 64-bit and open-ended box sizes.
        cases = {
            'essential flag': self.avif(index=3, count=3),
            'property index above 255': self.avif(index=300, count=300, wide=True),
            '32-bit item id': self.avif(primary=70001, long_ids=True),
            '64-bit box size': self.avif(meta_box=lambda kind, payload: struct.pack('>I', 1) + kind +
                                         struct.pack('>Q', 16 + len(payload)) + payload),
            'box to end of file': self.avif(meta_box=lambda kind, payload: b'\0' * 4 + kind + payload),
            'compatible brand only': self.avif(brand=b'mif1', others=b'miafavif'),
        }
        for name, data in cases.items():
            with self.subTest(name=name):
                result = inspect_image(data)
                self.assertEqual((result['format'], result['width'], result['height']), ('AVIF', 1200, 630))

    def test_other_media_files_are_not_taken_for_avif(self):
        with self.assertRaisesRegex(ValueError, 'Supported headers'):
            inspect_image(self.avif(brand=b'heic', others=b'mif1heic'))

    def test_webp_scale_bits_are_not_part_of_the_size(self):
        data = bytearray(SAMPLES['webp_lossy'][-1])
        data[27] |= 0x40
        data[29] |= 0x80
        result = inspect_image(bytes(data))
        self.assertEqual((result['width'], result['height']), (23, 17))

    def test_truncated_modern_headers_are_refused_cleanly(self):
        for name, sample in SAMPLES.items():
            data = sample[-1]
            limit = 20 if name.startswith('webp') else data.index(b'mdat') - 8
            for length in range(limit):
                with self.subTest(name=name, length=length), self.assertRaises(ValueError):
                    inspect_image(data[:length])
        empty_pitm = box(b'ftyp', b'avif' + b'\0' * 4) + box(b'meta', b'\0' * 4 + box(b'pitm', b''))
        with self.assertRaises(ValueError):
            inspect_image(empty_pitm)


class SnippetLimitTests(unittest.TestCase):
    PAGE = '<html><head><title>T</title>%s</head><body><h1>H</h1>%s</body></html>'

    def finding(self, head='', body=''):
        result = analyze_html(self.PAGE % (head, body), 'https://example.test/')
        return result, [x for x in result['findings'] if x['id'] == 'SNIPPET_LIMIT_REVIEW']

    def test_snippet_limits_are_reported(self):
        for content, rules in [('nosnippet', ['nosnippet']), ('index, max-snippet: 0', ['max-snippet:0']),
                               ('MAX-SNIPPET:50', ['max-snippet:50'])]:
            with self.subTest(content=content):
                result, findings = self.finding(f'<meta name="googlebot" content="{content}">')
                self.assertEqual(len(findings), 1)
                self.assertEqual(result['snippet_controls']['rules'], rules)

    def test_data_nosnippet_counts_only_supported_elements(self):
        result, findings = self.finding(body='<div data-nosnippet>a</div><span data-nosnippet="x">b</span><p data-nosnippet>c</p>')
        self.assertEqual(result['snippet_controls']['data_nosnippet_elements'], 2)
        self.assertEqual(len(findings), 1)

    def test_unlimited_or_absent_rules_are_not_findings(self):
        for head in ['', '<meta name="robots" content="max-snippet:-1, max-image-preview:large">']:
            with self.subTest(head=head):
                self.assertEqual(self.finding(head)[1], [])


class ReservedRegionTests(unittest.TestCase):
    def codes(self, language):
        result = validate_hreflang({'annotations': [{'source_url': 'https://example.test/', 'language': language,
                                                     'target_url': 'https://example.test/'}]})
        return [(x['code'], x.get('suggested_region')) for x in result['findings']]

    def test_regions_that_google_ignores_are_reported(self):
        self.assertEqual(self.codes('en-UK'), [('reserved_region_code', 'GB')])
        self.assertEqual(self.codes('en-EU'), [('reserved_region_code', None)])

    def test_region_is_read_after_a_script_code(self):
        self.assertEqual(self.codes('zh-Hant-UK'), [('reserved_region_code', 'GB')])
        self.assertEqual(self.codes('zh-Hant-GB'), [])

    def test_valid_codes_and_the_ukrainian_language_are_not_reported(self):
        for language in ('en-GB', 'uk', 'uk-UA', 'zh-Hant', 'x-default'):
            with self.subTest(language=language):
                self.assertEqual(self.codes(language), [])


class SitemapDateTests(unittest.TestCase):
    def invalid(self, value):
        xml = ('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.test/</loc>'
               f'<lastmod>{value}</lastmod></url></urlset>')
        return validate_sitemap(xml.encode())['invalid_lastmod_rows']

    def test_w3c_year_and_month_dates_are_valid(self):
        for value in ('2026', '2026-12'):
            with self.subTest(value=value):
                self.assertEqual(self.invalid(value), [])

    def test_impossible_or_incomplete_dates_stay_invalid(self):
        for value in ('2026-13', '2026-00', '0000', '2026-1', '202612', '2026-12-23T10:00'):
            with self.subTest(value=value):
                self.assertEqual(self.invalid(value), [1])


if __name__ == '__main__':
    unittest.main()
