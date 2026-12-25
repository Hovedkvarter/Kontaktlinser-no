"""Opt-in SEO metadata candidate and offline acceptance checks.

A market adapter owns pack identity, the offer clock, price qualification, locale
copy and currency formatting. This module never queries a feed or alters body
content. The adapter supplies a formatted price only for the winning eligible offer.
"""

from dataclasses import dataclass
from decimal import Decimal
import json

from bs4 import BeautifulSoup


@dataclass(frozen=True)
class ProductMetadataCopy:
    title: str
    priced_description: str
    unpriced_description: str


def eligible_pack_price(fresh_offers, currency, format_money):
    """Format the lowest ordinary one-pack price with explicit stock evidence."""
    amounts = [
        offer["price_minor"]
        for offer in fresh_offers
        if offer.get("currency") == currency
        and offer.get("availability") == "in_stock"
        and offer.get("price_basis") == "ordinary_one_pack_excluding_delivery"
        and type(offer.get("price_minor")) is int
        and offer["price_minor"] > 0
    ]
    return format_money(min(amounts)) if amounts else None


def candidate_metadata(pack_name, copy, *, eligible_price=None, title_target=65):
    """Return localized title and description, keeping the exact pack identity."""
    if not pack_name.strip() or eligible_price == "":
        raise ValueError("An exact pack name and a nonempty price are required")
    title = copy.title.format(pack=pack_name)
    if len(title) > title_target:
        title = pack_name
    template = copy.priced_description if eligible_price is not None else copy.unpriced_description
    description = template.format(pack=pack_name, price=eligible_price)
    if pack_name not in title or pack_name not in description:
        raise ValueError("Metadata copy must keep the exact pack identity")
    if eligible_price is not None and eligible_price not in description:
        raise ValueError("Priced description must include the eligible price")
    return title, description


def assert_candidate(before_html, after_html, *, locale, canonical, metadata, price=None,
                     currency=None, offer_count=None):
    """Check one ordinary product page. Price is an exact major-unit Decimal."""
    before = BeautifulSoup(before_html, "html.parser")
    after = BeautifulSoup(after_html, "html.parser")
    title, description = metadata
    for selector, attribute, expected in (
        ("title", None, title),
        ('meta[name="description"]', "content", description),
        ('meta[property="og:title"]', "content", title),
        ('meta[property="og:description"]', "content", description),
        ('link[rel="canonical"]', "href", canonical),
    ):
        nodes = after.head.select(selector)
        assert len(nodes) == 1, selector
        value = nodes[0][attribute] if attribute else nodes[0].get_text()
        assert value == expected, (selector, value, expected)
    assert after.html["lang"] == locale

    products = []
    for node in after.select('script[type="application/ld+json"]'):
        datum = json.loads(node.string)
        products.extend(p for p in datum.get("@graph", [datum]) if p.get("@type") == "Product")
    assert len(products) <= 1
    for product in products:
        assert "aggregateRating" not in product and "review" not in product
    if price is None:
        assert not any("offers" in product for product in products)
    else:
        assert len(products) == 1
        offers = products[0]["offers"]
        assert offers["priceCurrency"] == currency
        assert Decimal(str(offers["lowPrice"])) == price
        assert offers["offerCount"] == offer_count

    selectors = (
        'title, meta[name="description"], meta[property="og:title"], '
        'meta[property="og:description"], meta[name="twitter:title"], '
        'meta[name="twitter:description"]'
    )
    for selector, expected in (('meta[name="twitter:title"]', title),
                               ('meta[name="twitter:description"]', description)):
        social = after.head.select(selector)
        assert not social or (len(social) == 1 and social[0]["content"] == expected)
    # Localized WebPage copy mirrors search metadata. Its identity and all
    # Product, Offer, publisher and other structured fields stay in the diff.
    for document in (before, after):
        page_title = document.title.get_text()
        page_description = document.head.select_one('meta[name="description"]')["content"]
        for script in document.head.select('script[type="application/ld+json"]'):
            datum = json.loads(script.string)
            for page in datum.get("@graph", []):
                if page.get("@type") == "WebPage" and page.get("@id") == canonical + "#webpage":
                    if "name" in page:
                        assert page.pop("name") == page_title
                    if "description" in page:
                        assert page.pop("description") == page_description
                    script.string = json.dumps(datum, sort_keys=True)

    # Exact parsed DOM comparison includes remaining schema, canonicals, hreflang,
    # merchant URLs, affiliate attributes, tracking, price controls and visible body.
    for document in (before, after):
        for node in document.head.select(selectors):
            node.decompose()
    assert before == after, "Candidate altered content outside search and sharing metadata"
