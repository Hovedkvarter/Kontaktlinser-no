import sys
import unittest
from datetime import date, timedelta
from bs4 import BeautifulSoup
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / 'site_generator'))
from render_templates import (
    _history_period_start,
    _price_intelligence_merchant_winners,
    _price_intelligence_status,
    _price_intelligence_windows,
    _render_price_intelligence_chart,
    render_price_intelligence,
    render_price_list,
)


class PriceStatusTest(unittest.TestCase):
    def test_price_intelligence_uses_offer_check_instead_of_history_date(self):
        history = [dict(date=f'2026-12-{d:02d}', price=150, store='A') for d in range(21, 29)]
        offers = [
            dict(retailer='A', in_stock=True, checked_at='2026-12-26T23:30:00+00:00'),
            dict(retailer='B', in_stock=False, checked_at='2026-12-28T00:10:00+00:00'),
            dict(retailer='C', in_stock=True, is_stale=True, checked_at='2026-12-26T05:00:00+00:00'),
        ]
        doc = BeautifulSoup(render_price_intelligence(history, 'Linse', offers=offers), 'html.parser')
        footer = doc.select_one('.price-intel-footer')
        self.assertIn('Siste tilbudskontroll: 27.12.2026', footer.get_text())
        self.assertEqual(footer.time['datetime'], '2026-12-27')
        self.assertIn('28. desember 2026', doc.select_one('.price-intel-current-dot').get_text())

        for fallback in (None, [dict(retailer='A', in_stock=True)], [offers[-1]]):
            doc = BeautifulSoup(render_price_intelligence(history, 'Linse', offers=fallback), 'html.parser')
            footer = doc.select_one('.price-intel-footer')
            self.assertIn('Siste dato i prishistorikken: 28. desember 2026', footer.get_text())
            self.assertIsNone(footer.time)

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


class PriceHistoryCalendarTest(unittest.TestCase):
    def test_complete_windows_include_only_observations_within_dates(self):
        start = date(2026, 9, 1)
        history = [dict(date=(start + timedelta(days=i)).isoformat(), price=150, store='A') for i in range(100)]
        all_windows = _price_intelligence_windows(history)
        self.assertEqual(all_windows['30d'], history[-30:])
        self.assertEqual(all_windows['90d'], history[-90:])
        self.assertEqual(set(all_windows), {'30d', '90d', 'all'})

        sparse = history[:80] + history[81:]
        sparse_windows = _price_intelligence_windows(sparse)
        self.assertEqual(sparse_windows, {'all': sparse})
        # Fixing the inner window can never fill a gap between days 31 and 90.
        missing_before_month = history[:60] + history[61:]
        self.assertEqual(set(_price_intelligence_windows(missing_before_month)), {'30d', 'all'})

    def test_month_and_year_windows_follow_calendar(self):
        self.assertEqual(_history_period_start(date(2026, 8, 31), '6m'), date(2026, 3, 1))
        self.assertEqual(_history_period_start(date(2024, 2, 29), '1y'), date(2023, 3, 1))
        self.assertEqual(_history_period_start(date(2026, 12, 24), '6m'), date(2026, 6, 25))

    def test_gap_breaks_flat_streak_and_changes_between_days(self):
        history = [dict(date=f'2026-12-{d:02d}', price=150, store='A') for d in (1, 2, 3, 4, 5, 7, 8, 9)]
        self.assertEqual(_price_intelligence_status(history)['flat_days'], 3)
        for row in history[-3:]:
            row.update(price=160, store='B')
        history[-1].update(price=170, store='C')
        self.assertEqual(_price_intelligence_merchant_winners(history)['changes'], 1)

        doc = BeautifulSoup(render_price_intelligence(history, 'Linse'), 'html.parser')
        self.assertIsNotNone(doc.select_one('button[disabled]'))
        self.assertIn('8 av 9 dager', doc.select_one('.price-intel-chart-panel .store-chart-caption').get_text())
        self.assertEqual([cell.get_text() for cell in doc.select('.price-intel-history-table tbody td')][-3:], ['1', '1', '3'])

    def test_sparse_svg_uses_calendar_positions_and_does_not_bridge_gaps(self):
        history = [dict(date=f'2026-12-{d:02d}', price=150, store='A') for d in (1, 2, 5, 6)]
        doc = BeautifulSoup(_render_price_intelligence_chart(history, 'test'), 'html.parser')
        self.assertEqual(len(doc.select('polyline')), 2)
        points = [float(circle['cx']) for circle in doc.select('.price-intel-hit')]
        self.assertAlmostEqual(points[2] - points[1], 3 * (points[1] - points[0]), delta=0.3)

    def test_endpoint_change_uses_dates_instead_of_observation_count(self):
        history = [dict(date=f'2026-12-{d:02d}', price=price, store='A') for d, price in
                   zip((1, 2, 3, 5, 6, 7, 9), (100, 190, 70, 130, 160, 120, 140))]
        doc = BeautifulSoup(render_price_intelligence(history, 'Linse'), 'html.parser')
        message = doc.select_one('.price-intel-status-pill').get_text(' ', strip=True)
        self.assertIn('steg 40 % fra 1. desember 2026 til 9. desember 2026', message)
        self.assertNotIn('dager siden', message)
