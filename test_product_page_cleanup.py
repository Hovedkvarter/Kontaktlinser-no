"""Regression checks: price basis, availability, same-model membership and alias."""
import copy
import json
import sys
import unittest
from datetime import datetime, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / 'site_generator'))
import render_templates as rt
from product_page_cleanup import render_pack_comparison, alias_page, ALIAS_PATHS
C = json.loads(Path('site_generator/catalog_live.json').read_text())
P = {p['id']: p for p in C['products']}
NOW = max(datetime.fromisoformat(o['checked_at']) for p in P.values() for o in p['offers'])

def render(p, by_id):
    return render_pack_comparison(p, by_id, NOW, rt.reconcile_product, rt.find_pack_siblings, rt._pack_size_from_id)

class CleanupTests(unittest.TestCase):
    def test_biomedics_precision7_verified_models(self):
        import re
        meta = {p['id']: p for p in json.loads(Path('products_meta.json').read_text())['products']}
        expected = json.loads("{\"biomedics-1day-xtra\":[\"Ocufilcon D (hydrogel)\",\"55 %\",\"8,6 mm (minus), 8,8 mm (pluss)\",\"14,2 mm\",\"26 ved −3,00 D\"],\"biomedics-1day-xtra-toric\":[\"Ocufilcon D (hydrogel)\",\"55 %\",\"8,7 mm\",\"14,5 mm\",\"18 ved −3,00 D\"],\"biomedics-55-evolution\":[\"Ocufilcon D (hydrogel)\",\"55 %\",\"8,6 / 8,9 mm (minus), 8,8 mm (pluss)\",\"14,2 mm\",\"26 ved −3,00 D\"],\"biomedics-toric\":[\"Ocufilcon D (hydrogel)\",\"55 %\",\"8,7 mm\",\"14,5 mm\",\"18 ved −3,00 D\"],\"precision7\":[\"Serafilcon A (silikonhydrogel)\",\"55 %\",\"8,4 mm\",\"14,2 mm\",\"149 ved −3,00 D\"],\"precision7-astigmatism\":[\"Serafilcon A (silikonhydrogel)\",\"55 %\",\"8,6 mm\",\"14,5 mm\",\"119 ved −3,00 D\"]}")
        seen = []
        for pid, product in P.items():
            model = re.sub(r'-\d+pk    def test_bausch_lomb_source_verified_models(self):
        import re
        meta = {p['id']: p for p in json.loads(Path('products_meta.json').read_text())['products']}
        expected = json.loads("{\"ultra\":[\"Samfilcon A (silikonhydrogel)\",\"46 %\",\"8,5 mm (Norge); 8,7 mm også oppgitt i UK\",\"14,2 mm\",\"163 ved −3,00 D\"],\"ultra-astigmatism\":[\"Samfilcon A (silikonhydrogel)\",\"46 %\",\"8,6 mm\",\"14,5 mm\",\"114 ved −3,00 D\"],\"ultra-presbyopia\":[\"Samfilcon A (silikonhydrogel)\",\"46 %\",\"8,5 mm\",\"14,2 mm\",\"163 ved −3,00 D\"],\"ultra-oneday\":[\"Kalifilcon A (silikonhydrogel)\",\"55 %\",\"8,6 mm\",\"14,2 mm\",\"134 ved −3,00 D\"],\"ultra-oneday-multifocal\":[\"Kalifilcon A (silikonhydrogel)\",\"55 %\",\"8,6 mm\",\"14,2 mm\",\"134 ved −3,00 D\"],\"biotrue-oneday\":[\"Nesofilcon A (hydrogel)\",\"78 %\",\"8,6 mm\",\"14,2 mm\",\"42 ved −3,00 D\"],\"biotrue-oneday-astigmatism\":[\"Nesofilcon A (hydrogel)\",\"78 %\",\"8,4 mm\",\"14,5 mm\",\"42 ved −3,00 D\"],\"biotrue-oneday-presbyopia\":[\"Nesofilcon A (hydrogel)\",\"78 %\",\"8,6 mm\",\"14,2 mm\",\"42 ved −3,00 D\"],\"purevision2\":[\"Balafilcon A (silikonhydrogel)\",\"36 %\",\"8,6 mm\",\"14,0 mm\",\"130 ved −3,00 D\"],\"purevision2-astigmatism\":[\"Balafilcon A (silikonhydrogel)\",\"36 %\",\"8,9 mm\",\"14,5 mm\",\"91 ved −3,00 D\"],\"purevision2-presbyopia\":[\"Balafilcon A (silikonhydrogel)\",\"36 %\",\"8,6 mm\",\"14,0 mm\",\"130 ved −3,00 D\"],\"purevision\":[\"Balafilcon A (silikonhydrogel)\",\"36 %\",\"8,3 / 8,6 mm (USA)\",\"14,0 mm\",\"\"],\"purevision-multifocal\":[\"Balafilcon A (silikonhydrogel)\",\"36 %\",\"8,6 mm\",\"14,0 mm\",\"112 ved −3,00 D\"],\"soflens-59\":[\"Hilafilcon B (hydrogel)\",\"59 %\",\"8,6 mm\",\"14,2 mm\",\"22 ved −3,00 D\"],\"soflens-daily-disposable\":[\"Hilafilcon B (hydrogel)\",\"59 %\",\"8,6 mm\",\"14,2 mm\",\"24 ved −3,00 D\"],\"soflens-daily-disposable-astigmatism\":[\"Hilafilcon B (hydrogel)\",\"59 %\",\"8,6 mm\",\"14,2 mm\",\"18 ved −3,00 D\"],\"soflens-toric\":[\"Alphafilcon A (hydrogel)\",\"66 %\",\"8,5 mm\",\"14,5 mm\",\"16 ved −3,00 D\"],\"soflens-multifocal\":[\"Polymacon (hydrogel)\",\"38,6 %\",\"8,5 / 8,8 mm (UK)\",\"14,5 mm\",\"8,4 ved −3,00 D\"],\"soflens-38\":[\"Polymacon (hydrogel)\",\"38,6 %\",\"8,4 / 8,7 / 9,0 mm (UK)\",\"14,0 mm\",\"24,3 ved −3,00 D\"]}")
        seen = []
        for pid, product in P.items():
            model = re.sub(r'-\d+pk$', '', pid)
            if model not in expected:
                continue
            seen.append(pid)
            with self.subTest(pid=pid):
                spec = dict(product['specs'])
                self.assertEqual([spec.get(k, '') for k in ('Materiale', 'Vanninnhold', 'Basiskurve', 'Diameter', 'Dk/t')], expected[model])
                self.assertEqual(product['specs'], meta[pid]['specs'])
                self.assertEqual(product['spec_sources'], meta[pid]['spec_sources'])
                html = rt.render_product_page(product, C['categories'], P, [], NOW)
                for source in product['spec_sources']:
                    self.assertIn(source['url'], html)
                if model.startswith('ultra-oneday'):
                    self.assertIn('Kalifilcon A', html)
        self.assertEqual(len(seen), 23)

    def test_alcon_aquacomfort_and_total30_model_specs(self):
        import re
        meta = {p['id']: p for p in json.loads(Path('products_meta.json').read_text())['products']}
        expected = {
            'dailies-aquacomfort-plus': ('8,7 mm', '14,0 mm', '26', 'Sfærisk'),
            'dailies-aquacomfort-plus-toric': ('8,8 mm', '14,4 mm', '26', 'Torisk'),
            'dailies-aquacomfort-plus-multifocal': ('8,7 mm', '14,0 mm', '26', 'Multifokal'),
            'total30': ('8,4 mm', '14,2 mm', '154', 'Sfærisk'),
            'total30-astigmatism': ('8,6 mm', '14,5 mm', '123', 'Torisk'),
            'total30-multifocal': ('8,4 mm', '14,2 mm', '154', 'Multifokal'),
        }
        seen = []
        for pid, product in P.items():
            model = re.sub(r'-\d+pk$', '', pid)
            if model not in expected:
                continue
            seen.append(pid)
            with self.subTest(pid=pid):
                spec = dict(product['specs'])
                bc, dia, dk, design = expected[model]
                self.assertEqual((spec['Basiskurve'], spec['Diameter'], spec['Dk/t'].split()[0], spec['Linsetype']), (bc, dia, dk, design))
                self.assertEqual(product['specs'], meta[pid]['specs'])
                self.assertEqual(product['spec_sources'], meta[pid]['spec_sources'])
                html = rt.render_product_page(product, C['categories'], P, [], NOW)
                for source in product['spec_sources']:
                    self.assertIn(source['url'], html)
                self.assertIn(bc, html)
                self.assertIn(dia, html)
        self.assertEqual(len(seen), 10)

    def test_three_sizes_and_no_toric(self):
        h=render(P['dailies-aquacomfort-plus-90pk'],P)
        for n in (30,90,180):self.assertIn(f'>{n} linser',h)
        self.assertNotIn('toric',h)
        self.assertIn('uten frakt',h)
        self.assertEqual(h.count('aria-current="page"'),1)

    def test_shipping_cannot_change_unit_price(self):
        p=copy.deepcopy(P['dailies-total1-180pk']);q=copy.deepcopy(P['dailies-total1-90pk'])
        p['offers']=[{**p['offers'][0],'price_nok':1800,'shipping_nok':0,'retailer':'Test A','checked_at':NOW.isoformat(),'in_stock':True}]
        q['offers']=[{**q['offers'][0],'price_nok':720,'shipping_nok':900,'retailer':'Test B','checked_at':NOW.isoformat(),'in_stock':True}]
        h=render(p,{p['id']:p,q['id']:q})
        self.assertIn('8,00 kr/linse',h);self.assertIn('20 % lavere enhetspris',h)
        q['offers'][0]['shipping_nok']=0
        self.assertEqual(h,render(p,{p['id']:p,q['id']:q}))

    def test_stale_and_out_of_stock_cannot_generate_savings(self):
        p=copy.deepcopy(P['dailies-total1-180pk']);q=copy.deepcopy(P['dailies-total1-90pk'])
        q['offers']=[{**q['offers'][0],'price_nok':1,'shipping_nok':0,'checked_at':(NOW-timedelta(days=10)).isoformat(),'in_stock':True}]
        self.assertIn('Ingen fersk pris tilgjengelig',render(p,{p['id']:p,q['id']:q}))
        q['offers'][0].update(checked_at=NOW.isoformat(),in_stock=False)
        self.assertIn('Ingen fersk pris tilgjengelig',render(p,{p['id']:p,q['id']:q}))

    def test_alias_is_not_another_product_page(self):
        for old,target in ALIAS_PATHS.items():
            h=alias_page(target)
            self.assertIn('rel="canonical"',h);self.assertIn('content="0;url='+target,h)
            self.assertNotIn('application/ld+json',h);self.assertNotIn('noindex',h)

    def test_sources_and_pack_module_above_history(self):
        p=P['everclear-ultimate1-30pk'];h=rt.render_product_page(p,C['categories'],P,[],NOW)
        self.assertIn('Midafilcon A',h);self.assertIn('8,4 mm',h);self.assertIn('14,2 mm',h)
        self.assertIn('https://www.visiondirect.ie/everclear-ultimate-1',h)
        self.assertLess(h.index('<section class="pack-comparison"'),h.index('<section class="annual-cost'))


    def test_offer_shipping_unknown_free_paid_and_threshold(self):
        def member(price, policy, fee):
            row = dict(price_nok=price, shipping_policy=policy, shipping_nok=fee)
            return json.loads('{"price": 1' + rt._schema_shipping(row) + '}')

        for policy in (None, {}, {'free_over': 400}, {'fee_nok': None}):
            self.assertNotIn('shippingDetails', member(100, policy, 0))
        policy = {'free_over': 400, 'fee_nok': 49}
        for price, fee in [(399, 49), (400, 0), (401, 0)]:
            self.assertEqual(member(price, policy, fee)['shippingDetails']['shippingRate']['value'], fee)
        self.assertNotIn('shippingDetails', member(399, policy, 0))
        self.assertEqual(member(100, {'fee_nok': 0}, 0)['shippingDetails']['shippingRate']['value'], 0)
        unknown = dict(price_nok=10, shipping_policy=None, in_stock=True)
        known = dict(price_nok=20, shipping_policy=policy, in_stock=True)
        self.assertEqual(rt._savings_eligible_offers([unknown, known], True), [known])

    def test_unknown_shipping_is_omitted_from_rendered_offers(self):
        from bs4 import BeautifulSoup
        for pid in ['clearlii-daily-30pk', 'renu-multipurpose-360ml']:
            product = copy.deepcopy(P[pid])
            product['offers'] = [dict(next(o for q in P.values() for o in q['offers']),
                retailer='Testbutikk', shipping_policy=None, shipping_nok=0,
                in_stock=True, is_stale=False, checked_at=NOW.isoformat(),
                product_id=pid, price_nok=115)]
            if 'solution_category' in product:
                html = rt.render_solution_product_page(product, NOW)
            else:
                html = rt.render_product_page(product,C['categories'],P,[],NOW)
            self.assertIn('Frakt beregnes i kassen', html)
            nodes = BeautifulSoup(html, 'html.parser').select('script[type="application/ld+json"]')
            offers = [o for node in nodes for obj in json.loads(node.string).get('@graph', [])
                      if obj.get('@type') == 'Product' for o in obj['offers']['offers']]
            self.assertEqual([o['price'] for o in offers], [115])
            self.assertNotIn('shippingDetails', offers[0])

    def test_article_date_is_per_path_and_required(self):
        from datetime import date
        from unittest.mock import patch
        import lens_news
        paths = set(lens_news.PAGES) - {'/nyheter/'}
        self.assertEqual(paths, set(lens_news.PUBLICATION_DATES))
        for path in paths:
            stamp = lens_news.PUBLICATION_DATES[path].isoformat()
            html = lens_news.render(path)
            self.assertIn(f'<time datetime="{stamp}">', html)
            self.assertIn(f'"datePublished": "{stamp}"', html)
        path = '/nyheter/myday-toric-multifocal/'
        with patch.dict(lens_news.PUBLICATION_DATES, {path: date(2027, 1, 5)}):
            html = lens_news.render(path)
            self.assertIn('5. januar 2027', html)
            self.assertIn('"datePublished": "2027-01-05"', html)
            self.assertNotIn('datePublished', lens_news.render('/nyheter/'))

    def test_dailies_total1_model_specific_facts(self):
        meta = {p['id']: p for p in json.loads(Path('products_meta.json').read_text())['products']}
        cases = [
            ('', (30, 90, 180), '8,5', '14,1', '156', 'Sfærisk', 'dailies-total1/'),
            ('astigmatism-', (30, 90), '8,6', '14,5', '127', 'Torisk', 'dailies-total1-astigmatism/'),
            ('multifocal-', (30, 90), '8,5', '14,1', '156', 'Multifokal', 'dailies-total1-multifocal/'),
        ]
        for design, sizes, bc, dia, oxygen, lens_type, source_suffix in cases:
            for size in sizes:
                pid = f'dailies-total1-{design}{size}pk'
                with self.subTest(product=pid):
                    product = P[pid]
                    specs = dict(product['specs'])
                    self.assertEqual(product['specs'], meta[pid]['specs'])
                    self.assertEqual(product['spec_sources'], meta[pid]['spec_sources'])
                    self.assertEqual(specs['Basiskurve'], bc + ' mm')
                    self.assertEqual(specs['Diameter'], dia + ' mm')
                    self.assertEqual(specs['Dk/t'], oxygen + ' ved −3,00 D')
                    self.assertEqual(specs['Linsetype'], lens_type)
                    self.assertEqual('Addisjon' in specs, design == 'multifocal-')
                    self.assertTrue(product['spec_sources'][1]['url'].endswith(source_suffix))
                    html = rt.render_product_page(product, C['categories'], P, [], NOW)
                    self.assertIn(specs['Dk/t'], html)
                    for source in product['spec_sources']:
                        self.assertIn(source['url'], html)

    def test_acuvue_biofinity_model_specific_facts(self):
        from bs4 import BeautifulSoup
        meta = {p['id']: p for p in json.loads(Path('products_meta.json').read_text())['products']}
        expected = {'acuvue-moist-30pk': ('8,5 / 9,0 mm',
                               '14,2 mm',
                               '25,5 ved −3,00 D',
                               'https://www.jnjvisionpro.com/en-no/products/1-day-acuvue-moist/'),
         'acuvue-moist-90pk': ('8,5 / 9,0 mm',
                               '14,2 mm',
                               '25,5 ved −3,00 D',
                               'https://www.jnjvisionpro.com/en-no/products/1-day-acuvue-moist/'),
         'acuvue-moist-astigmatism-30pk': ('8,5 mm',
                                           '14,5 mm',
                                           '23,8 ved −3,00 D',
                                           'https://www.jnjvisionpro.com/en-no/products/1-day-acuvue-moist-astigmatism/'),
         'acuvue-moist-astigmatism-90pk': ('8,5 mm',
                                           '14,5 mm',
                                           '23,8 ved −3,00 D',
                                           'https://www.jnjvisionpro.com/en-no/products/1-day-acuvue-moist-astigmatism/'),
         'acuvue-moist-multifocal-30pk': ('8,4 mm',
                                          '14,3 mm',
                                          '25,5 (produsentens referanseverdi)',
                                          'https://www.jnjvisionpro.com/en-no/products/1-day-acuvue-moist-multifocal/'),
         'acuvue-moist-multifocal-90pk': ('8,4 mm',
                                          '14,3 mm',
                                          '25,5 (produsentens referanseverdi)',
                                          'https://www.jnjvisionpro.com/en-no/products/1-day-acuvue-moist-multifocal/'),
         'acuvue-oasys-1day-astigmatism-30pk': ('8,5 mm',
                                                '14,3 mm',
                                                '129 ved −3,00 D',
                                                'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-1-day-astigmatism/'),
         'acuvue-oasys-1day-astigmatism-90pk': ('8,5 mm',
                                                '14,3 mm',
                                                '129 ved −3,00 D',
                                                'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-1-day-astigmatism/'),
         'acuvue-oasys-1day-hydraluxe-180pk': ('8,5 / 9,0 mm',
                                               '14,3 mm',
                                               '121 ved −3,00 D',
                                               'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-1-day-hydraluxe/'),
         'acuvue-oasys-1day-hydraluxe-30pk': ('8,5 / 9,0 mm',
                                              '14,3 mm',
                                              '121 ved −3,00 D',
                                              'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-1-day-hydraluxe/'),
         'acuvue-oasys-1day-hydraluxe-90pk': ('8,5 / 9,0 mm',
                                              '14,3 mm',
                                              '121 ved −3,00 D',
                                              'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-1-day-hydraluxe/'),
         'acuvue-oasys-6pk': ('8,4 / 8,8 mm',
                              '14,0 mm',
                              '147 ved −3,00 D',
                              'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-2-week/'),
         'acuvue-oasys-astigmatism-6pk': ('8,6 mm',
                                          '14,5 mm',
                                          '129 (produsentens referanseverdi)',
                                          'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-2-week-astigmatism/'),
         'acuvue-oasys-max-1day-30pk': ('8,5 / 9,0 mm',
                                        '14,3 mm',
                                        '121 ved −3,00 D',
                                        'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-max-1-day/'),
         'acuvue-oasys-max-1day-90pk': ('8,5 / 9,0 mm',
                                        '14,3 mm',
                                        '121 ved −3,00 D',
                                        'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-max-1-day/'),
         'acuvue-oasys-max-1day-astigmatism-30pk': ('8,5 mm',
                                                    '14,3 mm',
                                                    '129 ved −3,00 D',
                                                    'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-max-1-day-for-astigmatism/'),
         'acuvue-oasys-max-1day-multifocal-30pk': ('8,4 mm',
                                                   '14,3 mm',
                                                   '147 (produsentens referanseverdi)',
                                                   'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-max-1-day-multifocal/'),
         'acuvue-oasys-max-1day-multifocal-90pk': ('8,4 mm',
                                                   '14,3 mm',
                                                   '147 (produsentens referanseverdi)',
                                                   'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-max-1-day-multifocal/'),
         'acuvue-oasys-max-1day-multifocal-astigmatism-30pk': ('8,5 mm',
                                                               '14,3 mm',
                                                               '129 ved −3,00 D',
                                                               'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-max-1-day-multifocal-for-astigmatism/'),
         'acuvue-oasys-multifocal-6pk': ('8,4 mm',
                                         '14,3 mm',
                                         '147 (produsentens referanseverdi)',
                                         'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-multifocal/'),
         'acuvue-vita-6pk': ('8,4 / 8,8 mm',
                             '14,0 mm',
                             '147 ved −3,00 D',
                             'https://www.jnjvisionpro.com/en-gb/products/acuvue-vita/'),
         'biofinity-6pk': ('8,6 mm',
                           '14,0 mm',
                           '171 ved −3,00 D',
                           'https://coopervision.no/practitioner/kontaktlinser/biofinity-kontaktlinser'),
         'biofinity-energys-6pk': ('8,6 mm',
                                   '14,0 mm',
                                   '171 ved −3,00 D',
                                   'https://coopervision.no/practitioner/kontaktlinser/biofinity-energys'),
         'biofinity-multifocal-3pk': ('8,6 mm',
                                      '14,0 mm',
                                      '142 ved −3,00 D (N-linse, ADD +1,00 D)',
                                      'https://coopervision.no/practitioner/kontaktlinser/biofinity-multifocal'),
         'biofinity-multifocal-6pk': ('8,6 mm',
                                      '14,0 mm',
                                      '142 ved −3,00 D (N-linse, ADD +1,00 D)',
                                      'https://coopervision.no/practitioner/kontaktlinser/biofinity-multifocal'),
         'biofinity-multifocal-toric-3pk': ('8,7 mm',
                                            '14,5 mm',
                                            '116 ved −3,00 D',
                                            'https://coopervision.no/practitioner/our-products/biofinity-familien/biofinity-toric-multifocal'),
         'biofinity-toric-3pk': ('8,7 mm',
                                 '14,5 mm',
                                 '116 ved −3,00 D',
                                 'https://coopervision.no/practitioner/kontaktlinser/biofinity-toric'),
         'biofinity-toric-6pk': ('8,7 mm',
                                 '14,5 mm',
                                 '116 ved −3,00 D',
                                 'https://coopervision.no/practitioner/kontaktlinser/biofinity-toric'),
         'biofinity-xr-3pk': ('8,6 mm',
                              '14,0 mm',
                              '171 (referanseverdi; varierer med styrke)',
                              'https://coopervision.no/practitioner/kontaktlinser/biofinity-kontaktlinser'),
         'biofinity-xr-6pk': ('8,6 mm',
                              '14,0 mm',
                              '171 (referanseverdi; varierer med styrke)',
                              'https://coopervision.no/practitioner/kontaktlinser/biofinity-kontaktlinser'),
         'biofinity-xr-toric-3pk': ('8,7 mm',
                                    '14,5 mm',
                                    '116 (referanseverdi; varierer med styrke)',
                                    'https://coopervision.no/practitioner/kontaktlinser/biofinity-toric'),
         'biofinity-xr-toric-6pk': ('8,7 mm',
                                    '14,5 mm',
                                    '116 (referanseverdi; varierer med styrke)',
                                    'https://coopervision.no/practitioner/kontaktlinser/biofinity-toric')}
        for pid, (bc, dia, oxygen, url) in expected.items():
            with self.subTest(product=pid):
                product = P[pid]
                specs = dict(product['specs'])
                self.assertEqual(product['specs'], meta[pid]['specs'])
                self.assertEqual(product['spec_sources'], meta[pid]['spec_sources'])
                self.assertEqual((specs['Basiskurve'], specs['Diameter'], specs['Dk/t']), (bc, dia, oxygen))
                self.assertEqual(product['spec_sources'][0]['url'], url)
                page = BeautifulSoup(rt.render_product_page(product, C['categories'], P, [], NOW), 'html.parser')
                self.assertIn(oxygen, page.get_text())
                for source in product['spec_sources']:
                    self.assertTrue(page.find('a', href=source['url']))
                graph = [node for tag in page.select('script[type="application/ld+json"]')
                         for node in json.loads(tag.string).get('@graph', [])]
                schema_product = next((node for node in graph if node.get('@type') == 'Product'), None)
                if schema_product is None:
                    self.assertFalse(any(o.get('in_stock') and not o.get('is_stale') for o in product['offers']))
                    continue  # No offer: existing template intentionally omits Product schema.
                schema_specs = {prop['name']: prop['value'] for prop in schema_product['additionalProperty']}
                self.assertEqual(schema_specs['Dk/t'], oxygen)
                self.assertEqual(schema_specs['Basiskurve'], bc)

    def test_myday_clariti_air_optix_model_specific_facts(self):
        import re
        from bs4 import BeautifulSoup
        meta = {p['id']: p for p in json.loads(Path('products_meta.json').read_text())['products']}
        expected = {
            'myday': ('8,4', '14,2', '100', '54'),
            'myday-toric': ('8,6', '14,5', '80', '54'),
            'myday-multifocal': ('8,4', '14,2', '100', '54'),
            'myday-misight-1day': ('8,4', '14,2', '100', '54'),
            'misight-1day': ('8,7', '14,2', '28', '60'),
            'clariti-1day': ('8,6', '14,1', '86', '56'),
            'clariti-1day-toric': ('8,6', '14,3', '57', '56'),
            'clariti-1day-multifocal': ('8,6', '14,1', '86', '56'),
            'clariti-1day-multifocal-3add': ('8,6', '14,1', '86', '56'),
            'air-optix-colors': ('8,6', '14,2', '138', '33'),
            'air-optix-hydraglyde': ('8,6', '14,2', '138', '33'),
            'air-optix-hydraglyde-multifocal': ('8,6', '14,2', '138', '33'),
            'air-optix-hydraglyde-astigmatism': ('8,7', '14,5', '108', '33'),
            'air-optix-night-day-aqua': ('8,4 / 8,6', '13,8', '175', '24'),
            'air-optix-aqua': ('8,6', '14,2', '138', '33'),
        }
        count = 0
        for pid, product in P.items():
            model = re.sub(r'-[0-9]+pk$', '', pid)
            if model not in expected:
                continue
            count += 1
            with self.subTest(product=pid):
                bc, dia, dk, water = expected[model]
                specs = dict(product['specs'])
                self.assertEqual(product['specs'], meta[pid]['specs'])
                self.assertEqual(product['spec_sources'], meta[pid]['spec_sources'])
                self.assertEqual(specs['Basiskurve'], bc + ' mm')
                self.assertEqual(specs['Diameter'], dia + ' mm')
                self.assertEqual(specs['Dk/t'], dk + ' ved −3,00 D')
                self.assertEqual(specs['Vanninnhold'], water + ' %')
                self.assertTrue(product['spec_sources'])
                page = BeautifulSoup(rt.render_product_page(product, C['categories'], P, [], NOW), 'html.parser')
                self.assertIn(specs['Dk/t'], page.get_text())
                for source in product['spec_sources']:
                    self.assertTrue(page.find('a', href=source['url']))
                graph = [node for tag in page.select('script[type="application/ld+json"]')
                         for node in json.loads(tag.string).get('@graph', [])]
                schema = next((node for node in graph if node.get('@type') == 'Product'), None)
                if schema is None:
                    self.assertFalse(any(o.get('in_stock') and not o.get('is_stale') for o in product['offers']))
                    continue
                props = {prop['name']: prop['value'] for prop in schema['additionalProperty']}
                for name in ('Dk/t', 'Basiskurve', 'Diameter', 'Vanninnhold'):
                    self.assertEqual(props[name], specs[name])
        self.assertEqual(count, 19)
        self.assertEqual(dict(P['clariti-1day-multifocal-30pk']['specs'])['Addisjon'], 'Lav / høy')
        self.assertEqual(dict(P['clariti-1day-multifocal-3add-30pk']['specs'])['Addisjon'], 'Lav / middels / høy')

    def test_proclear_avaira_live_model_specific_facts(self):
        import re
        from bs4 import BeautifulSoup
        meta = {p['id']: p for p in json.loads(Path('products_meta.json').read_text())['products']}
        expected = {
            'avaira-vitality': ('Fanfilcon A', '55', '8,4', '14,2', '112'),
            'avaira-vitality-toric': ('Fanfilcon A', '55', '8,5', '14,5', '90'),
            'live': ('Somofilcon A', '56', '8,6', '14,0', '86'),
            'proclear-1day': ('Omafilcon A', '60', '8,7', '14,2', '28'),
            'proclear-1day-multifocal': ('Omafilcon A', '60', '8,7', '14,2', '28'),
            'proclear-sphere': ('Omafilcon B', '62', '8,2 / 8,6', '14,2', '36'),
            'proclear-toric': ('Omafilcon B', '62', '8,4 / 8,8', '14,4', '16 / 19,4 / 23,7'),
            'proclear-toric-xr': ('Omafilcon B', '62', '8,4 / 8,8', '14,4', '10,4 / 13,9'),
            'proclear-multifocal': ('Omafilcon B', '62', '8,7', '14,4', '14'),
            'proclear-multifocal-xr': ('Omafilcon B', '62', '8,7', '14,4', '14,0–16,7'),
            'proclear-multifocal-toric': ('Omafilcon B', '62', '8,4 / 8,8', '14,4', '14,5–17,7'),
        }
        count = 0
        for pid, product in P.items():
            model = re.sub(r'-[0-9]+pk$', '', pid)
            if model not in expected:
                continue
            count += 1
            with self.subTest(product=pid):
                material, water, bc, dia, dk = expected[model]
                specs = dict(product['specs'])
                self.assertEqual(product['specs'], meta[pid]['specs'])
                self.assertEqual(product['spec_sources'], meta[pid]['spec_sources'])
                self.assertTrue(specs['Materiale'].startswith(material + ' ('))
                self.assertEqual(specs['Vanninnhold'], water + ' %')
                self.assertEqual(specs['Basiskurve'], bc + ' mm')
                self.assertEqual(specs['Diameter'], dia + ' mm')
                self.assertTrue(specs['Dk/t'].startswith(dk + ' ved −3,00 D'))
                self.assertTrue(product['spec_sources'])
                page = BeautifulSoup(rt.render_product_page(product, C['categories'], P, [], NOW), 'html.parser')
                self.assertIn(specs['Dk/t'], page.get_text())
                for source in product['spec_sources']:
                    self.assertTrue(page.find('a', href=source['url']))
                graph = [node for tag in page.select('script[type="application/ld+json"]')
                         for node in json.loads(tag.string).get('@graph', [])]
                schema = next((node for node in graph if node.get('@type') == 'Product'), None)
                if schema is None:
                    self.assertFalse(any(o.get('in_stock') and not o.get('is_stale') for o in product['offers']))
                    continue
                props = {prop['name']: prop['value'] for prop in schema['additionalProperty']}
                for name in ('Materiale', 'Dk/t', 'Basiskurve', 'Diameter', 'Vanninnhold'):
                    self.assertEqual(props[name], specs[name])
        self.assertEqual(count, 15)
        self.assertNotIn('Sylinder', dict(P['proclear-multifocal-xr-3pk']['specs']))
        self.assertIn('Sylinder', dict(P['proclear-multifocal-toric-3pk']['specs']))

    def test_precision1_model_specific_facts(self):
        for size in (30, 90):
            for design, bc, dia, oxygen in [('', '8,3', '14,2', '100'), ('astigmatism-', '8,5', '14,5', '90')]:
                product = P[f'precision1-{design}{size}pk']
                specs = dict(product['specs'])
                self.assertEqual(specs['Basiskurve'], bc + ' mm')
                self.assertEqual(specs['Diameter'], dia + ' mm')
                self.assertEqual(specs['Dk/t'], oxygen + ' ved −3,00 D')
                html = rt.render_product_page(product,C['categories'],P,[],NOW)
                self.assertIn(specs['Dk/t'], html)
                for source in product['spec_sources']:
                    self.assertIn(source['url'], html)

if __name__=='__main__':unittest.main()
, '', pid)
            if model not in expected:
                continue
            seen.append(pid)
            with self.subTest(pid=pid):
                spec = dict(product['specs'])
                self.assertEqual([spec[k] for k in ('Materiale', 'Vanninnhold', 'Basiskurve', 'Diameter', 'Dk/t')], expected[model])
                self.assertEqual(product['specs'], meta[pid]['specs'])
                self.assertEqual(product['spec_sources'], meta[pid]['spec_sources'])
                self.assertGreaterEqual(len(product['spec_sources']), 1)
                html = rt.render_product_page(product, C['categories'], P, [], NOW)
                for source in product['spec_sources']:
                    self.assertIn(source['url'], html)
                if model == 'biomedics-1day-xtra-toric':
                    self.assertNotIn('UV-filter', spec)
        self.assertEqual(len(seen), 9)

    def test_bausch_lomb_source_verified_models(self):
        import re
        meta = {p['id']: p for p in json.loads(Path('products_meta.json').read_text())['products']}
        expected = json.loads("{\"ultra\":[\"Samfilcon A (silikonhydrogel)\",\"46 %\",\"8,5 mm (Norge); 8,7 mm også oppgitt i UK\",\"14,2 mm\",\"163 ved −3,00 D\"],\"ultra-astigmatism\":[\"Samfilcon A (silikonhydrogel)\",\"46 %\",\"8,6 mm\",\"14,5 mm\",\"114 ved −3,00 D\"],\"ultra-presbyopia\":[\"Samfilcon A (silikonhydrogel)\",\"46 %\",\"8,5 mm\",\"14,2 mm\",\"163 ved −3,00 D\"],\"ultra-oneday\":[\"Kalifilcon A (silikonhydrogel)\",\"55 %\",\"8,6 mm\",\"14,2 mm\",\"134 ved −3,00 D\"],\"ultra-oneday-multifocal\":[\"Kalifilcon A (silikonhydrogel)\",\"55 %\",\"8,6 mm\",\"14,2 mm\",\"134 ved −3,00 D\"],\"biotrue-oneday\":[\"Nesofilcon A (hydrogel)\",\"78 %\",\"8,6 mm\",\"14,2 mm\",\"42 ved −3,00 D\"],\"biotrue-oneday-astigmatism\":[\"Nesofilcon A (hydrogel)\",\"78 %\",\"8,4 mm\",\"14,5 mm\",\"42 ved −3,00 D\"],\"biotrue-oneday-presbyopia\":[\"Nesofilcon A (hydrogel)\",\"78 %\",\"8,6 mm\",\"14,2 mm\",\"42 ved −3,00 D\"],\"purevision2\":[\"Balafilcon A (silikonhydrogel)\",\"36 %\",\"8,6 mm\",\"14,0 mm\",\"130 ved −3,00 D\"],\"purevision2-astigmatism\":[\"Balafilcon A (silikonhydrogel)\",\"36 %\",\"8,9 mm\",\"14,5 mm\",\"91 ved −3,00 D\"],\"purevision2-presbyopia\":[\"Balafilcon A (silikonhydrogel)\",\"36 %\",\"8,6 mm\",\"14,0 mm\",\"130 ved −3,00 D\"],\"purevision\":[\"Balafilcon A (silikonhydrogel)\",\"36 %\",\"8,3 / 8,6 mm (USA)\",\"14,0 mm\",\"\"],\"purevision-multifocal\":[\"Balafilcon A (silikonhydrogel)\",\"36 %\",\"8,6 mm\",\"14,0 mm\",\"112 ved −3,00 D\"],\"soflens-59\":[\"Hilafilcon B (hydrogel)\",\"59 %\",\"8,6 mm\",\"14,2 mm\",\"22 ved −3,00 D\"],\"soflens-daily-disposable\":[\"Hilafilcon B (hydrogel)\",\"59 %\",\"8,6 mm\",\"14,2 mm\",\"24 ved −3,00 D\"],\"soflens-daily-disposable-astigmatism\":[\"Hilafilcon B (hydrogel)\",\"59 %\",\"8,6 mm\",\"14,2 mm\",\"18 ved −3,00 D\"],\"soflens-toric\":[\"Alphafilcon A (hydrogel)\",\"66 %\",\"8,5 mm\",\"14,5 mm\",\"16 ved −3,00 D\"],\"soflens-multifocal\":[\"Polymacon (hydrogel)\",\"38,6 %\",\"8,5 / 8,8 mm (UK)\",\"14,5 mm\",\"8,4 ved −3,00 D\"],\"soflens-38\":[\"Polymacon (hydrogel)\",\"38,6 %\",\"8,4 / 8,7 / 9,0 mm (UK)\",\"14,0 mm\",\"24,3 ved −3,00 D\"]}")
        seen = []
        for pid, product in P.items():
            model = re.sub(r'-\d+pk$', '', pid)
            if model not in expected:
                continue
            seen.append(pid)
            with self.subTest(pid=pid):
                spec = dict(product['specs'])
                self.assertEqual([spec.get(k, '') for k in ('Materiale', 'Vanninnhold', 'Basiskurve', 'Diameter', 'Dk/t')], expected[model])
                self.assertEqual(product['specs'], meta[pid]['specs'])
                self.assertEqual(product['spec_sources'], meta[pid]['spec_sources'])
                html = rt.render_product_page(product, C['categories'], P, [], NOW)
                for source in product['spec_sources']:
                    self.assertIn(source['url'], html)
                if model.startswith('ultra-oneday'):
                    self.assertIn('Kalifilcon A', html)
        self.assertEqual(len(seen), 23)

    def test_alcon_aquacomfort_and_total30_model_specs(self):
        import re
        meta = {p['id']: p for p in json.loads(Path('products_meta.json').read_text())['products']}
        expected = {
            'dailies-aquacomfort-plus': ('8,7 mm', '14,0 mm', '26', 'Sfærisk'),
            'dailies-aquacomfort-plus-toric': ('8,8 mm', '14,4 mm', '26', 'Torisk'),
            'dailies-aquacomfort-plus-multifocal': ('8,7 mm', '14,0 mm', '26', 'Multifokal'),
            'total30': ('8,4 mm', '14,2 mm', '154', 'Sfærisk'),
            'total30-astigmatism': ('8,6 mm', '14,5 mm', '123', 'Torisk'),
            'total30-multifocal': ('8,4 mm', '14,2 mm', '154', 'Multifokal'),
        }
        seen = []
        for pid, product in P.items():
            model = re.sub(r'-\d+pk$', '', pid)
            if model not in expected:
                continue
            seen.append(pid)
            with self.subTest(pid=pid):
                spec = dict(product['specs'])
                bc, dia, dk, design = expected[model]
                self.assertEqual((spec['Basiskurve'], spec['Diameter'], spec['Dk/t'].split()[0], spec['Linsetype']), (bc, dia, dk, design))
                self.assertEqual(product['specs'], meta[pid]['specs'])
                self.assertEqual(product['spec_sources'], meta[pid]['spec_sources'])
                html = rt.render_product_page(product, C['categories'], P, [], NOW)
                for source in product['spec_sources']:
                    self.assertIn(source['url'], html)
                self.assertIn(bc, html)
                self.assertIn(dia, html)
        self.assertEqual(len(seen), 10)

    def test_three_sizes_and_no_toric(self):
        h=render(P['dailies-aquacomfort-plus-90pk'],P)
        for n in (30,90,180):self.assertIn(f'>{n} linser',h)
        self.assertNotIn('toric',h)
        self.assertIn('uten frakt',h)
        self.assertEqual(h.count('aria-current="page"'),1)

    def test_shipping_cannot_change_unit_price(self):
        p=copy.deepcopy(P['dailies-total1-180pk']);q=copy.deepcopy(P['dailies-total1-90pk'])
        p['offers']=[{**p['offers'][0],'price_nok':1800,'shipping_nok':0,'retailer':'Test A','checked_at':NOW.isoformat(),'in_stock':True}]
        q['offers']=[{**q['offers'][0],'price_nok':720,'shipping_nok':900,'retailer':'Test B','checked_at':NOW.isoformat(),'in_stock':True}]
        h=render(p,{p['id']:p,q['id']:q})
        self.assertIn('8,00 kr/linse',h);self.assertIn('20 % lavere enhetspris',h)
        q['offers'][0]['shipping_nok']=0
        self.assertEqual(h,render(p,{p['id']:p,q['id']:q}))

    def test_stale_and_out_of_stock_cannot_generate_savings(self):
        p=copy.deepcopy(P['dailies-total1-180pk']);q=copy.deepcopy(P['dailies-total1-90pk'])
        q['offers']=[{**q['offers'][0],'price_nok':1,'shipping_nok':0,'checked_at':(NOW-timedelta(days=10)).isoformat(),'in_stock':True}]
        self.assertIn('Ingen fersk pris tilgjengelig',render(p,{p['id']:p,q['id']:q}))
        q['offers'][0].update(checked_at=NOW.isoformat(),in_stock=False)
        self.assertIn('Ingen fersk pris tilgjengelig',render(p,{p['id']:p,q['id']:q}))

    def test_alias_is_not_another_product_page(self):
        for old,target in ALIAS_PATHS.items():
            h=alias_page(target)
            self.assertIn('rel="canonical"',h);self.assertIn('content="0;url='+target,h)
            self.assertNotIn('application/ld+json',h);self.assertNotIn('noindex',h)

    def test_sources_and_pack_module_above_history(self):
        p=P['everclear-ultimate1-30pk'];h=rt.render_product_page(p,C['categories'],P,[],NOW)
        self.assertIn('Midafilcon A',h);self.assertIn('8,4 mm',h);self.assertIn('14,2 mm',h)
        self.assertIn('https://www.visiondirect.ie/everclear-ultimate-1',h)
        self.assertLess(h.index('<section class="pack-comparison"'),h.index('<section class="annual-cost'))


    def test_offer_shipping_unknown_free_paid_and_threshold(self):
        def member(price, policy, fee):
            row = dict(price_nok=price, shipping_policy=policy, shipping_nok=fee)
            return json.loads('{"price": 1' + rt._schema_shipping(row) + '}')

        for policy in (None, {}, {'free_over': 400}, {'fee_nok': None}):
            self.assertNotIn('shippingDetails', member(100, policy, 0))
        policy = {'free_over': 400, 'fee_nok': 49}
        for price, fee in [(399, 49), (400, 0), (401, 0)]:
            self.assertEqual(member(price, policy, fee)['shippingDetails']['shippingRate']['value'], fee)
        self.assertNotIn('shippingDetails', member(399, policy, 0))
        self.assertEqual(member(100, {'fee_nok': 0}, 0)['shippingDetails']['shippingRate']['value'], 0)
        unknown = dict(price_nok=10, shipping_policy=None, in_stock=True)
        known = dict(price_nok=20, shipping_policy=policy, in_stock=True)
        self.assertEqual(rt._savings_eligible_offers([unknown, known], True), [known])

    def test_unknown_shipping_is_omitted_from_rendered_offers(self):
        from bs4 import BeautifulSoup
        for pid in ['clearlii-daily-30pk', 'renu-multipurpose-360ml']:
            product = copy.deepcopy(P[pid])
            product['offers'] = [dict(next(o for q in P.values() for o in q['offers']),
                retailer='Testbutikk', shipping_policy=None, shipping_nok=0,
                in_stock=True, is_stale=False, checked_at=NOW.isoformat(),
                product_id=pid, price_nok=115)]
            if 'solution_category' in product:
                html = rt.render_solution_product_page(product, NOW)
            else:
                html = rt.render_product_page(product,C['categories'],P,[],NOW)
            self.assertIn('Frakt beregnes i kassen', html)
            nodes = BeautifulSoup(html, 'html.parser').select('script[type="application/ld+json"]')
            offers = [o for node in nodes for obj in json.loads(node.string).get('@graph', [])
                      if obj.get('@type') == 'Product' for o in obj['offers']['offers']]
            self.assertEqual([o['price'] for o in offers], [115])
            self.assertNotIn('shippingDetails', offers[0])

    def test_article_date_is_per_path_and_required(self):
        from datetime import date
        from unittest.mock import patch
        import lens_news
        paths = set(lens_news.PAGES) - {'/nyheter/'}
        self.assertEqual(paths, set(lens_news.PUBLICATION_DATES))
        for path in paths:
            stamp = lens_news.PUBLICATION_DATES[path].isoformat()
            html = lens_news.render(path)
            self.assertIn(f'<time datetime="{stamp}">', html)
            self.assertIn(f'"datePublished": "{stamp}"', html)
        path = '/nyheter/myday-toric-multifocal/'
        with patch.dict(lens_news.PUBLICATION_DATES, {path: date(2027, 1, 5)}):
            html = lens_news.render(path)
            self.assertIn('5. januar 2027', html)
            self.assertIn('"datePublished": "2027-01-05"', html)
            self.assertNotIn('datePublished', lens_news.render('/nyheter/'))

    def test_dailies_total1_model_specific_facts(self):
        meta = {p['id']: p for p in json.loads(Path('products_meta.json').read_text())['products']}
        cases = [
            ('', (30, 90, 180), '8,5', '14,1', '156', 'Sfærisk', 'dailies-total1/'),
            ('astigmatism-', (30, 90), '8,6', '14,5', '127', 'Torisk', 'dailies-total1-astigmatism/'),
            ('multifocal-', (30, 90), '8,5', '14,1', '156', 'Multifokal', 'dailies-total1-multifocal/'),
        ]
        for design, sizes, bc, dia, oxygen, lens_type, source_suffix in cases:
            for size in sizes:
                pid = f'dailies-total1-{design}{size}pk'
                with self.subTest(product=pid):
                    product = P[pid]
                    specs = dict(product['specs'])
                    self.assertEqual(product['specs'], meta[pid]['specs'])
                    self.assertEqual(product['spec_sources'], meta[pid]['spec_sources'])
                    self.assertEqual(specs['Basiskurve'], bc + ' mm')
                    self.assertEqual(specs['Diameter'], dia + ' mm')
                    self.assertEqual(specs['Dk/t'], oxygen + ' ved −3,00 D')
                    self.assertEqual(specs['Linsetype'], lens_type)
                    self.assertEqual('Addisjon' in specs, design == 'multifocal-')
                    self.assertTrue(product['spec_sources'][1]['url'].endswith(source_suffix))
                    html = rt.render_product_page(product, C['categories'], P, [], NOW)
                    self.assertIn(specs['Dk/t'], html)
                    for source in product['spec_sources']:
                        self.assertIn(source['url'], html)

    def test_acuvue_biofinity_model_specific_facts(self):
        from bs4 import BeautifulSoup
        meta = {p['id']: p for p in json.loads(Path('products_meta.json').read_text())['products']}
        expected = {'acuvue-moist-30pk': ('8,5 / 9,0 mm',
                               '14,2 mm',
                               '25,5 ved −3,00 D',
                               'https://www.jnjvisionpro.com/en-no/products/1-day-acuvue-moist/'),
         'acuvue-moist-90pk': ('8,5 / 9,0 mm',
                               '14,2 mm',
                               '25,5 ved −3,00 D',
                               'https://www.jnjvisionpro.com/en-no/products/1-day-acuvue-moist/'),
         'acuvue-moist-astigmatism-30pk': ('8,5 mm',
                                           '14,5 mm',
                                           '23,8 ved −3,00 D',
                                           'https://www.jnjvisionpro.com/en-no/products/1-day-acuvue-moist-astigmatism/'),
         'acuvue-moist-astigmatism-90pk': ('8,5 mm',
                                           '14,5 mm',
                                           '23,8 ved −3,00 D',
                                           'https://www.jnjvisionpro.com/en-no/products/1-day-acuvue-moist-astigmatism/'),
         'acuvue-moist-multifocal-30pk': ('8,4 mm',
                                          '14,3 mm',
                                          '25,5 (produsentens referanseverdi)',
                                          'https://www.jnjvisionpro.com/en-no/products/1-day-acuvue-moist-multifocal/'),
         'acuvue-moist-multifocal-90pk': ('8,4 mm',
                                          '14,3 mm',
                                          '25,5 (produsentens referanseverdi)',
                                          'https://www.jnjvisionpro.com/en-no/products/1-day-acuvue-moist-multifocal/'),
         'acuvue-oasys-1day-astigmatism-30pk': ('8,5 mm',
                                                '14,3 mm',
                                                '129 ved −3,00 D',
                                                'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-1-day-astigmatism/'),
         'acuvue-oasys-1day-astigmatism-90pk': ('8,5 mm',
                                                '14,3 mm',
                                                '129 ved −3,00 D',
                                                'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-1-day-astigmatism/'),
         'acuvue-oasys-1day-hydraluxe-180pk': ('8,5 / 9,0 mm',
                                               '14,3 mm',
                                               '121 ved −3,00 D',
                                               'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-1-day-hydraluxe/'),
         'acuvue-oasys-1day-hydraluxe-30pk': ('8,5 / 9,0 mm',
                                              '14,3 mm',
                                              '121 ved −3,00 D',
                                              'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-1-day-hydraluxe/'),
         'acuvue-oasys-1day-hydraluxe-90pk': ('8,5 / 9,0 mm',
                                              '14,3 mm',
                                              '121 ved −3,00 D',
                                              'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-1-day-hydraluxe/'),
         'acuvue-oasys-6pk': ('8,4 / 8,8 mm',
                              '14,0 mm',
                              '147 ved −3,00 D',
                              'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-2-week/'),
         'acuvue-oasys-astigmatism-6pk': ('8,6 mm',
                                          '14,5 mm',
                                          '129 (produsentens referanseverdi)',
                                          'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-2-week-astigmatism/'),
         'acuvue-oasys-max-1day-30pk': ('8,5 / 9,0 mm',
                                        '14,3 mm',
                                        '121 ved −3,00 D',
                                        'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-max-1-day/'),
         'acuvue-oasys-max-1day-90pk': ('8,5 / 9,0 mm',
                                        '14,3 mm',
                                        '121 ved −3,00 D',
                                        'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-max-1-day/'),
         'acuvue-oasys-max-1day-astigmatism-30pk': ('8,5 mm',
                                                    '14,3 mm',
                                                    '129 ved −3,00 D',
                                                    'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-max-1-day-for-astigmatism/'),
         'acuvue-oasys-max-1day-multifocal-30pk': ('8,4 mm',
                                                   '14,3 mm',
                                                   '147 (produsentens referanseverdi)',
                                                   'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-max-1-day-multifocal/'),
         'acuvue-oasys-max-1day-multifocal-90pk': ('8,4 mm',
                                                   '14,3 mm',
                                                   '147 (produsentens referanseverdi)',
                                                   'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-max-1-day-multifocal/'),
         'acuvue-oasys-max-1day-multifocal-astigmatism-30pk': ('8,5 mm',
                                                               '14,3 mm',
                                                               '129 ved −3,00 D',
                                                               'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-max-1-day-multifocal-for-astigmatism/'),
         'acuvue-oasys-multifocal-6pk': ('8,4 mm',
                                         '14,3 mm',
                                         '147 (produsentens referanseverdi)',
                                         'https://www.jnjvisionpro.com/en-no/products/acuvue-oasys-multifocal/'),
         'acuvue-vita-6pk': ('8,4 / 8,8 mm',
                             '14,0 mm',
                             '147 ved −3,00 D',
                             'https://www.jnjvisionpro.com/en-gb/products/acuvue-vita/'),
         'biofinity-6pk': ('8,6 mm',
                           '14,0 mm',
                           '171 ved −3,00 D',
                           'https://coopervision.no/practitioner/kontaktlinser/biofinity-kontaktlinser'),
         'biofinity-energys-6pk': ('8,6 mm',
                                   '14,0 mm',
                                   '171 ved −3,00 D',
                                   'https://coopervision.no/practitioner/kontaktlinser/biofinity-energys'),
         'biofinity-multifocal-3pk': ('8,6 mm',
                                      '14,0 mm',
                                      '142 ved −3,00 D (N-linse, ADD +1,00 D)',
                                      'https://coopervision.no/practitioner/kontaktlinser/biofinity-multifocal'),
         'biofinity-multifocal-6pk': ('8,6 mm',
                                      '14,0 mm',
                                      '142 ved −3,00 D (N-linse, ADD +1,00 D)',
                                      'https://coopervision.no/practitioner/kontaktlinser/biofinity-multifocal'),
         'biofinity-multifocal-toric-3pk': ('8,7 mm',
                                            '14,5 mm',
                                            '116 ved −3,00 D',
                                            'https://coopervision.no/practitioner/our-products/biofinity-familien/biofinity-toric-multifocal'),
         'biofinity-toric-3pk': ('8,7 mm',
                                 '14,5 mm',
                                 '116 ved −3,00 D',
                                 'https://coopervision.no/practitioner/kontaktlinser/biofinity-toric'),
         'biofinity-toric-6pk': ('8,7 mm',
                                 '14,5 mm',
                                 '116 ved −3,00 D',
                                 'https://coopervision.no/practitioner/kontaktlinser/biofinity-toric'),
         'biofinity-xr-3pk': ('8,6 mm',
                              '14,0 mm',
                              '171 (referanseverdi; varierer med styrke)',
                              'https://coopervision.no/practitioner/kontaktlinser/biofinity-kontaktlinser'),
         'biofinity-xr-6pk': ('8,6 mm',
                              '14,0 mm',
                              '171 (referanseverdi; varierer med styrke)',
                              'https://coopervision.no/practitioner/kontaktlinser/biofinity-kontaktlinser'),
         'biofinity-xr-toric-3pk': ('8,7 mm',
                                    '14,5 mm',
                                    '116 (referanseverdi; varierer med styrke)',
                                    'https://coopervision.no/practitioner/kontaktlinser/biofinity-toric'),
         'biofinity-xr-toric-6pk': ('8,7 mm',
                                    '14,5 mm',
                                    '116 (referanseverdi; varierer med styrke)',
                                    'https://coopervision.no/practitioner/kontaktlinser/biofinity-toric')}
        for pid, (bc, dia, oxygen, url) in expected.items():
            with self.subTest(product=pid):
                product = P[pid]
                specs = dict(product['specs'])
                self.assertEqual(product['specs'], meta[pid]['specs'])
                self.assertEqual(product['spec_sources'], meta[pid]['spec_sources'])
                self.assertEqual((specs['Basiskurve'], specs['Diameter'], specs['Dk/t']), (bc, dia, oxygen))
                self.assertEqual(product['spec_sources'][0]['url'], url)
                page = BeautifulSoup(rt.render_product_page(product, C['categories'], P, [], NOW), 'html.parser')
                self.assertIn(oxygen, page.get_text())
                for source in product['spec_sources']:
                    self.assertTrue(page.find('a', href=source['url']))
                graph = [node for tag in page.select('script[type="application/ld+json"]')
                         for node in json.loads(tag.string).get('@graph', [])]
                schema_product = next((node for node in graph if node.get('@type') == 'Product'), None)
                if schema_product is None:
                    self.assertFalse(any(o.get('in_stock') and not o.get('is_stale') for o in product['offers']))
                    continue  # No offer: existing template intentionally omits Product schema.
                schema_specs = {prop['name']: prop['value'] for prop in schema_product['additionalProperty']}
                self.assertEqual(schema_specs['Dk/t'], oxygen)
                self.assertEqual(schema_specs['Basiskurve'], bc)

    def test_myday_clariti_air_optix_model_specific_facts(self):
        import re
        from bs4 import BeautifulSoup
        meta = {p['id']: p for p in json.loads(Path('products_meta.json').read_text())['products']}
        expected = {
            'myday': ('8,4', '14,2', '100', '54'),
            'myday-toric': ('8,6', '14,5', '80', '54'),
            'myday-multifocal': ('8,4', '14,2', '100', '54'),
            'myday-misight-1day': ('8,4', '14,2', '100', '54'),
            'misight-1day': ('8,7', '14,2', '28', '60'),
            'clariti-1day': ('8,6', '14,1', '86', '56'),
            'clariti-1day-toric': ('8,6', '14,3', '57', '56'),
            'clariti-1day-multifocal': ('8,6', '14,1', '86', '56'),
            'clariti-1day-multifocal-3add': ('8,6', '14,1', '86', '56'),
            'air-optix-colors': ('8,6', '14,2', '138', '33'),
            'air-optix-hydraglyde': ('8,6', '14,2', '138', '33'),
            'air-optix-hydraglyde-multifocal': ('8,6', '14,2', '138', '33'),
            'air-optix-hydraglyde-astigmatism': ('8,7', '14,5', '108', '33'),
            'air-optix-night-day-aqua': ('8,4 / 8,6', '13,8', '175', '24'),
            'air-optix-aqua': ('8,6', '14,2', '138', '33'),
        }
        count = 0
        for pid, product in P.items():
            model = re.sub(r'-[0-9]+pk$', '', pid)
            if model not in expected:
                continue
            count += 1
            with self.subTest(product=pid):
                bc, dia, dk, water = expected[model]
                specs = dict(product['specs'])
                self.assertEqual(product['specs'], meta[pid]['specs'])
                self.assertEqual(product['spec_sources'], meta[pid]['spec_sources'])
                self.assertEqual(specs['Basiskurve'], bc + ' mm')
                self.assertEqual(specs['Diameter'], dia + ' mm')
                self.assertEqual(specs['Dk/t'], dk + ' ved −3,00 D')
                self.assertEqual(specs['Vanninnhold'], water + ' %')
                self.assertTrue(product['spec_sources'])
                page = BeautifulSoup(rt.render_product_page(product, C['categories'], P, [], NOW), 'html.parser')
                self.assertIn(specs['Dk/t'], page.get_text())
                for source in product['spec_sources']:
                    self.assertTrue(page.find('a', href=source['url']))
                graph = [node for tag in page.select('script[type="application/ld+json"]')
                         for node in json.loads(tag.string).get('@graph', [])]
                schema = next((node for node in graph if node.get('@type') == 'Product'), None)
                if schema is None:
                    self.assertFalse(any(o.get('in_stock') and not o.get('is_stale') for o in product['offers']))
                    continue
                props = {prop['name']: prop['value'] for prop in schema['additionalProperty']}
                for name in ('Dk/t', 'Basiskurve', 'Diameter', 'Vanninnhold'):
                    self.assertEqual(props[name], specs[name])
        self.assertEqual(count, 19)
        self.assertEqual(dict(P['clariti-1day-multifocal-30pk']['specs'])['Addisjon'], 'Lav / høy')
        self.assertEqual(dict(P['clariti-1day-multifocal-3add-30pk']['specs'])['Addisjon'], 'Lav / middels / høy')

    def test_proclear_avaira_live_model_specific_facts(self):
        import re
        from bs4 import BeautifulSoup
        meta = {p['id']: p for p in json.loads(Path('products_meta.json').read_text())['products']}
        expected = {
            'avaira-vitality': ('Fanfilcon A', '55', '8,4', '14,2', '112'),
            'avaira-vitality-toric': ('Fanfilcon A', '55', '8,5', '14,5', '90'),
            'live': ('Somofilcon A', '56', '8,6', '14,0', '86'),
            'proclear-1day': ('Omafilcon A', '60', '8,7', '14,2', '28'),
            'proclear-1day-multifocal': ('Omafilcon A', '60', '8,7', '14,2', '28'),
            'proclear-sphere': ('Omafilcon B', '62', '8,2 / 8,6', '14,2', '36'),
            'proclear-toric': ('Omafilcon B', '62', '8,4 / 8,8', '14,4', '16 / 19,4 / 23,7'),
            'proclear-toric-xr': ('Omafilcon B', '62', '8,4 / 8,8', '14,4', '10,4 / 13,9'),
            'proclear-multifocal': ('Omafilcon B', '62', '8,7', '14,4', '14'),
            'proclear-multifocal-xr': ('Omafilcon B', '62', '8,7', '14,4', '14,0–16,7'),
            'proclear-multifocal-toric': ('Omafilcon B', '62', '8,4 / 8,8', '14,4', '14,5–17,7'),
        }
        count = 0
        for pid, product in P.items():
            model = re.sub(r'-[0-9]+pk$', '', pid)
            if model not in expected:
                continue
            count += 1
            with self.subTest(product=pid):
                material, water, bc, dia, dk = expected[model]
                specs = dict(product['specs'])
                self.assertEqual(product['specs'], meta[pid]['specs'])
                self.assertEqual(product['spec_sources'], meta[pid]['spec_sources'])
                self.assertTrue(specs['Materiale'].startswith(material + ' ('))
                self.assertEqual(specs['Vanninnhold'], water + ' %')
                self.assertEqual(specs['Basiskurve'], bc + ' mm')
                self.assertEqual(specs['Diameter'], dia + ' mm')
                self.assertTrue(specs['Dk/t'].startswith(dk + ' ved −3,00 D'))
                self.assertTrue(product['spec_sources'])
                page = BeautifulSoup(rt.render_product_page(product, C['categories'], P, [], NOW), 'html.parser')
                self.assertIn(specs['Dk/t'], page.get_text())
                for source in product['spec_sources']:
                    self.assertTrue(page.find('a', href=source['url']))
                graph = [node for tag in page.select('script[type="application/ld+json"]')
                         for node in json.loads(tag.string).get('@graph', [])]
                schema = next((node for node in graph if node.get('@type') == 'Product'), None)
                if schema is None:
                    self.assertFalse(any(o.get('in_stock') and not o.get('is_stale') for o in product['offers']))
                    continue
                props = {prop['name']: prop['value'] for prop in schema['additionalProperty']}
                for name in ('Materiale', 'Dk/t', 'Basiskurve', 'Diameter', 'Vanninnhold'):
                    self.assertEqual(props[name], specs[name])
        self.assertEqual(count, 15)
        self.assertNotIn('Sylinder', dict(P['proclear-multifocal-xr-3pk']['specs']))
        self.assertIn('Sylinder', dict(P['proclear-multifocal-toric-3pk']['specs']))

    def test_precision1_model_specific_facts(self):
        for size in (30, 90):
            for design, bc, dia, oxygen in [('', '8,3', '14,2', '100'), ('astigmatism-', '8,5', '14,5', '90')]:
                product = P[f'precision1-{design}{size}pk']
                specs = dict(product['specs'])
                self.assertEqual(specs['Basiskurve'], bc + ' mm')
                self.assertEqual(specs['Diameter'], dia + ' mm')
                self.assertEqual(specs['Dk/t'], oxygen + ' ved −3,00 D')
                html = rt.render_product_page(product,C['categories'],P,[],NOW)
                self.assertIn(specs['Dk/t'], html)
                for source in product['spec_sources']:
                    self.assertIn(source['url'], html)

if __name__=='__main__':unittest.main()
