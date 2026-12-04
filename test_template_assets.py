"""Regression boundaries for reusable responsive images and long-lived assets."""
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent / 'site_generator'))
import template_assets as assets


class TemplateAssetTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / 'static').mkdir()
        self.patches = [patch.object(assets, 'ROOT', self.root), patch.object(assets, 'STATIC', self.root / 'static'), patch.object(assets, 'OUTPUT', self.root / 'build/static/immutable')]
        for p in self.patches:
            p.start()
        assets.version_url.cache_clear()
        assets.variants.cache_clear()
        Image.new('RGB', (1000, 625), '#113355').save(self.root / 'static/test.jpg')

    def tearDown(self):
        for p in self.patches:
            p.stop()
        assets.version_url.cache_clear()
        assets.variants.cache_clear()
        self.tmp.cleanup()

    def test_variants_exist_have_truthful_sizes_and_preserve_original(self):
        original = (self.root / 'static/test.jpg').read_bytes()
        for url, width, height, size in assets.variants('/static/test.jpg'):
            file = self.root / 'build' / url.lstrip('/')
            with Image.open(file) as image:
                self.assertEqual(image.size, (width, height))
                self.assertLessEqual(abs(height - width * 625 / 1000), .5)
            self.assertEqual(file.stat().st_size, size)
            self.assertIn(hashlib.sha256(file.read_bytes()).hexdigest()[:24], url)
        self.assertEqual((self.root / 'static/test.jpg').read_bytes(), original)

    def test_changed_content_changes_url_and_keeps_previous_file(self):
        old = assets.version_url('/static/test.jpg')
        Image.new('RGB', (20, 20), 'red').save(self.root / 'static/test.jpg')
        assets.version_url.cache_clear()
        new = assets.version_url('/static/test.jpg')
        self.assertNotEqual(old, new)
        self.assertTrue((self.root / 'build' / old.lstrip('/')).exists())

    def test_no_external_fetch_or_path_escape(self):
        for url in ['https://external.test/static/test.jpg', '/static/../secret.png', '/static/missing.jpg', '/static/test.jpg?token=x']:
            self.assertIsNone(assets.variants(url))
            self.assertEqual(assets.version_url(url), url)

    def test_seo_links_and_script_data_are_untouched(self):
        protected = '<script type="application/ld+json">{"image":"/static/test.jpg"}</script><a href="/static/test.jpg">download</a><meta content="/static/test.jpg">'
        html = protected + '<img src="/static/test.jpg"><style>x{background:url(\'/static/test.jpg\')}</style>'
        output = assets.compile_assets(html)
        self.assertTrue(output.startswith(protected))
        self.assertEqual(output.count('/static/immutable/'), 2)
        self.assertEqual(assets.compile_assets(output), output)

    def test_small_sources_are_not_upscaled(self):
        Image.new('RGBA', (100, 80), (255, 0, 0, 0)).save(self.root / 'static/small.png')
        choices = assets.variants('/static/small.png')
        self.assertEqual(len(choices), 1)
        self.assertEqual(choices[0][1:3], (100, 80))

class SharedAccessibilityTests(unittest.TestCase):
    def test_shared_text_colors_have_normal_text_contrast(self):
        import re
        import render_templates as render
        def luminance(value):
            values = [int(value[i:i+2], 16) / 255 for i in (0, 2, 4)]
            return sum(w * (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4)
                       for w, v in zip((.2126, .7152, .0722), values))
        muted = re.search(r'--muted: #([A-Fa-f0-9]{6})', render.SHARED_STYLE)[1]
        illustration = re.search(r'\.pli-ev-pack\{--brand:#([a-f0-9]{6})', render.PRIVATE_LABEL_ILLUSTRATION_STYLE)[1]
        pairs = [(muted, 'F5F9FA'), (muted, 'ECEFF3'), ('93C5FD', '0B2545')]
        pairs += [(illustration, background) for background in ['ffffff', '69c2c0', '5798b3', '4f9ea1', '62bdbc', '5aa4be']]
        for foreground, background in pairs:
            low, high = sorted([luminance(foreground), luminance(background)])
            self.assertGreaterEqual((high + .05) / (low + .05), 4.5, (foreground, background))

    def test_truelens_has_one_native_image_name_and_card_specific_sizes(self):
        import render_templates as render
        from bs4 import BeautifulSoup
        html = render.render_private_label_illustration('Mister Spex', 'truelens-premium-daily', '157px')
        image = BeautifulSoup(html, 'html.parser').img
        self.assertEqual(image['alt'], 'Illustrasjon, ikke et ekte produktbilde')
        self.assertNotIn('role', image.attrs)
        self.assertNotIn('aria-label', image.attrs)
        self.assertEqual(image['sizes'], '157px')


if __name__ == '__main__':
    unittest.main()
