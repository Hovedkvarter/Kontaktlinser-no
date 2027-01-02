"""Render an isolated, opt-in SEO candidate from an authorized Sites checkout.

Run: python tests/check_bestpricelenses_seo.py /path/to/checkout gb
     python tests/check_bestpricelenses_seo.py /path/to/checkout us
This invokes the real product renderer using retained observations. No files
inside the Site checkout are written and no feed, external URL or publish is called.
"""

import argparse
from decimal import Decimal
from html import escape
import json
from pathlib import Path
import re
import sys

from product_seo_contract import (
    ProductMetadataCopy,
    assert_candidate,
    candidate_metadata,
    eligible_pack_price,
)


CANDIDATES = {
    "gb": (
        "acuvue-oasys-1-day-for-astigmatism-30-pack",
        ProductMetadataCopy(
            "{pack} | Compare UK prices",
            "{pack} from {price}, excluding delivery. Compare UK retailers.",
            "{pack}. Compare UK retailers and check the latest price and availability.",
        ),
    ),
    "us": (
        "dailies-total1-90-pack",
        ProductMetadataCopy(
            "{pack} | Compare US prices",
            "{pack} from {price}, before shipping. Compare US retailers.",
            "{pack}. Compare US retailers and check the latest price and availability.",
        ),
    ),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("market", choices=CANDIDATES)
    args = parser.parse_args()
    checkout = args.checkout.resolve()
    root = checkout / "international"
    sys.path.insert(0, str(checkout))
    from international.build_site import selected_site
    from comparison_core.site_runtime import SiteRuntime
    from comparison_core.shell import compact_title

    site = selected_site(f"bestpricelenses-{args.market}", root)
    slug, copy = CANDIDATES[args.market]
    products = json.loads((root / site.resources["catalogue"]).read_text())["products"]
    product, = (p for p in products if p["slug"] == slug)
    runtime = SiteRuntime(site, root, checkout)
    path = site.routes["products"] + slug + "/"
    fresh = runtime.fresh_offers(product)
    formatted = eligible_pack_price(fresh, site.currency, runtime.money)
    title, description = candidate_metadata(runtime.product_name(product), copy, eligible_price=formatted)

    class CandidateRuntime(SiteRuntime):
        def finish(self, html, page_path):
            if page_path == path:
                html, titles = re.subn(r"<title>.*?</title>", lambda _: f"<title>{escape(title)}</title>",
                                      html, count=1, flags=re.S)
                html, descriptions = re.subn(
                    r'<meta name="description" content="[^"]*">',
                    lambda _: f'<meta name="description" content="{escape(description)}">',
                    html, count=1,
                )
                assert titles == descriptions == 1
            return super().finish(html, page_path)

    brands = sorted({p["brand"] for p in products})
    baseline = runtime.product(product, brands, products)
    candidate = CandidateRuntime(site, root, checkout).product(product, brands, products)
    schema_price = (Decimal(fresh[0]["price_minor"]) / runtime.FORMATS.minor_unit_scale) if fresh else None
    assert_candidate(
        baseline, candidate, locale=site.locale, canonical=runtime.ORIGIN + path,
        metadata=(compact_title(title, runtime.PROFILE.brand), description),
        price=schema_price, currency=site.currency, offer_count=len(fresh),
    )
    print(f"{site.locale} {runtime.ORIGIN + path}: {len(fresh)} recent offer(s); "
          f"price metadata {'qualified' if formatted else 'withheld'}; metadata-only check passed.")


if __name__ == "__main__":
    main()
