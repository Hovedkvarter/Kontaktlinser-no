"""Department shipping must follow the matched feed category."""
import json
import unittest
from pathlib import Path

from ingest_feed import map_adtraction_row, map_tradedoubler_row
from offer import compute_shipping_nok


class FeedShippingTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((Path(__file__).parent / 'sources_config.json').read_text())

    def offer(self, source, category, price=400):
        row = {'categories': [{'name': category}], 'offers': [{
            'sourceProductId': 'fixture', 'availability': 'in_stock',
            'productUrl': 'https://example.invalid/product',
            'priceHistory': [{'price': {'value': price}}],
        }]}
        return map_tradedoubler_row(row, {'fixture': 'example-product'}, self.config[source])[0]

    def test_apotek_and_lenses_have_different_thresholds(self):
        pharmacy = self.offer('shopping4net', 'Apotek > Øyne & Ører > Øyeplager')
        lenses = self.offer('shopping4net', 'Kontaktlinser > Dagslinser')
        self.assertEqual(pharmacy.shipping_nok, 0)
        self.assertEqual(lenses.shipping_nok, 39)
        self.assertEqual(pharmacy.shipping_policy['free_over'], 350)
        self.assertEqual(lenses.shipping_policy['free_over'], 700)
        self.assertEqual(compute_shipping_nok(349, pharmacy.shipping_policy), 39)
        self.assertEqual(compute_shipping_nok(350, pharmacy.shipping_policy), 0)
        self.assertEqual(compute_shipping_nok(700, lenses.shipping_policy), 0)

    def test_desosept_exact_skus_and_pharmacy_shipping(self):
        matching = json.loads((Path(__file__).parent / 'product_matching.json').read_text())
        apotek = self.config['apotekhjem']
        shop = self.config['shopping4net']
        target = 'desosept-15g'
        self.assertEqual(matching[apotek['network']]['96720'], target)
        self.assertEqual(matching[shop['network']]['ADS02-BL-15'], target)
        self.assertTrue(any(';q=desosept?' in url for url in shop['feed_urls']))
        a = {'id': '96720', 'price': '212 NOK', 'availability': 'in_stock',
             'link': 'https://example.invalid/apotek-affiliate'}
        s = {'categories': [{'name': 'Apotek > Øyne & Ører > Øyeplager'}],
             'offers': [{'sourceProductId': 'ADS02-BL-15', 'availability': 'in_stock',
                         'productUrl': 'https://example.invalid/shop-affiliate',
                         'priceHistory': [{'price': {'value': 219}}]}]}
        a_offer = map_adtraction_row(a, matching[apotek['network']], apotek)[0]
        s_offer = map_tradedoubler_row(s, matching[shop['network']], shop)[0]
        self.assertEqual((a_offer.product_id, s_offer.product_id), (target, target))
        self.assertEqual((a_offer.url, s_offer.url), (a['link'], s['offers'][0]['productUrl']))
        self.assertIsNone(a_offer.shipping_policy)
        self.assertEqual(s_offer.shipping_policy, {'free_over': 350, 'fee_nok': 39})
        self.assertEqual(s_offer.shipping_nok, 39)
        a['id'] = 'desosept-wrong-sku'
        s['offers'][0]['sourceProductId'] = 'desosept-wrong-sku'
        self.assertEqual(map_adtraction_row(a, matching[apotek['network']], apotek), [])
        self.assertEqual(map_tradedoubler_row(s, matching[shop['network']], shop), [])

    def test_other_retailer_keeps_its_default(self):
        offer = self.offer('lensway', 'Tilbehør')
        self.assertEqual(offer.shipping_policy, self.config['lensway']['shipping'])
        self.assertEqual(offer.shipping_nok, 50)


if __name__ == '__main__':
    unittest.main()
