"""Regression tests for the portable commercial metadata candidate."""
from html import escape
import json
from decimal import Decimal
import unittest
from product_seo_contract import ProductMetadataCopy, assert_candidate, candidate_metadata, eligible_pack_price


class ProductSeoContractTests(unittest.TestCase):
    def page(self, title, description, *, currency, locale, canonical, priced, link="https://example.test/shop"):
        schema = {"@type": "Product", "name": "Lens 30-pack"}
        if priced:
            schema["offers"] = {"@type": "AggregateOffer", "lowPrice": "12.34",
                                "priceCurrency": currency, "offerCount": 1}
        return (
            f'<html lang="{locale}"><head><title>{escape(title)}</title>'
            f'<meta name="description" content="{escape(description)}">'
            f'<meta property="og:title" content="{escape(title)}">'
            f'<meta property="og:description" content="{escape(description)}">'
            f'<link rel="canonical" href="{canonical}">'
            '<link rel="alternate" hreflang="en" href="https://other.test/lens/">'
            f'<script type="application/ld+json">{json.dumps(schema)}</script></head>'
            f'<body><h1>Lens 30-pack</h1><a rel="sponsored" href="{link}">Shop</a>'
            '<script src="/static/consent.js"></script></body></html>'
        )

    def test_three_locales_and_price_basis(self):
        cases = (
            ("nb-NO", "NOK", "12,34 kr", "{pack} – Sammenlign priser", "{pack}: {price} uten frakt."),
            ("en-GB", "GBP", "£12.34", "{pack} – Compare UK prices", "{pack} from {price}, excluding delivery."),
            ("en-US", "USD", "$12.34", "{pack} – Compare US prices", "{pack} from {price}, before shipping."),
        )
        for locale, currency, label, title, description in cases:
            copy = ProductMetadataCopy(title, description, "{pack}. No recent prices.")
            metadata = candidate_metadata("Lens 30-pack", copy, eligible_price=label)
            config = dict(locale=locale, currency=currency, canonical=f"https://{locale.lower()}.example.test/lens/")
            before = self.page("Original title", "Original description", **config, priced=True)
            after = self.page(*metadata, **config, priced=True)
            with self.subTest(locale=locale):
                self.assertIn(label, metadata[1])
                assert_candidate(before, after, **config, metadata=metadata, price=Decimal("12.34"), offer_count=1)
                bad = self.page(*metadata, **config, priced=True, link="https://other.test/shop")
                with self.assertRaises(AssertionError):
                    assert_candidate(before, bad, **config, metadata=metadata, price=Decimal("12.34"), offer_count=1)

    def test_rejects_ratings_hreflang_and_tracking_changes(self):
        context = dict(locale="en-GB", currency="GBP", canonical="https://example.test/lens/")
        baseline = self.page("Old", "Old", **context, priced=False)
        title_and_description = ("Lens 30-pack", "Lens 30-pack. Check prices.")
        candidate = self.page(*title_and_description, **context, priced=False)
        for change in (
            candidate.replace('"@type": "Product"', '"@type": "Product", "aggregateRating": {}'),
            candidate.replace('hreflang="en"', 'hreflang="en-US"'),
            candidate.replace('/static/consent.js', '/static/other.js'),
        ):
            with self.subTest(change=change), self.assertRaises(AssertionError):
                assert_candidate(baseline, change, **context, metadata=title_and_description)

    def test_price_requires_explicit_stock_and_market_basis(self):
        verified = dict(currency="GBP", availability="in_stock", price_minor=4200,
                        price_basis="ordinary_one_pack_excluding_delivery")
        excluded = [
            dict(verified, availability="check_at_retailer", price_minor=1900),
            dict(verified, availability="out_of_stock", price_minor=1700),
            dict(verified, currency="USD", price_minor=1000),
            dict(verified, price_basis="subscription", price_minor=1200),
            dict(verified, price_minor=-50),
        ]
        formatter = lambda minor: f"£{Decimal(minor) / 100:.2f}"
        self.assertIsNone(eligible_pack_price(excluded, "GBP", formatter))
        self.assertEqual(eligible_pack_price([verified, *excluded], "GBP", formatter), "£42.00")

    def test_fallback_keeps_pack_without_price_or_offer(self):
        copy = ProductMetadataCopy("{pack} – Compare prices", "{pack} {price}", "{pack}. No recent prices.")
        metadata = candidate_metadata("Lens 30-pack", copy, title_target=14)
        self.assertEqual(metadata, ("Lens 30-pack", "Lens 30-pack. No recent prices."))
        config = dict(locale="en-US", currency="USD", canonical="https://example.test/lens/")
        baseline = self.page("Old", "Old", **config, priced=False)
        assert_candidate(baseline, self.page(*metadata, **config, priced=False), **config, metadata=metadata)
        with self.assertRaises(AssertionError):
            assert_candidate(baseline, self.page(*metadata, **config, priced=True), **config, metadata=metadata)


if __name__ == "__main__":
    unittest.main()
