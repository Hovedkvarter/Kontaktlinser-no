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

if __name__=='__main__':unittest.main()
