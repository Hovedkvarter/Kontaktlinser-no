"""Prevent a missing WebP source from hiding an available original image."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).parent / "site_generator"))
import render_templates as render
from site_generator import validate_build as validate


class ProductImageFilesTests(unittest.TestCase):
    def test_home_variants_preserve_ratio_and_do_not_rewrite_unknown_sources(self):
        import json
        from urllib.parse import parse_qs, urlsplit
        manifest = json.loads((Path(__file__).parent / 'data/home_card_images.json').read_text())
        for url, entry in manifest['images'].items():
            html = render._home_card_image(url, 'Product')
            self.assertIn('srcset=', html)
            self.assertIn('sizes=', html)
            self.assertNotIn('src="' + url + '"', html)
            ow, oh = entry['original_dimensions']
            for variant in entry['variants']:
                query = parse_qs(urlsplit(variant['url']).query)
                self.assertEqual(int(query['width'][0]), variant['width'])
                self.assertEqual(int(query['height'][0]), variant['height'])
                self.assertLessEqual(abs(variant['height'] - oh * variant['width'] / ow), 0.5)
            # Product hero and schema selection keep their original reference.
            self.assertIn('src="' + url + '"', render._img_tag(url, 'Product'))
        unknown = 'https://example.org/image.jpg?token=unchanged'
        self.assertEqual(render._home_card_image(unknown, 'Product'), render._img_tag(unknown, 'Product'))

    def test_home_deferred_photos_keep_noscript_and_first_two_cards(self):
        import json
        from bs4 import BeautifulSoup
        root = Path(__file__).parent
        catalog = json.loads((root / 'site_generator/catalog_live.json').read_text())
        html = render.render_home_page(catalog)
        soup = BeautifulSoup(html, 'html.parser')
        cards = soup.select('.brand-grid > .brand-card')
        self.assertGreater(len(cards), 5)
        for card in cards[:2]:
            self.assertIsNone(card.find('template'))
        deferred = soup.select('.home-card-photo-template')
        self.assertGreater(len(deferred), 5)
        for template in deferred:
            fallback = template.find_next_sibling('noscript')
            self.assertEqual(template.decode_contents(), fallback.decode_contents())
            # No live img sibling may prefetch the supposedly deferred image.
            self.assertFalse(template.parent.find_all('img', recursive=False))
        picture = '<div class="brand-card-photo"><picture><source srcset="/a.webp"><img src="/a.jpg"></picture></div>'
        self.assertIn('<template', render._defer_home_card_photo(picture))
        self.assertIn('<noscript><picture>', render._defer_home_card_photo(picture))

    def test_original_is_used_until_webp_exists(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(render, '_REPO_ROOT', Path(tmp)):
            folder = Path(tmp) / 'static/products'
            folder.mkdir(parents=True)
            (folder / 'example.jpg').write_bytes(b'original')
            jpg = '/static/products/example.jpg'
            html = render._img_tag(jpg, 'Example')
            self.assertIn('src="' + jpg + '"', html)
            self.assertNotIn('<source', html)
            (folder / 'example.webp').write_bytes(b'webp')
            self.assertIn('srcset="/static/products/example.webp"', render._img_tag(jpg, 'Example'))

    def test_homepage_uses_private_label_package_photo(self):
        import json
        root = Path(__file__).parent
        catalog = json.loads((root / 'site_generator/catalog_live.json').read_text())
        labels = json.loads((root / 'private_labels.json').read_text())['labels']
        html = render.render_home_page(catalog, private_labels=labels)
        import re
        card = re.search(r'<a class="brand-card[^>]+href="/merke/iwear/">(.*?)</a>', html, re.S).group(1)
        from template_assets import variants
        self.assertIn(variants('/static/private-label/iwear-oxygen.jpg')[3][0], card)
        self.assertIn('alt="iWear"', card)
        self.assertNotIn('pli-iwear-pack', card)
        self.assertNotIn('/static/products/', card)

    def test_unavailable_pack_image_does_not_hide_valid_feed_alternative(self):
        unavailable = {
            "image_url": "https://www.interoptik.no/globalassets/from-pim/biotrue-oneday-presbyopia/40000573_20.jpg",
            "image_source": "affiliate_feed",
        }
        alternative = {
            "image_url": "https://example.com/confirmed-pack.jpg",
            "image_source": "affiliate_feed",
        }
        self.assertIsNone(render.pick_product_image([unavailable]))
        self.assertEqual(render.pick_product_image([unavailable, alternative]), alternative["image_url"])

    def test_illustration_fallback_and_original_priority(self):
        product = {'name': 'Example', 'brand_label': 'Example', 'offers': [],
                   'illustration_image': '/static/product-illustrations/example.svg'}
        url = render._product_image(product)
        self.assertEqual(url, product['illustration_image'])
        html = render._product_hero_visual(product, url)
        self.assertIn('Egen illustrasjon, ikke et ekte produktbilde.', html)
        self.assertIn('href="/om-produktillustrasjoner/">Les mer</a>', html)
        self.assertIn('alt="Egen illustrasjon av Example"', html)
        product['manual_image'] = '/static/products/original.jpg'
        self.assertEqual(render._product_image(product), product['manual_image'])
        self.assertNotIn('own-illustration-note', render._product_hero_visual(product, product['manual_image']))

    def test_all_easyvision_variants_have_labelled_visuals(self):
        import json
        labels = json.loads((Path(__file__).parent / 'private_labels.json').read_text())['labels']
        labels = [p for p in labels if p['chain'] == 'Specsavers']
        self.assertEqual(len(labels), 20)
        for label in labels:
            with self.subTest(slug=label['slug']):
                html = render.render_private_label_illustration(label['chain'], label['slug'])
                self.assertIsNotNone(html)
                self.assertIn('Illustrasjon, ikke et ekte produktbilde', html)
                self.assertIn(render.EASYVISION_ILLUSTRATIONS[label['slug']]['variant'], html)

    def test_wrong_pack_images_are_excluded(self):
        import json
        catalog = json.loads((Path(__file__).parent / 'site_generator/catalog_live.json').read_text())
        product = next(p for p in catalog['products'] if p['id'] == 'freshlook-oneday-30pk')
        self.assertEqual(render._product_image(product), product['illustration_image'])
        self.assertEqual(len(product['excluded_image_urls']), 3)

    def test_freshlook_illustration_regeneration_preserves_ten_pack(self):
        from scripts.generate_product_illustrations import ITEMS, illustration
        pid = 'freshlook-oneday-30pk'  # historical ID, not the pack size
        generated = illustration(*ITEMS[pid])
        self.assertIn('>10<tspan', generated)
        self.assertNotIn('>30<tspan', generated)
        self.assertEqual(generated, (Path(__file__).parent / 'static/product-illustrations' / f'{pid}.svg').read_text())

    def test_validator_checks_srcset_even_when_original_exists(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(validate, 'BUILD_DIR', Path(tmp)):
            root = Path(tmp)
            (root / 'static').mkdir()
            (root / 'static/original.jpg').write_bytes(b'original')
            (root / 'index.html').write_text('<picture><source srcset="/static/missing.webp 1x, /static/original.jpg 2x"><img src="/static/original.jpg"></picture><img src="https://example.org/external.jpg">')
            errors = []
            validate.check_local_image_files(errors)
            self.assertEqual(len(errors), 1)
            self.assertIn('/static/missing.webp', errors[0])
            (root / 'static/missing.webp').write_bytes(b'webp')
            errors = []
            validate.check_local_image_files(errors)
            self.assertEqual(errors, [])


if __name__ == '__main__':
    unittest.main()
