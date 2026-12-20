import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / 'site_generator'))
from render_templates import render_price_intelligence, render_price_list


class PriceStatusTest(unittest.TestCase):
    def test_archived_prices_are_not_current_offers(self):
        history = [dict(date=f'2026-11-{d:02d}', price=150, store='A') for d in range(1, 10)]
        for offers in ([], [dict(in_stock=False)]):
            html = render_price_intelligence(history, 'Linse', offers=offers)
            self.assertIn('Sist registrert 09.11.2026', html)
            self.assertIn('<svg', html)
            self.assertNotIn('Pris nå', html)
            self.assertNotIn('Laveste pris akkurat nå', html)
        self.assertEqual(render_price_intelligence([], 'Linse', offers=[]), '')
        block, best = render_price_list([], 'Linse', 'lens', None)
        self.assertIn('Ingen aktive tilbud', block)
        self.assertIsNone(best)
