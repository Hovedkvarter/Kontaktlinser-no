import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / 'site_generator'))
from annual_cost import AnnualOffer, LensPlan, annual_cost, annual_quantity
from annual_cost_view import adapt_offers, render_annual_cost
from render_templates import render_product_page, reconcile_product


class AnnualCostTests(unittest.TestCase):
    def test_daily_separate_prescriptions_round_per_eye(self):
        q = annual_quantity(LensPlan(90, 'daily'))
        self.assertEqual(q, dict(packs=10, used=730, purchased=900, leftover=170))
        self.assertEqual(annual_quantity(LensPlan(90, 'daily'), shared=True)['packs'], 9)
        self.assertEqual(annual_quantity(LensPlan(90, 'daily'), eyes=1)['packs'], 5)

    def test_other_replacement_intervals(self):
        for replacement, expected in [('weekly',106),('quarterly',8),('half_yearly',4)]:
            self.assertEqual(annual_quantity(LensPlan(2,replacement))['used'],expected)

    def test_part_time_dailies_and_calendar_replacement(self):
        self.assertEqual(annual_quantity(LensPlan(30, 'daily'), days_per_week=3)['used'], 314)
        self.assertEqual(annual_quantity(LensPlan(6, 'monthly'), days_per_week=3)['packs'], 4)
        q = annual_quantity(LensPlan(6, 'fortnightly'))
        self.assertEqual((q['used'], q['packs']), (54, 10))

    def test_documented_interval_matches_product_search_and_annual_purchase(self):
        from bs4 import BeautifulSoup
        from render_templates import build_search_index

        catalogue = json.loads(Path('site_generator/catalog_live.json').read_text())
        lenses = [p for p in catalogue['products'] if not p.get('solution_category')]
        by_id = {p['id']: p for p in lenses}
        index = {p['href']: p for p in build_search_index(lenses)}
        affected = {
            'acuvue-oasys-6pk': (6, 'fortnightly', '14 dager', 10),
            'acuvue-oasys-astigmatism-6pk': (6, 'fortnightly', '14 dager', 10),
            'acuvue-oasys-multifocal-6pk': (6, 'fortnightly', '14 dager', 10),
            'everclear-plus-1pk': (1, 'fortnightly', '14 dager', 54),
            'everclear-plus-6pk': (6, 'fortnightly', '14 dager', 10),
            'precision7-12pk': (12, 'weekly', '7 dager', 10),
            'precision7-27pk': (27, 'weekly', '7 dager', 4),
            'precision7-astigmatism-12pk': (12, 'weekly', '7 dager', 10),
            'precision7-astigmatism-27pk': (27, 'weekly', '7 dager', 4),
        }
        cases = {
            **affected,
            'dailies-total1-90pk': (90, 'daily', 'Daglig', 10),
            'biofinity-6pk': (6, 'monthly', 'Månedlig', 4),
        }
        now = datetime(2026, 12, 24, tzinfo=timezone.utc)
        offer = {
            "retailer": "Eksempelbutikk", "price_nok": 100, "shipping_nok": 0,
            "in_stock": True, "checked_at": now.isoformat(),
            "source": "scraper", "url": "https://example.com/product",
        }
        for pid, (pack, key, label, annual_packs) in cases.items():
            with self.subTest(product=pid):
                product = {**by_id[pid], 'offers': [offer]}
                url = f'/kontaktlinser/{product["brand_slug"]}/{product["slug"]}/'
                self.assertEqual(index[url]['replacement'], key)
                self.assertIn(label.lower(), index[url]['meta'])
                self.assertTrue(product['spec_sources'])
                page = BeautifulSoup(render_product_page(product, catalogue['categories'], now=now), 'html.parser')
                self.assertTrue(any(b.get_text(strip=True) == f'Bytteintervall: {label.lower()}'
                                    for b in page.select('.hero-badge')))
                schema = next(g for tag in page.select('script[type="application/ld+json"]')
                              for g in json.loads(tag.string).get('@graph', []) if g['@type'] == 'Product')
                self.assertEqual(next(p['value'] for p in schema['additionalProperty']
                                      if p['name'] == 'Bytteintervall'), label)
                specs = {r.th.get_text(strip=True): r.td.get_text(strip=True)
                         for r in page.select('table.specs-table tr')}
                self.assertEqual(specs['Bytteintervall'], label)
                widget = page.select_one('[data-annual-cost]')
                self.assertIsNotNone(widget)
                self.assertIn(f'{annual_packs} esker à {pack} linser',
                              widget.select_one('[data-annual-field="description"]').get_text())
                self.assertIn('Uten frakt', widget.select_one('[data-annual-field="basis"]').get_text())

    def test_unknown_interval_is_not_inferred_from_legacy_category(self):
        from lens_replacement import replacement_key
        from render_templates import _product_type_badges
        specs = [['Brukstid', 'Ubekreftet']]
        self.assertIsNone(replacement_key(specs))
        self.assertEqual(_product_type_badges(specs), [])

    def test_shipping_recomputed_for_whole_order(self):
        offers = [AnnualOffer('A', 10000, 'NOK', 5000, 100000), AnnualOffer('B', 10500, 'NOK', 0)]
        r = annual_cost(LensPlan(90, 'daily'), offers, currency='NOK', include_shipping=True)
        self.assertEqual((r['lowest'], r['saving']), (100000, 5000))

    def test_unknown_shipping_excluded_but_known_threshold_can_qualify(self):
        offers = [AnnualOffer('Unknown', 100, 'NOK'), AnnualOffer('Threshold', 200, 'NOK', None, 2000)]
        r = annual_cost(LensPlan(90, 'daily'), offers, currency='NOK', include_shipping=True)
        self.assertEqual((r['stores'], r['lowest'], r['saving']), (1, 2000, None))
        r = annual_cost(LensPlan(90, 'daily'), offers[:1], currency='NOK', include_shipping=True)
        self.assertIsNone(r['lowest'])

    def test_one_offer_per_store_and_exact_pennies(self):
        offers = [AnnualOffer('A', 76755, 'NOK'), AnnualOffer('A', 99999, 'NOK'), AnnualOffer('B', 108300, 'NOK')]
        r = annual_cost(LensPlan(90, 'daily'), offers, currency='NOK')
        self.assertEqual((r['stores'], r['lowest'], r['saving']), (2, 767550, 315450))
        self.assertIsNone(annual_cost(LensPlan(90, 'daily'), offers[:2], currency='NOK')['saving'])

    def test_currency_and_input_validation(self):
        with self.assertRaises(ValueError):
            annual_cost(LensPlan(30, 'daily'), [AnnualOffer('A', 100, 'GBP')], currency='NOK')
        for p in [LensPlan(0, 'daily'), LensPlan(30, 'unknown')]:
            with self.assertRaises(ValueError):
                annual_quantity(p)

    def test_adapter_excludes_stale_out_of_stock_and_invalid_prices(self):
        base = dict(retailer='A', price_nok=100, in_stock=True, is_stale=False)
        rows = [base, {**base, 'is_stale':True}, {**base, 'in_stock':False},
                {**base,'price_nok':float('nan')}, {**base,'price_nok':0}]
        self.assertEqual(len(adapt_offers(rows)), 1)

    def test_adapter_unknown_shipping_not_zero(self):
        row = dict(retailer='A', price_nok=100, in_stock=True, is_stale=False, shipping_policy={})
        self.assertIsNone(adapt_offers([row])[0].fee_minor)

    def test_unsupported_and_no_offers_hide_widget(self):
        self.assertEqual(render_annual_cost({'specs':[]}, [], 90, '10.12.2026'), '')
        self.assertEqual(render_annual_cost({'specs':[['Brukstid','Dagslinse']]}, [], 90, '10.12.2026'), '')

    def test_private_label_uses_verified_product_and_preserves_links(self):
        from render_templates import render_private_label_page
        from bs4 import BeautifulSoup
        c = json.loads(Path('site_generator/catalog_live.json').read_text())
        label = next(l for l in json.loads(Path('private_labels.json').read_text())['labels'] if l['slug']=='iwear-oxygen')
        p = next(p for p in c['products'] if p['id']==label['real_product_id'])
        now = datetime.fromisoformat(max(o['checked_at'] for o in p['offers']))
        old = BeautifulSoup(render_private_label_page(label,p,c['categories'],now=now,show_annual_cost=False),'html.parser')
        new = BeautifulSoup(render_private_label_page(label,p,c['categories'],now=now),'html.parser')
        widget = new.select_one('[data-annual-cost]')
        self.assertIn('Beregnet for '+p['name'],widget.text)
        self.assertEqual([a.get('href') for a in old.select('a')],[a.get('href') for a in new.select('a')])
        self.assertEqual(str(old.select_one('link[rel="canonical"]')),str(new.select_one('link[rel="canonical"]')))

    def test_opt_in_preserves_product_seo_and_offer_links(self):
        from bs4 import BeautifulSoup
        c = json.loads(Path('site_generator/catalog_live.json').read_text())
        p = next(p for p in c['products'] if p['id']=='dailies-total1-90pk')
        now = datetime.fromisoformat(max(o['checked_at'] for o in p['offers']))
        old = BeautifulSoup(render_product_page(p,c['categories'],now=now,show_annual_cost=False), 'html.parser')
        new = BeautifulSoup(render_product_page(p,c['categories'],now=now,show_annual_cost=True), 'html.parser')
        self.assertIsNone(old.select_one('[data-annual-cost]'))
        self.assertIsNotNone(new.select_one('[data-annual-cost]'))
        for selector in ['title','h1','link[rel="canonical"]','meta[name="description"]']:
            self.assertEqual(str(old.select_one(selector)),str(new.select_one(selector)))
        self.assertEqual([s.text for s in old.select('script[type="application/ld+json"]')],
                         [s.text for s in new.select('script[type="application/ld+json"]')])
        self.assertEqual([a.get('href') for a in old.select('a')], [a.get('href') for a in new.select('a')])

if __name__ == '__main__':
    unittest.main()
