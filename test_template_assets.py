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

if __name__ == '__main__':
    unittest.main()
