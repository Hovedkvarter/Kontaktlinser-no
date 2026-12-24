"""Portable annual-cost contract for the NO, US and UK calculation cores.

Run directly with the default local core. Use PYTHONPATH to run against the
directory containing a different market's annual_cost.py. Inputs are synthetic
minor-unit amounts, with currency and offer eligibility supplied by each market.
"""
import sys
import unittest
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent / 'site_generator'))
from annual_cost import AnnualOffer, LensPlan, annual_cost, annual_quantity


class AnnualCostContractTests(unittest.TestCase):
    def test_whole_packs_and_replacement_intervals(self):
        cases = (
            ('daily', 90, 2, False, 7, (10, 730, 900, 170)),
            ('daily', 90, 2, True, 7, (9, 730, 810, 80)),
            ('daily', 90, 1, False, 7, (5, 365, 450, 85)),
            ('daily', 30, 2, False, 3, (12, 314, 360, 46)),
            ('weekly', 12, 2, False, 7, (10, 106, 120, 14)),
            ('fortnightly', 6, 2, False, 7, (10, 54, 60, 6)),
            ('fortnightly', 6, 2, True, 3, (9, 54, 54, 0)),
            ('monthly', 6, 2, False, 3, (4, 24, 24, 0)),
        )
        for interval, size, eyes, shared, days, expected in cases:
            with self.subTest(interval=interval, size=size, eyes=eyes, shared=shared, days=days):
                result = annual_quantity(LensPlan(size, interval), eyes, shared, days)
                self.assertEqual(tuple(result[k] for k in ('packs', 'used', 'purchased', 'leftover')), expected)

    def test_price_shipping_and_savings_in_each_local_currency(self):
        markets = (
            ('NOK', (27950, 28990, 30000, 5000), (279500, 289900, 10400), (289900, 294900, 5000)),
            ('USD', (2795, 2899, 3000, 500), (27950, 28990, 1040), (28990, 29490, 500)),
            ('GBP', (2095, 2199, 2300, 350), (20950, 21990, 1040), (21990, 22340, 350)),
        )
        plan = LensPlan(6, 'fortnightly')
        for currency, prices, without_shipping, with_shipping in markets:
            with self.subTest(currency=currency):
                low, threshold_price, higher, fee = prices
                offers = [
                    AnnualOffer('Unknown fee', low, currency),
                    AnnualOffer('Threshold shop', threshold_price, currency, None, threshold_price * 10),
                    AnnualOffer('Known fee', threshold_price, currency, fee),
                    AnnualOffer('Known fee', higher, currency, 0),
                ]
                standard = annual_cost(plan, offers, currency=currency)
                self.assertEqual(standard['currency'], currency)
                self.assertFalse(standard['include_shipping'])
                self.assertEqual(standard['packs'], 10)
                self.assertEqual(standard['stores'], 3)
                # The ordinary view deduplicates identical retailers by the lowest box price.
                self.assertEqual((standard['lowest'], standard['highest'], standard['saving']), without_shipping)
                self.assertTrue(all(r['shipping'] == 0 for r in standard['rows']))

                delivered = annual_cost(plan, offers, currency=currency, include_shipping=True)
                self.assertEqual((delivered['lowest'], delivered['highest'], delivered['saving']), with_shipping)
                self.assertEqual([r['retailer'] for r in delivered['rows']], ['Threshold shop', 'Known fee'])
                self.assertEqual(delivered['rows'][0]['shipping'], 0)
                self.assertEqual(delivered['rows'][1]['shipping'], fee)

    def test_shipping_fee_below_at_and_above_threshold(self):
        for currency in ('NOK', 'USD', 'GBP'):
            for price, fee in ((99, 27), (100, 0), (101, 0)):
                with self.subTest(currency=currency, price=price):
                    offers = [AnnualOffer('Retailer', price, currency, 27, 1000)]
                    result = annual_cost(LensPlan(6, 'fortnightly'), offers, currency=currency, include_shipping=True)
                    self.assertEqual(result['rows'][0]['shipping'], fee)
                    self.assertEqual(result['lowest'], price * 10 + fee)
                    self.assertIsNone(result['saving'])

    def test_unknown_shipping_and_wrong_currency(self):
        plan = LensPlan(6, 'fortnightly')
        for local, other in (('NOK', 'USD'), ('USD', 'GBP'), ('GBP', 'NOK')):
            with self.subTest(currency=local):
                offers = [AnnualOffer('Unknown delivery', 95, local)]
                result = annual_cost(plan, offers, currency=local, include_shipping=True)
                self.assertEqual(result['rows'], [])
                self.assertIsNone(result['lowest'])
                self.assertIsNone(result['saving'])
                with self.assertRaises(ValueError):
                    annual_cost(plan, [AnnualOffer('Other market', 95, other)], currency=local)


if __name__ == '__main__':
    unittest.main()
