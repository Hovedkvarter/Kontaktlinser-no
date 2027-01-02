"""Regresjonstester for Product SEO Growth Round 1 (DN-1, DN-2, DN-3).

Kjores direkte:  python test_product_seo_growth.py
Ingen pytest og ingen nettverk. Rendrer ekte produktsider fra
site_generator/catalog_live.json med en fast klokke (nyeste checked_at), slik at
tilbudene regnes som ferske.

DN-1  Sibling-boksen lister ALLE andre pakningsstorrelser av samme produkt.
DN-2  "Hvor lenge varer"-FAQ folger produktegenskapen Brukstid = Dagslinse, ikke kategori.
DN-3  Alternativ stavemate ("Dailies Total 1") staar kun en gang, kun pa Dailies Total1-sidene.
"""

from __future__ import annotations

import copy
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent
sys.path[:0] = [str(ROOT), str(ROOT / "site_generator")]

import generate_pages as gp  # noqa: E402
import render_templates as rt  # noqa: E402

CATALOG = json.loads((ROOT / "site_generator" / "catalog_live.json").read_text(encoding="utf-8"))
FAMILIES = json.loads((ROOT / "product_families.json").read_text(encoding="utf-8"))["families"]
LENSES = [p for p in CATALOG["products"] if "category_slug" in p]
BY_ID = {p["id"]: p for p in CATALOG["products"]}
LENS_BY_ID = {p["id"]: p for p in LENSES}
NOW = max(datetime.fromisoformat(o["checked_at"]) for p in LENSES for o in p["offers"])

FAMILY_BY_PRODUCT = {}
for _family in FAMILIES:
    for _mid in _family["member_ids"]:
        if _mid in BY_ID:
            FAMILY_BY_PRODUCT[_mid] = gp.family_lookup_entry(_family)

#: Det eksisterende, publiserte svaret (uendret av DN-2).
PUBLISHED_FAQ_90 = (
    "Til ett øye varer pakningen i 90 dager (én linse per dag). Bruker du linser med samme styrke på begge øyne "
    "fra samme pakning, varer den 45 dager. Har du ulik styrke på hvert øye, trenger du vanligvis en egen pakning per øye."
)


def render(product: dict, by_id: dict | None = None, family: dict | None = None) -> str:
    return rt.render_product_page(
        product, CATALOG["categories"], by_id if by_id is not None else LENS_BY_ID, [], NOW, [],
        family if family is not None else FAMILY_BY_PRODUCT.get(product["id"]), None,
    )


def callout_hrefs(html: str) -> list[str]:
    return re.findall(r'<a class="pack-size-callout" href="(/kontaktlinser/[^"]+)"', html)


def faq_questions(html: str) -> list[str]:
    questions: list[str] = []
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.DOTALL):
        data = json.loads(block)
        if isinstance(data, dict) and data.get("@type") == "FAQPage":
            questions += [q["name"] for q in data["mainEntity"]]
    return questions


def faq_answer(html: str, question_start: str) -> str | None:
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.DOTALL):
        data = json.loads(block)
        if isinstance(data, dict) and data.get("@type") == "FAQPage":
            for q in data["mainEntity"]:
                if q["name"].startswith(question_start):
                    return q["acceptedAnswer"]["text"]
    return None


def spec(product: dict, label: str) -> str:
    return next((v for k, v in product.get("specs", []) if k == label), "")


def href(pid: str) -> str:
    p = LENS_BY_ID[pid]
    return f'/kontaktlinser/{p["brand_slug"]}/{p["slug"]}/'


# ----------------------------------------------------------------- DN-1

def test_middle_product_of_a_three_pack_group_shows_both_siblings():
    html = render(LENS_BY_ID["everclear-elite-90pk"])
    assert callout_hrefs(html) == [href("everclear-elite-5pk"), href("everclear-elite-30pk"), href("everclear-elite-180pk")], callout_hrefs(html)
    assert "Finnes også i <strong>30-pakning</strong>" in html and "Finnes også i <strong>180-pakning</strong>" in html


def test_the_30_pack_shows_both_90_and_180():
    html = render(LENS_BY_ID["everclear-elite-30pk"])
    assert callout_hrefs(html) == [href("everclear-elite-5pk"), href("everclear-elite-90pk"), href("everclear-elite-180pk")], callout_hrefs(html)
    html180 = render(LENS_BY_ID["everclear-elite-180pk"])
    assert callout_hrefs(html180) == [href("everclear-elite-5pk"), href("everclear-elite-30pk"), href("everclear-elite-90pk")], callout_hrefs(html180)


def test_two_pack_group_and_single_pack_products_are_unchanged():
    assert callout_hrefs(render(LENS_BY_ID["clearlii-daily-90pk"])) == [href("clearlii-daily-30pk")]
    assert callout_hrefs(render(LENS_BY_ID["biofinity-6pk"])) == []


def test_price_per_lens_comparison_is_kept():
    # Pin prices independently of the daily catalogue. Real pack prices may
    # cross the one-percent threshold without changing the expected behaviour.
    products = {}
    for pack_size, price in [(30, 240.0), (90, 540.0), (180, 900.0)]:
        product_id = f"everclear-elite-{pack_size}pk"
        product = dict(LENS_BY_ID[product_id])
        product["offers"] = [{
            "retailer": "Testbutikk",
            "price_nok": price,
            "shipping_nok": 49.0,
            "in_stock": True,
            "checked_at": NOW.isoformat(),
            "source": "affiliate_feed",
            "url": "https://example.com/kontaktlinser/",
        }]
        products[product_id] = product

    current = products["everclear-elite-90pk"]
    html = render(current, by_id=products)
    assert "30-pakning</strong> — 8,00 kr/linse uten frakt (33 % dyrere per linse)" in html
    assert "180-pakning</strong> — 5,00 kr/linse uten frakt (17 % billigere per linse)" in html

    products["everclear-elite-180pk"]["offers"][0]["price_nok"] = 1071.0
    html = render(current, by_id=products)
    assert "180-pakning</strong> — 5,95 kr/linse uten frakt (omtrent samme pris per linse)" in html


def test_no_unrelated_products_become_siblings_synthetic():
    def prod(pid, brand="a", category="c"):
        return {"id": pid, "brand_slug": brand, "category_slug": category, "slug": pid, "name": pid}
    by_id = {p["id"]: p for p in [
        prod("foo-30pk"), prod("foo-90pk"), prod("foo-180pk", brand="b"),           # annet merke, samme stamme
        prod("foo-6pk", category="x"),                                                  # annen kategori, samme stamme
        prod("foo-astigmatism-30pk"), prod("foo-astigmatism-90pk"),                    # annen variant (egen stamme)
        prod("foo-multifocal-30pk"), prod("foobar-30pk"), prod("foo"), prod("foo-2pkx"),  # lignende navn, ikke samme stamme
    ]}
    siblings = rt.find_pack_siblings(by_id["foo-30pk"], by_id)
    assert [(size, p["id"]) for size, p in siblings] == [(90, "foo-90pk")], siblings
    assert [(size, p["id"]) for size, p in rt.find_pack_siblings(by_id["foo-astigmatism-90pk"], by_id)] == [(30, "foo-astigmatism-30pk")]
    assert rt.find_pack_siblings(by_id["foo"], by_id) == []


def test_every_real_sibling_is_the_same_product_in_another_pack():
    def name_without_pack(p):
        return re.sub(r"\s*\d+-pack$", "", p["name"]).replace("Focus Dailies All Day Comfort", "Focus Dailies")
    checked = 0
    for p in LENSES:
        for size, sib in rt.find_pack_siblings(p, LENS_BY_ID):
            checked += 1
            assert sib["id"] != p["id"] and size != int(re.search(r"-(\d+)pk$", p["id"]).group(1))
            assert sib["brand_slug"] == p["brand_slug"] and sib["category_slug"] == p["category_slug"], (p["id"], sib["id"])
            assert name_without_pack(sib) == name_without_pack(p), (p["id"], sib["id"])
    assert checked > 50


# ----------------------------------------------------------------- DN-2

def test_daily_faq_follows_the_product_property_for_every_lens():
    daily_without, other_with = [], []
    for p in LENSES:
        if not re.search(r"-\d+pk$", p["id"]):
            continue
        has_faq = any(q.startswith("Hvor lenge varer") for q in faq_questions(render(p)))
        if spec(p, "Brukstid") == "Dagslinse" and not has_faq:
            daily_without.append(p["id"])
        if spec(p, "Brukstid") != "Dagslinse" and has_faq:
            other_with.append(p["id"])
    assert not daily_without, daily_without
    assert not other_with, other_with


def test_daily_toric_multifocal_and_colored_lenses_get_the_faq_and_monthly_do_not():
    for pid in ("dailies-total1-multifocal-90pk", "acuvue-moist-astigmatism-30pk", "freshlook-oneday-30pk", "everclear-elite-90pk"):
        assert any(q.startswith("Hvor lenge varer") for q in faq_questions(render(LENS_BY_ID[pid]))), pid
    for pid in ("biofinity-6pk", "biofinity-toric-6pk"):
        assert not any(q.startswith("Hvor lenge varer") for q in faq_questions(render(LENS_BY_ID[pid]))), pid


def test_faq_is_driven_by_the_property_not_the_category():
    monthly_as_daily = copy.deepcopy(LENS_BY_ID["biofinity-6pk"])
    monthly_as_daily["specs"] = [[k, "Dagslinse" if k == "Brukstid" else v] for k, v in monthly_as_daily["specs"]]
    assert any(q.startswith("Hvor lenge varer") for q in faq_questions(render(monthly_as_daily)))
    daily_as_monthly = copy.deepcopy(LENS_BY_ID["everclear-elite-90pk"])
    daily_as_monthly["specs"] = [[k, "Månedslinse" if k == "Brukstid" else v] for k, v in daily_as_monthly["specs"]]
    assert not any(q.startswith("Hvor lenge varer") for q in faq_questions(render(daily_as_monthly)))


def test_published_faq_text_is_unchanged():
    for pid in ("dailies-total1-multifocal-90pk", "everclear-elite-90pk"):
        assert faq_answer(render(LENS_BY_ID[pid]), "Hvor lenge varer") == PUBLISHED_FAQ_90, pid


# ----------------------------------------------------------------- DN-3

TOTAL1_IDS = next(f for f in FAMILIES if f["slug"] == "dailies-total1")["member_ids"]


def test_total1_alias_appears_exactly_once_and_only_on_the_total1_pages():
    wrong = {}
    for p in LENSES:
        count = render(p).count("Total 1")
        expected = 1 if p["id"] in TOTAL1_IDS else 0
        if count != expected:
            wrong[p["id"]] = count
    assert not wrong, wrong
    assert len(TOTAL1_IDS) == 7


def test_total1_alias_sentence_is_neutral_and_name_specific():
    html = render(LENS_BY_ID["dailies-total1-multifocal-90pk"])
    assert "<p>Produktnavnet kan også skrives Dailies Total 1 Multifocal.</p>" in html
    assert "<p>Produktnavnet kan også skrives Dailies Total 1.</p>" in render(LENS_BY_ID["dailies-total1-30pk"])
    assert "<p>Produktnavnet kan også skrives Dailies Total 1 for Astigmatism.</p>" in render(LENS_BY_ID["dailies-total1-astigmatism-90pk"])
    assert "hos mange butikker" not in html and "butikker skriver" not in html


def test_total1_alias_does_not_touch_title_h1_canonical_or_schema():
    pid = "dailies-total1-multifocal-90pk"
    html = render(LENS_BY_ID[pid])
    assert "<title>Dailies Total1 Multifocal 90-pack – Sammenlign priser</title>" in html
    assert re.search(r"<h1[^>]*>Dailies Total1 Multifocal 90-pack</h1>", html)
    assert '<link rel="canonical" href="https://kontaktlinser.no/kontaktlinser/dailies/dailies-total1-multifocal-90-pack/">' in html
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.DOTALL):
        assert "Total 1" not in block
    meta = re.search(r'<meta name="description" content="([^"]*)"', html).group(1)
    assert "Total 1" not in meta


def test_alt_name_is_opt_in_per_family():
    assert gp.family_lookup_entry({"slug": "x", "name": "X"}) == {"slug": "x", "name": "X"}
    assert gp.family_lookup_entry({"slug": "x", "name": "X", "alt_name": "X 1"})["alt_name"] == "X 1"
    assert [f["slug"] for f in FAMILIES if f.get("alt_name")] == ["dailies-total1"]


# ----------------------------------------------------------------- GSC-pilot

def test_gsc_pilot_exact_five_products_and_metadata():
    assert len(rt._GSC_PRODUCT_SEO_PILOT) == 5
    _assert_gsc_pilot_metadata(rt._GSC_PRODUCT_SEO_PILOT)


def test_gsc_pilot_round_2_preserves_cohort_and_pack_identity():
    expected = {
        ("acuvue", "1-day-acuvue-moist-90-pack"),
        ("dailies", "dailies-total1-30-pack"),
        ("acuvue", "1-day-acuvue-moist-for-astigmatism-30-pack"),
        ("acuvue", "acuvue-oasys-6-pack"),
        ("everclear", "everclear-elite-90-pack"),
    }
    assert rt._GSC_PRODUCT_SEO_PILOT_ROUND_2 == expected
    assert expected.isdisjoint(rt._GSC_PRODUCT_SEO_PILOT)
    _assert_gsc_pilot_metadata(expected)


def test_gsc_pilot_round_3_preserves_prior_cohorts_and_pack_identity():
    expected = {
        ("everclear", "everclear-ultimate1-30-pack"),
        ("acuvue", "acuvue-oasys-max-1-day-for-astigmatism-30-pack"),
        ("dailies", "dailies-aquacomfort-plus-toric-90-pack"),
        ("acuvue", "1-day-acuvue-moist-multifocal-90-pack"),
        ("dailies", "dailies-aquacomfort-plus-multifocal-90-pack"),
    }
    assert rt._GSC_PRODUCT_SEO_PILOT_ROUND_3 == expected
    assert expected.isdisjoint(rt._GSC_PRODUCT_SEO_PILOT | rt._GSC_PRODUCT_SEO_PILOT_ROUND_2)
    _assert_gsc_pilot_metadata(expected)


def test_gsc_pilot_round_4_preserves_prior_cohorts_and_pack_identity():
    expected = {
        ("dailies", "dailies-total1-90-pack"),
        ("dailies", "dailies-total1-180-pack"),
        ("dailies", "dailies-total1-multifocal-90-pack"),
        ("acuvue", "1-day-acuvue-moist-multifocal-30-pack"),
        ("acuvue", "acuvue-oasys-multifocal-6-pack"),
    }
    previous = rt._GSC_PRODUCT_SEO_PILOT | rt._GSC_PRODUCT_SEO_PILOT_ROUND_2 | rt._GSC_PRODUCT_SEO_PILOT_ROUND_3
    assert rt._GSC_PRODUCT_SEO_PILOT_ROUND_4 == expected
    assert expected.isdisjoint(previous)
    _assert_gsc_pilot_metadata(expected)


def test_gsc_pilot_round_5_preserves_prior_cohorts_and_pack_identity():
    expected = {
        ("acuvue", "acuvue-oasys-max-1-day-multifocal-for-astigmatism-30-pack"),
    }
    previous = (
        rt._GSC_PRODUCT_SEO_PILOT | rt._GSC_PRODUCT_SEO_PILOT_ROUND_2
        | rt._GSC_PRODUCT_SEO_PILOT_ROUND_3 | rt._GSC_PRODUCT_SEO_PILOT_ROUND_4
    )
    assert rt._GSC_PRODUCT_SEO_PILOT_ROUND_5 == expected
    assert expected.isdisjoint(previous)
    _assert_gsc_pilot_metadata(expected)


def test_gsc_pilot_round_6_is_limited_to_canonical_focus_dailies_90_pack():
    expected = {("dailies", "focus-dailies-90-pack")}
    previous = (
        rt._GSC_PRODUCT_SEO_PILOT | rt._GSC_PRODUCT_SEO_PILOT_ROUND_2
        | rt._GSC_PRODUCT_SEO_PILOT_ROUND_3 | rt._GSC_PRODUCT_SEO_PILOT_ROUND_4
        | rt._GSC_PRODUCT_SEO_PILOT_ROUND_5
    )
    assert rt._GSC_PRODUCT_SEO_PILOT_ROUND_6 == expected
    assert expected.isdisjoint(previous)
    _assert_gsc_pilot_metadata(expected)


def test_gsc_pilot_round_7_is_limited_to_selected_everclear_ultimate_packs():
    expected = {
        ("everclear", "everclear-ultimate1-90-pack"),
        ("everclear", "everclear-ultimate1-astigmatism-30-pack"),
        ("everclear", "everclear-ultimate30-astigmatism-3-pack"),
    }
    previous = (
        rt._GSC_PRODUCT_SEO_PILOT | rt._GSC_PRODUCT_SEO_PILOT_ROUND_2
        | rt._GSC_PRODUCT_SEO_PILOT_ROUND_3 | rt._GSC_PRODUCT_SEO_PILOT_ROUND_4
        | rt._GSC_PRODUCT_SEO_PILOT_ROUND_5 | rt._GSC_PRODUCT_SEO_PILOT_ROUND_6
    )
    assert rt._GSC_PRODUCT_SEO_PILOT_ROUND_7 == expected
    assert expected.isdisjoint(previous)
    _assert_gsc_pilot_metadata(expected)


def test_gsc_pilot_round_8_is_limited_to_acuvue_max_multifocal_90_pack():
    expected = {("acuvue", "acuvue-oasys-max-1-day-multifocal-90-pack")}
    previous = (
        rt._GSC_PRODUCT_SEO_PILOT | rt._GSC_PRODUCT_SEO_PILOT_ROUND_2
        | rt._GSC_PRODUCT_SEO_PILOT_ROUND_3 | rt._GSC_PRODUCT_SEO_PILOT_ROUND_4
        | rt._GSC_PRODUCT_SEO_PILOT_ROUND_5 | rt._GSC_PRODUCT_SEO_PILOT_ROUND_6
        | rt._GSC_PRODUCT_SEO_PILOT_ROUND_7
    )
    assert rt._GSC_PRODUCT_SEO_PILOT_ROUND_8 == expected
    assert expected.isdisjoint(previous)
    _assert_gsc_pilot_metadata(expected)


def test_gsc_pilot_round_9_is_limited_to_canonical_everclear_adm_90_pack():
    expected = {("everclear", "everclear-adm-90-pack")}
    previous = (
        rt._GSC_PRODUCT_SEO_PILOT | rt._GSC_PRODUCT_SEO_PILOT_ROUND_2
        | rt._GSC_PRODUCT_SEO_PILOT_ROUND_3 | rt._GSC_PRODUCT_SEO_PILOT_ROUND_4
        | rt._GSC_PRODUCT_SEO_PILOT_ROUND_5 | rt._GSC_PRODUCT_SEO_PILOT_ROUND_6
        | rt._GSC_PRODUCT_SEO_PILOT_ROUND_7 | rt._GSC_PRODUCT_SEO_PILOT_ROUND_8
    )
    assert rt._GSC_PRODUCT_SEO_PILOT_ROUND_9 == expected
    assert expected.isdisjoint(previous)
    _assert_gsc_pilot_metadata(expected)


def test_air_optix_night_day_metadata_uses_only_the_six_pack():
    product_key = ("air-optix", "air-optix-night-day-aqua-6-pack")
    assert rt._GSC_AIR_OPTIX_NIGHT_DAY_6_PACK == product_key
    _assert_gsc_pilot_metadata({product_key})


def test_dailies_aquacomfort_multifocal_metadata_uses_only_the_30_pack():
    product_key = ("dailies", "dailies-aquacomfort-plus-multifocal-30-pack")
    assert rt._GSC_DAILIES_AQUACOMFORT_MULTIFOCAL_30_PACK == product_key
    _assert_gsc_pilot_metadata({product_key})


def test_acuvue_oasys_1_day_astigmatism_metadata_uses_only_the_30_pack():
    product_key = ("acuvue", "acuvue-oasys-1-day-for-astigmatism-30-pack")
    assert rt._GSC_ACUVUE_OASYS_1_DAY_ASTIGMATISM_30_PACK == product_key
    _assert_gsc_pilot_metadata({product_key})


def test_biofinity_metadata_uses_only_the_six_pack():
    product_key = ("biofinity", "biofinity-6-pack")
    assert rt._GSC_BIOFINITY_6_PACK == product_key
    _assert_gsc_pilot_metadata({product_key})


def test_acuvue_moist_metadata_uses_only_the_30_pack():
    product_key = ("acuvue", "1-day-acuvue-moist-30-pack")
    assert rt._GSC_ACUVUE_MOIST_30_PACK == product_key
    _assert_gsc_pilot_metadata({product_key})


def test_biotrue_oneday_metadata_uses_only_the_spherical_90_pack():
    product_key = ("biotrue", "biotrue-oneday-90-pack")
    assert rt._GSC_BIOTRUE_ONEDAY_90_PACK == product_key
    _assert_gsc_pilot_metadata({product_key})


def test_acuvue_oasys_astigmatism_metadata_uses_only_the_six_pack():
    product_key = ("acuvue", "acuvue-oasys-for-astigmatism-6-pack")
    assert rt._GSC_ACUVUE_OASYS_ASTIGMATISM_6_PACK == product_key
    _assert_gsc_pilot_metadata({product_key})


def test_proclear_sphere_metadata_uses_only_the_six_pack():
    product_key = ("proclear", "proclear-sphere-6-pack")
    assert rt._GSC_PROCLEAR_SPHERE_6_PACK == product_key
    _assert_gsc_pilot_metadata({product_key})


def test_myday_metadata_uses_only_the_spherical_90_pack():
    product_key = ("myday", "myday-90-pack")
    assert rt._GSC_MYDAY_90_PACK == product_key
    _assert_gsc_pilot_metadata({product_key})


def test_dailies_aquacomfort_metadata_uses_only_the_180_pack():
    product_key = ("dailies", "dailies-aquacomfort-plus-180-pack")
    assert rt._GSC_DAILIES_AQUACOMFORT_180_PACK == product_key
    _assert_gsc_pilot_metadata({product_key})


def test_everclear_elite_metadata_uses_only_the_180_pack():
    product_key = ("everclear", "everclear-elite-180-pack")
    assert rt._GSC_EVERCLEAR_ELITE_180_PACK == product_key
    _assert_gsc_pilot_metadata({product_key})


def test_biotrue_presbyopia_metadata_uses_only_the_ninety_pack():
    product_key = ("biotrue", "biotrue-oneday-for-presbyopia-90-pack")
    assert rt._GSC_BIOTRUE_PRESBYOPIA_90_PACK == product_key
    _assert_gsc_pilot_metadata({product_key})


def test_myday_multifocal_metadata_uses_only_the_thirty_pack():
    product_key = ("myday", "myday-multifocal-30-pack")
    assert rt._GSC_MYDAY_MULTIFOCAL_30_PACK == product_key
    _assert_gsc_pilot_metadata({product_key})


def test_biofinity_toric_metadata_uses_only_the_six_pack():
    product_key = ("biofinity", "biofinity-toric-6-pack")
    assert rt._GSC_BIOFINITY_TORIC_6_PACK == product_key
    _assert_gsc_pilot_metadata({product_key})


def test_eyexpert_metadata_names_price_without_implying_multiple_offers():
    product = next(p for p in LENSES if p["slug"] == "eyexpert-natural-30-pack")
    assert (product["brand_slug"], product["slug"]) == rt._GSC_EYEXPERT_NATURAL
    name = product["name"]
    eligible = {**product["offers"][0], "checked_at": NOW.isoformat(), "in_stock": True}
    title = f"{name} – Pris og tilgjengelighet"
    price = rt._fmt_kr(eligible["price_nok"])
    description = f"{name}: Pris {price} uten frakt hos {eligible['retailer']}."
    html = render({**product, "offers": [eligible]})
    assert f"<title>{title}</title>" in html
    assert f'<meta name="description" content="{description}">' in html
    assert f'<meta property="og:description" content="{description}">' in html
    unavailable = render({**product, "offers": []})
    assert f'<meta name="description" content="{name}. Ingen ferske priser på lager akkurat nå.">' in unavailable


def _assert_gsc_pilot_metadata(cohort):
    selected = [p for p in LENSES if (p["brand_slug"], p["slug"]) in cohort]
    assert len(selected) == len(cohort)
    for p in selected:
        current = rt._current_product_offers(rt.reconcile_product(p["offers"], NOW))
        title, description = rt._gsc_product_seo_metadata(p["name"], current)
        html = render(p)
        assert f"<title>{rt.escape(title)}</title>" in html
        assert f'<meta name="description" content="{rt.escape(description)}">' in html
        assert f'<meta property="og:title" content="{rt.escape(title)}">' in html
        assert f'<meta property="og:description" content="{rt.escape(description)}">' in html
        assert f'<link rel="canonical" href="{rt.BASE_URL}/kontaktlinser/{p["brand_slug"]}/{p["slug"]}/">' in html
        assert p["name"] in title and len(title) <= 70
        if current:
            assert rt._fmt_kr(current[0]["price_nok"]) + " uten frakt" in description
        else:
            assert "Ingen ferske priser" in description and " kr" not in description


def test_gsc_jan1_three_packs_metadata_only_and_safe_fallback():
    cohort = {
        ("everclear", "everclear-elite-5-pack"),
        ("biofinity", "biofinity-xr-6-pack"),
        ("ultra", "ultra-6-pack"),
    }
    assert rt._GSC_PRODUCT_SEO_PILOT_JAN1 == cohort
    selected = [p for p in LENSES if (p["brand_slug"], p["slug"]) in cohort]
    assert len(selected) == len(cohort)

    def without_metadata(html):
        head, body = html.split("</head>", 1)
        head = re.sub(r'<title>[^<]*</title>', '', head, count=1)
        head = re.sub(r'<meta name="description" content="[^"]*">', '', head, count=1)
        head = re.sub(r'<meta property="og:(?:title|description)" content="[^"]*">', '', head)
        return head + "</head>" + body

    for p in selected:
        current = rt._current_product_offers(rt.reconcile_product(p["offers"], NOW))
        title, description = rt._gsc_product_seo_metadata(p["name"], current, describe_single_offer=True)
        html = render(p)
        assert f"<title>{rt.escape(title)}</title>" in html
        assert f'<meta name="description" content="{rt.escape(description)}">' in html
        assert f'<meta property="og:title" content="{rt.escape(title)}">' in html
        assert f'<meta property="og:description" content="{rt.escape(description)}">' in html
        assert f'<link rel="canonical" href="{rt.BASE_URL}/kontaktlinser/{p["brand_slug"]}/{p["slug"]}/">' in html
        assert p["name"] in title and len(title) <= 70
        if current:
            assert rt._fmt_kr(current[0]["price_nok"]) + " uten frakt" in description
        else:
            assert "Ingen ferske priser" in description and " kr" not in description

        # Alt utenom de fire head-feltene må være byteidentisk.
        try:
            rt._GSC_PRODUCT_SEO_PILOT_JAN1 = frozenset()
            baseline = render(p)
        finally:
            rt._GSC_PRODUCT_SEO_PILOT_JAN1 = frozenset(cohort)
        assert without_metadata(html) == without_metadata(baseline)

        for offers in ([], [{**o, "in_stock": False} for o in p["offers"]]):
            fallback = render({**p, "offers": offers})
            assert f'<title>{rt.escape(p["name"] + " – Pris og tilgjengelighet")}</title>' in fallback
            assert f'<meta name="description" content="{rt.escape(p["name"] + ". Ingen ferske priser på lager akkurat nå.")}">' in fallback
        if p["offers"]:
            offer = {**p["offers"][0], "checked_at": NOW.isoformat(), "in_stock": True,
                     "is_stale": False}
            one = render({**p, "offers": [offer]})
            single_title, single_desc = rt._gsc_product_seo_metadata(
                p["name"], [offer], describe_single_offer=True)
            assert f"<title>{rt.escape(single_title)}</title>" in one
            assert f'<meta name="description" content="{rt.escape(single_desc)}">' in one
            assert "Laveste pris" not in single_desc and "uten frakt" in single_desc


def test_gsc_jan1_dailies_metadata_only_and_safe_fallback():
    cohort = {
        ("dailies", "dailies-total1-multifocal-30-pack"),
        ("dailies", "dailies-total1-for-astigmatism-90-pack"),
    }
    assert rt._GSC_PRODUCT_SEO_PILOT_JAN1_DAILIES == cohort
    # Nye URL-er må ikke finnes i en tidligere produktkohort.
    earlier = set()
    for key, value in vars(rt).items():
        if key.startswith("_GSC_") and key != "_GSC_PRODUCT_SEO_PILOT_JAN1_DAILIES":
            if isinstance(value, frozenset):
                earlier.update(value)
            elif isinstance(value, tuple) and len(value) == 2:
                earlier.add(value)
    assert cohort.isdisjoint(earlier)
    selected = [p for p in LENSES if (p["brand_slug"], p["slug"]) in cohort]
    assert len(selected) == len(cohort)

    def without_metadata(html):
        head, body = html.split("</head>", 1)
        head = re.sub(r'<title>[^<]*</title>', '', head, count=1)
        head = re.sub(r'<meta name="description" content="[^"]*">', '', head, count=1)
        head = re.sub(r'<meta property="og:(?:title|description)" content="[^"]*">', '', head)
        return head + "</head>" + body

    for p in selected:
        current = rt._current_product_offers(rt.reconcile_product(p["offers"], NOW))
        title, description = rt._gsc_product_seo_metadata(p["name"], current, describe_single_offer=True)
        html = render(p)
        assert f"<title>{rt.escape(title)}</title>" in html
        assert f'<meta name="description" content="{rt.escape(description)}">' in html
        assert f'<meta property="og:title" content="{rt.escape(title)}">' in html
        assert f'<meta property="og:description" content="{rt.escape(description)}">' in html
        assert f'<link rel="canonical" href="{rt.BASE_URL}/kontaktlinser/{p["brand_slug"]}/{p["slug"]}/">' in html
        assert p["name"] in title and len(title) <= 70
        if current:
            assert rt._fmt_kr(current[0]["price_nok"]) + " uten frakt" in description
        else:
            assert "Ingen ferske priser" in description and " kr" not in description

        # Alt utenom de fire head-feltene må være byteidentisk.
        try:
            rt._GSC_PRODUCT_SEO_PILOT_JAN1_DAILIES = frozenset()
            baseline = render(p)
        finally:
            rt._GSC_PRODUCT_SEO_PILOT_JAN1_DAILIES = frozenset(cohort)
        assert without_metadata(html) == without_metadata(baseline)

        for offers in ([], [{**o, "in_stock": False} for o in p["offers"]]):
            fallback = render({**p, "offers": offers})
            assert f'<title>{rt.escape(p["name"] + " – Pris og tilgjengelighet")}</title>' in fallback
            assert f'<meta name="description" content="{rt.escape(p["name"] + ". Ingen ferske priser på lager akkurat nå.")}">' in fallback
        if p["offers"]:
            offer = {**p["offers"][0], "checked_at": NOW.isoformat(), "in_stock": True,
                     "is_stale": False}
            one = render({**p, "offers": [offer]})
            single_title, single_desc = rt._gsc_product_seo_metadata(
                p["name"], [offer], describe_single_offer=True)
            assert f"<title>{rt.escape(single_title)}</title>" in one
            assert f'<meta name="description" content="{rt.escape(single_desc)}">' in one
            assert "Laveste pris" not in single_desc and "uten frakt" in single_desc


def test_gsc_jan1_cooper_metadata_only_and_safe_fallback():
    cohort = {
        ("biofinity", "biofinity-multifocal-6-pack"),
        ("clariti", "clariti-1-day-90-pack"),
    }
    assert rt._GSC_PRODUCT_SEO_PILOT_JAN1_COOPER == cohort
    # Nye URL-er må ikke finnes i en tidligere produktkohort.
    earlier = set()
    for key, value in vars(rt).items():
        if key.startswith("_GSC_") and key != "_GSC_PRODUCT_SEO_PILOT_JAN1_COOPER":
            if isinstance(value, frozenset):
                earlier.update(value)
            elif isinstance(value, tuple) and len(value) == 2:
                earlier.add(value)
    assert cohort.isdisjoint(earlier)
    selected = [p for p in LENSES if (p["brand_slug"], p["slug"]) in cohort]
    assert len(selected) == len(cohort)

    def without_metadata(html):
        head, body = html.split("</head>", 1)
        head = re.sub(r'<title>[^<]*</title>', '', head, count=1)
        head = re.sub(r'<meta name="description" content="[^"]*">', '', head, count=1)
        head = re.sub(r'<meta property="og:(?:title|description)" content="[^"]*">', '', head)
        return head + "</head>" + body

    for p in selected:
        current = rt._current_product_offers(rt.reconcile_product(p["offers"], NOW))
        title, description = rt._gsc_product_seo_metadata(p["name"], current, describe_single_offer=True)
        html = render(p)
        assert f"<title>{rt.escape(title)}</title>" in html
        assert f'<meta name="description" content="{rt.escape(description)}">' in html
        assert f'<meta property="og:title" content="{rt.escape(title)}">' in html
        assert f'<meta property="og:description" content="{rt.escape(description)}">' in html
        assert f'<link rel="canonical" href="{rt.BASE_URL}/kontaktlinser/{p["brand_slug"]}/{p["slug"]}/">' in html
        assert p["name"] in title and len(title) <= 70
        if current:
            assert rt._fmt_kr(current[0]["price_nok"]) + " uten frakt" in description
        else:
            assert "Ingen ferske priser" in description and " kr" not in description

        # Alt utenom de fire head-feltene må være byteidentisk.
        try:
            rt._GSC_PRODUCT_SEO_PILOT_JAN1_COOPER = frozenset()
            baseline = render(p)
        finally:
            rt._GSC_PRODUCT_SEO_PILOT_JAN1_COOPER = frozenset(cohort)
        assert without_metadata(html) == without_metadata(baseline)

        for offers in ([], [{**o, "in_stock": False} for o in p["offers"]],
                       [{**o, "checked_at": "2020-01-01T00:00:00+00:00", "is_stale": True}
                        for o in p["offers"]]):
            fallback = render({**p, "offers": offers})
            assert f'<title>{rt.escape(p["name"] + " – Pris og tilgjengelighet")}</title>' in fallback
            assert f'<meta name="description" content="{rt.escape(p["name"] + ". Ingen ferske priser på lager akkurat nå.")}">' in fallback
        if p["offers"]:
            offer = {**p["offers"][0], "checked_at": NOW.isoformat(), "in_stock": True,
                     "is_stale": False}
            one = render({**p, "offers": [offer]})
            single_title, single_desc = rt._gsc_product_seo_metadata(
                p["name"], [offer], describe_single_offer=True)
            assert f"<title>{rt.escape(single_title)}</title>" in one
            assert f'<meta name="description" content="{rt.escape(single_desc)}">' in one
            assert "Laveste pris" not in single_desc and "uten frakt" in single_desc




def test_iwear_brand_intent_clarifies_mapped_product_prices():
    from unittest.mock import patch

    all_labels = json.loads((ROOT / "private_labels.json").read_text(encoding="utf-8"))["labels"]
    labels = [label for label in all_labels if label["chain"] == "Brilleland"]
    assert labels and all(label["real_product_id"] in BY_ID for label in labels)
    assert rt._GSC_IWEAR_BRAND_INTENT == {"iwear"}
    title = "iWear linser – Produktoversikt og priser | Kontaktlinser.no"
    description = "Finn iWear-navnet ditt og se tilknyttede produkter. Når tilbud finnes, sammenlign varepriser uten frakt fra norske nettbutikker."
    intro = "Velg iWear-navnet ditt i oversikten. Vareprisene uten frakt gjelder de tilknyttede produktene når tilbud finnes."
    explainer = '<strong>Hva er iWear?</strong> I oversikten er iWear-navn koblet til eksisterende katalogprodukter. Sjekk produktnavn og pakningsstørrelse hos nettbutikken før du bestiller. Se <a href="/private-label/">oversikten over optikerkjedenes egne merker</a> for hvilken kjede som står bak.'

    def render_brand(items=labels, products=BY_ID, chain="Brilleland"):
        return rt.render_private_label_brand_page(chain, items, products, CATALOG["categories"], NOW)

    markup = render_brand()
    with patch.object(rt, "_GSC_IWEAR_BRAND_INTENT", frozenset()):
        baseline = render_brand()
    assert f"<title>{rt.escape(title)}</title>" in markup
    assert f'<meta name="description" content="{rt.escape(description)}">' in markup
    assert f'<meta property="og:title" content="{rt.escape(title)}">' in markup
    assert f'<meta property="og:description" content="{rt.escape(description)}">' in markup
    assert '<link rel="canonical" href="https://kontaktlinser.no/merke/iwear/">' in markup
    assert '<h1>iWear kontaktlinser</h1>' in markup
    assert f"<p>{intro}</p>" in markup and f"<p>{explainer}</p>" in markup
    assert "Vær obs på dette før du bytter:" in markup

    def normalize(html):
        head, body = html.split("</head>", 1)
        head = re.sub(r'<title>[^<]*</title>', '', head, count=1)
        head = re.sub(r'<meta name="description" content="[^"]*">', '', head, count=1)
        head = re.sub(r'<meta property="og:(?:title|description)" content="[^"]*">', '', head)
        body = re.sub(r'(<div class="hero-copy">.*?<h1>.*?</h1>.*?)(<p>(?:Sortimentet omfatter|Vi følger prisen på|Velg iWear-navnet).*?</p>)',
                      r'\1<INTRO>', body, count=1, flags=re.S)
        body = re.sub(r'(<div class="private-label-explainer">\s*)<p>.*?</p>',
                      r'\1<EXPLAINER>', body, count=1, flags=re.S)
        return head + "</head>" + body

    # Every other byte (cards, links, price/offer data, schema and safeguards) must match.
    assert normalize(markup) == normalize(baseline)
    for label in labels:
        assert f'/private-label/{label["slug"]}/' in markup
        p = BY_ID[label["real_product_id"]]
        assert f'/kontaktlinser/{p["brand_slug"]}/{p["slug"]}/' in markup
    # No fabricated availability or price; Brilleland may itself have an eligible offer.
    no_offers = render_brand(products={pid: {**p, "offers": []} for pid, p in BY_ID.items()})
    assert f'<meta name="description" content="{rt.escape(description)}">' in no_offers
    assert f"<p>{intro}</p>" in no_offers and "Ingen tilbud tilgjengelig" in no_offers
    assert " kr" not in description
    for empty in (render_brand([]), render_brand(products={})):
        assert f'<meta name="description" content="{rt.escape("Se informasjon om iWear og optikerkjedenes egne merkenavn. Ingen produktkoblinger er tilgjengelige akkurat nå.")}">' in empty
        assert "<p>Ingen produktkoblinger er tilgjengelige akkurat nå.</p>" in empty and intro not in empty
    for chain in ("Specsavers", "Synsam"):
        other = [label for label in all_labels if label["chain"] == chain]
        assert other
        unchanged = render_brand(other, chain=chain)
        with patch.object(rt, "_GSC_IWEAR_BRAND_INTENT", frozenset()):
            assert unchanged == render_brand(other, chain=chain)


def test_easyvision_brand_intent_distinguishes_catalog_offers():
    from unittest.mock import patch

    all_labels = json.loads((ROOT / "private_labels.json").read_text(encoding="utf-8"))["labels"]
    labels = [label for label in all_labels if label["chain"] == "Specsavers"]
    assert labels and all(label["real_product_id"] in BY_ID for label in labels)
    assert rt._GSC_PRIVATE_LABEL_BRAND_INTENT == {"easyvision"}
    title = "Easyvision linser – Produktoversikt og priser | Kontaktlinser.no"
    description = "Finn Easyvision-navnet ditt og se tilknyttede katalogprodukter. Når tilbud finnes, gjelder vareprisene disse produktene, uten frakt."
    intro = "Velg Easyvision-navnet ditt i oversikten. Vareprisene uten frakt gjelder de tilknyttede katalogproduktene, ikke direkte tilbud på Easyvision-pakninger."
    explainer = '<strong>Hva er Easyvision?</strong> I oversikten er Easyvision-navn koblet til eksisterende katalogprodukter. Se <a href="/private-label/">oversikten over optikerkjedenes egne merker</a> for hvilken kjede som står bak.'

    def render_brand(labels, products=BY_ID, chain="Specsavers"):
        return rt.render_private_label_brand_page(chain, labels, products, CATALOG["categories"], NOW)

    markup = render_brand(labels)
    with patch.object(rt, "_GSC_PRIVATE_LABEL_BRAND_INTENT", frozenset()):
        baseline = render_brand(labels)
    assert f"<title>{rt.escape(title)}</title>" in markup
    assert f'<meta name="description" content="{rt.escape(description)}">' in markup
    assert f'<meta property="og:title" content="{rt.escape(title)}">' in markup
    assert f'<meta property="og:description" content="{rt.escape(description)}">' in markup
    assert '<link rel="canonical" href="https://kontaktlinser.no/merke/easyvision/">' in markup
    assert '<h1>Easyvision kontaktlinser</h1>' in markup and f"<p>{intro}</p>" in markup
    assert f"<p>{explainer}</p>" in markup
    assert "Vær obs på dette før du bytter:" in markup

    # Bare head og to tekstfelt; kartlegging, priser, kort, lenker,
    # schema og eksisterende forbehold er dermed identiske.
    def normalize(html):
        head, body = html.split("</head>", 1)
        head = re.sub(r'<title>[^<]*</title>', '', head, count=1)
        head = re.sub(r'<meta name="description" content="[^"]*">', '', head, count=1)
        head = re.sub(r'<meta property="og:(?:title|description)" content="[^"]*">', '', head)
        body = re.sub(r'(<div class="hero-copy">.*?<h1>.*?</h1>.*?)(<p>(?:Sortimentet omfatter|Vi følger prisen på|Velg Easyvision-navnet).*?</p>)',
                      r'\1<INTRO>', body, count=1, flags=re.S)
        body = re.sub(r'(<div class="private-label-explainer">\s*)<p>.*?</p>',
                      r'\1<EXPLAINER>', body, count=1, flags=re.S)
        return head + "</head>" + body

    assert normalize(markup) == normalize(baseline)
    for label in labels:
        assert f'/private-label/{label["slug"]}/' in markup
        p = BY_ID[label["real_product_id"]]
        assert f'/kontaktlinser/{p["brand_slug"]}/{p["slug"]}/' in markup
    no_offers = render_brand(labels, {pid: {**p, "offers": []} for pid, p in BY_ID.items()})
    assert f'<meta name="description" content="{rt.escape(description)}">' in no_offers
    assert " kr" not in description and f"<p>{intro}</p>" in no_offers
    empty = render_brand([])
    assert f'<meta name="description" content="{rt.escape("Se informasjon om Easyvision og optikerkjedenes egne merkenavn. Ingen produktkoblinger er tilgjengelige akkurat nå.")}">' in empty
    assert "<p>Ingen produktkoblinger er tilgjengelige akkurat nå.</p>" in empty and intro not in empty
    other = [label for label in all_labels if label["chain"] == "Synsam"]
    unchanged = render_brand(other, chain="Synsam")
    with patch.object(rt, "_GSC_PRIVATE_LABEL_BRAND_INTENT", frozenset()):
        assert unchanged == render_brand(other, chain="Synsam")


def test_everclear_elite_brand_pack_links():
    from unittest.mock import patch

    products = [p for p in LENSES if p["brand_slug"] == "everclear"]
    packs = (5, 30, 90, 180)
    assert rt._GSC_ELITE_BRAND_LINK_PACKS == packs
    links = [f'<a href="/kontaktlinser/everclear/everclear-elite-{n}-pack/">{n}-pakning</a>'
             for n in packs]
    sentence = " Velg everclear ELITE: " + ", ".join(links[:-1]) + " eller " + links[-1] + "."

    def brand_render(items, brand="everclear"):
        return rt.render_brand_page(brand, items[0]["brand_label"] if items else brand,
                                    items, CATALOG["categories"], FAMILIES, NOW)

    markup = brand_render(products)
    assert markup.count(sentence) == 1
    with patch.object(rt, "_GSC_ELITE_BRAND_LINK_PACKS", ()):
        baseline = brand_render(products)
    # Only the extra contextual navigation sentence; no product/card/head/schema changes.
    assert markup.replace(sentence, "", 1) == baseline
    for n in packs:
        p = LENS_BY_ID[f"everclear-elite-{n}pk"]
        assert (p["brand_slug"], p["slug"], p["name"]) == (
            "everclear", f"everclear-elite-{n}-pack", f"everclear ELITE {n}-pack")
        assert rt._pack_size_from_id(p["id"])[1] == n
        href = f'/kontaktlinser/everclear/everclear-elite-{n}-pack/'
        assert markup.count(f'href="{href}"') == baseline.count(f'href="{href}"') + 1
    assert '<link rel="canonical" href="https://kontaktlinser.no/merke/everclear/">' in markup

    # No unavailable/mismatched identity is linked. Existing generic content is the fallback.
    missing = [p for p in products if p["id"] != "everclear-elite-180pk"]
    wrong = [{**p, "slug": "not-the-elite-pack"} if p["id"] == "everclear-elite-180pk" else p
             for p in products]
    for items in (missing, wrong, []):
        fallback = brand_render(items)
        assert sentence not in fallback
        with patch.object(rt, "_GSC_ELITE_BRAND_LINK_PACKS", ()):
            assert fallback == brand_render(items)
    # Links describe an actual listing even if the current prices are unavailable.
    no_offers = brand_render([{**p, "offers": []} for p in products])
    assert sentence in no_offers and " kr" not in sentence
    other = [p for p in LENSES if p["brand_slug"] == "biofinity"]
    unchanged = brand_render(other, "biofinity")
    with patch.object(rt, "_GSC_ELITE_BRAND_LINK_PACKS", ()):
        assert unchanged == brand_render(other, "biofinity")


def test_eyexpert_brand_intent_and_product_link():
    from unittest.mock import patch

    p = LENS_BY_ID["eyexpert-natural-30pk"]
    assert p["brand_slug"] == "eyexpert" and p["slug"] == "eyexpert-natural-30-pack"
    assert rt._GSC_BRAND_INTENT == {"eyexpert"}
    title = "Eyexpert linser – Pris og produktoversikt | Kontaktlinser.no"
    description = "Se Eyexpert Natural 30-pack med produktinformasjon, pakningsstørrelse og varepris uten frakt når tilbud er tilgjengelige."
    intro = '<p>Vi følger <a href="/kontaktlinser/eyexpert/eyexpert-natural-30-pack/">Eyexpert Natural 30-pack</a>. Sjekk tilgjengelighet og varepris uten frakt på produktsiden.</p>'
    href = "/kontaktlinser/eyexpert/eyexpert-natural-30-pack/"

    def render_brand(products):
        return rt.render_brand_page("eyexpert", p["brand_label"], products,
                                    CATALOG["categories"], FAMILIES, NOW)

    html = render_brand([p])
    with patch.object(rt, "_GSC_BRAND_INTENT", frozenset()):
        baseline = render_brand([p])
    assert f"<title>{rt.escape(title)}</title>" in html
    assert f'<meta name="description" content="{rt.escape(description)}">' in html
    assert f'<meta property="og:title" content="{rt.escape(title)}">' in html
    assert f'<meta property="og:description" content="{rt.escape(description)}">' in html
    assert '<link rel="canonical" href="https://kontaktlinser.no/merke/eyexpert/">' in html
    assert '<h1>Eyexpert</h1>' in html and intro in html
    assert html.count(f'href="{href}"') == baseline.count(f'href="{href}"') + 1

    # Ved identisk katalog skal bare metadata og ett introavsnitt endres.
    def normalize(html):
        head, body = html.split("</head>", 1)
        head = re.sub(r'<title>[^<]*</title>', '', head, count=1)
        head = re.sub(r'<meta name="description" content="[^"]*">', '', head, count=1)
        head = re.sub(r'<meta property="og:(?:title|description)" content="[^"]*">', '', head)
        body = re.sub(r'(<div class="hero-copy">.*?<h1>.*?</h1>.*?)(<p>(?:Vi følger|Eyexpert er en linseserie).*?</p>)',
                      r'\1<INTRO>', body, count=1, flags=re.S)
        return head + "</head>" + body

    assert normalize(html) == normalize(baseline)
    # Ingen beløp eller påstand om flere butikker når tilbud mangler.
    no_offers = render_brand([{**p, "offers": []}])
    assert f'<meta name="description" content="{rt.escape(description)}">' in no_offers
    assert intro in no_offers and " kr" not in description
    empty = render_brand([])
    assert f'<meta name="description" content="{rt.escape("Se Eyexpert-linsene vi følger. Sjekk produktinformasjon, pakningsstørrelser og varepriser uten frakt når tilbud er tilgjengelige.")}">' in empty
    assert intro not in empty and href not in empty
    # En annen merkeadresse følger opprinnelig mal.
    other = [q for q in LENSES if q["brand_slug"] == "biofinity"]
    args = ("biofinity", other[0]["brand_label"], other, CATALOG["categories"], FAMILIES, NOW)
    unchanged = rt.render_brand_page(*args)
    with patch.object(rt, "_GSC_BRAND_INTENT", frozenset()):
        assert unchanged == rt.render_brand_page(*args)




def test_cost_guide_examples_match_product_summary_and_fail_closed():
    from datetime import timedelta

    slug = "hva-koster-kontaktlinser"
    ids = ("biofinity-6pk", "acuvue-moist-30pk")
    products = {pid: copy.deepcopy(LENS_BY_ID[pid]) for pid in ids}
    original = rt.render_guide_page(slug)
    markup = rt.render_guide_page(slug, products, NOW)
    block = re.search(r'<section class="guide-price-examples".*?</section>', markup, re.S)
    assert block and markup.replace(block[0], "", 1) == original
    for pid, name, brand, page_slug, pack in rt._GUIDE_COST_EXAMPLES:
        product = products[pid]
        assert product["name"] == name and gp._pack_size_from_id(pid)[1] == pack
        current = rt._current_product_offers(rt.reconcile_product(product["offers"], NOW))
        assert current
        best = current[0]
        price = rt._fmt_kr(best["price_nok"])
        row = re.search(rf'<li data-guide-price-product="{pid}".*?</li>', block[0], re.S)[0]
        assert f'href="/kontaktlinser/{brand}/{page_slug}/"' in row
        assert f'<strong>{rt.escape(name)}</strong>' in row
        assert f'Fra {price} uten frakt' in row
        assert rt._verified_tag(best["checked_at"]) in row
        assert f'<strong>{price} uten frakt</strong>' in render(product)
        stores = len({o["retailer"].strip().casefold() for o in current})
        assert f'{stores} {"butikk" if stores == 1 else "butikker"} med ferske' in row
    assert 'Sammenlign alltid samme produkt og pakning.' in block[0]
    assert '<link rel="canonical" href="https://kontaktlinser.no/guide/hva-koster-kontaktlinser/">' in markup
    assert rt.render_guide_page(slug, {}, NOW) == original
    assert rt.render_guide_page(slug, products, NOW + timedelta(days=5)) == original
    assert rt.render_guide_page(slug, products) == original
    assert rt.render_guide_page("vedlikehold-av-kontaktlinser", products, NOW) == rt.render_guide_page("vedlikehold-av-kontaktlinser")

    for state in ("empty", "out", "wrong_pack", "wrong_name", "future", "zero", "bad_price", "bad_timestamp"):
        altered = copy.deepcopy(products)
        p = altered[ids[0]]
        if state == "empty":
            p["offers"] = []
        elif state == "wrong_pack":
            p["slug"] = "biofinity-3-pack"
        elif state == "wrong_name":
            p["name"] = "Biofinity 3-pack"
        else:
            for offer in p["offers"]:
                if state == "out":
                    offer["in_stock"] = False
                elif state == "future":
                    offer["checked_at"] = (NOW + timedelta(days=1)).isoformat()
                elif state == "zero":
                    offer["price_nok"] = 0
                elif state == "bad_price":
                    offer["price_nok"] = float("nan")
                else:
                    offer["checked_at"] = "invalid"
        candidate = rt.render_guide_page(slug, altered, NOW)
        assert f'data-guide-price-product="{ids[0]}"' not in candidate, state
        assert f'data-guide-price-product="{ids[1]}"' in candidate, state
        assert f'data-guide-price-product="{ids[0]}"' in markup
    # A single eligible offer has the correct singular wording and price, independent of shipping.
    one = copy.deepcopy(products[ids[0]])
    eligible = next(o for o in one["offers"] if o["in_stock"] and o["retailer"] != "Lensit")
    eligible["checked_at"] = NOW.isoformat()
    eligible["price_nok"], eligible["shipping_nok"] = 123, 999
    one["offers"] = [eligible]
    single = rt.render_guide_page(slug, {ids[0]: one}, NOW)
    assert 'Fra 123 kr uten frakt' in single and '1 butikk med ferske tilbud' in single
    assert '999 kr' not in single


def test_purchase_guide_search_intent_and_same_pack_price_link():
    from unittest.mock import patch

    slug = "hvordan-kjope-kontaktlinser-pa-nett"
    guide = rt.GUIDE_CONTENT[slug]
    title = "Bestille linser på nett – Slik går du frem | Kontaktlinser.no"
    description = "Skal du bestille kontaktlinser på nett? Finn riktig produkt og pakning, sammenlign varepriser uten frakt og fullfør kjøpet hos nettbutikken du velger."
    step = '  <li><a href="/billige-linser-pa-nett/">Sammenlign varepriser uten frakt</a> for samme produkt og pakning hos norske nettbutikker. Sjekk frakt og totalbeløp før du bestiller.</li>'
    old_step = '  <li>Sammenlign totalpris hos norske forhandlere</li>'
    assert len(title) <= 70 and len(description) <= 155
    assert guide["seo_title"] == title and guide["seo_description"] == description
    assert guide["body_html"].count(step) == 1
    rendered = rt.render_guide_page(slug)
    assert f"<title>{rt.escape(title)}</title>" in rendered
    assert f'<meta name="description" content="{rt.escape(description)}">' in rendered
    assert f'<meta property="og:title" content="{rt.escape(title)}">' in rendered
    assert f'<meta property="og:description" content="{rt.escape(description)}">' in rendered
    assert '<h1>Hvordan kjøpe kontaktlinser på nett</h1>' in rendered
    assert f'<link rel="canonical" href="{rt.BASE_URL}/guide/{slug}/">' in rendered
    assert '<a href="/kontaktlinser/biofinity/biofinity-6-pack/">Biofinity</a>' in rendered
    assert rendered.count(step) == 1
    # Preserve article/FAQ schema, byline, all existing other text and links; no price promises.
    baseline_values = {"seo_title": None, "seo_description": None,
                       "body_html": guide["body_html"].replace(step, old_step, 1)}
    with patch.dict(guide, baseline_values):
        baseline = rt.render_guide_page(slug)
    old_title = "Hvordan kjøpe kontaktlinser på nett | Kontaktlinser.no"
    old_description = guide["description"]
    normalized = rendered.replace(f"<title>{rt.escape(title)}</title>", f"<title>{rt.escape(old_title)}</title>", 1)
    normalized = normalized.replace(f'<meta name="description" content="{rt.escape(description)}">', f'<meta name="description" content="{rt.escape(old_description)}">', 1)
    normalized = normalized.replace(f'<meta property="og:title" content="{rt.escape(title)}">', f'<meta property="og:title" content="{rt.escape(old_title)}">', 1)
    normalized = normalized.replace(f'<meta property="og:description" content="{rt.escape(description)}">', f'<meta property="og:description" content="{rt.escape(old_description)}">', 1)
    assert normalized.replace(step, old_step, 1) == baseline
    other = rt.GUIDE_CONTENT["vedlikehold-av-kontaktlinser"]
    assert "seo_title" not in other and "seo_description" not in other
    other_html = rt.render_guide_page("vedlikehold-av-kontaktlinser")
    assert f'<meta name="description" content="{rt.escape(other["description"])}">' in other_html


def test_daily_category_intent_and_contextual_guide_link():
    from unittest.mock import patch

    category_slug = "dagslinser"
    category = CATALOG["categories"][category_slug]
    products = [p for p in LENSES if p["category_slug"] == category_slug
                and p["id"] not in gp.PRODUCT_ALIASES]
    assert set(rt._CATEGORY_SEO_INTENT) == {category_slug, "fargede-linser"}
    title, description = rt._CATEGORY_SEO_INTENT[category_slug]
    assert title == "Dagslinser (endagslinser) – Sammenlign priser"
    assert description == "Sammenlign priser på dagslinser (endagslinser) fra norske nettbutikker. Finn din linse og pakningsstørrelse, og se tilgjengelige varepriser uten frakt."
    assert len(title) <= 70 and len(description) <= 155
    html = rt.render_category_page(category_slug, category, products, NOW)
    assert f"<title>{rt.escape(title)}</title>" in html
    assert f'<meta name="description" content="{rt.escape(description)}">' in html
    assert f'<meta property="og:title" content="{rt.escape(title)}">' in html
    assert f'<meta property="og:description" content="{rt.escape(description)}">' in html
    assert f'<h1>Dagslinser</h1>\n      <p>{rt.escape(description)}</p>' in html
    assert f'<link rel="canonical" href="{rt.BASE_URL}/kontaktlinser/dagslinser/">' in html
    # All øvrig kategori-HTML, inkludert produktkort, priser, lenker og schema, må være identisk.
    def without_intent_fields(markup):
        head, body = markup.split("</head>", 1)
        head = re.sub(r'<title>[^<]*</title>', '', head, count=1)
        head = re.sub(r'<meta name="description" content="[^"]*">', '', head, count=1)
        head = re.sub(r'<meta property="og:(?:title|description)" content="[^"]*">', '', head)
        body = re.sub(r'(<h1>Dagslinser</h1>\s*)<p>[^<]*</p>', r'\1', body, count=1)
        return head + "</head>" + body

    with patch.dict(rt._CATEGORY_SEO_INTENT, clear=True):
        baseline = rt.render_category_page(category_slug, category, products, NOW)
    assert without_intent_fields(html) == without_intent_fields(baseline)
    # Ingen beløp, tall eller tilbud påstås ved tom kategori.
    empty = rt.render_category_page(category_slug, category, [], NOW)
    assert f'<meta name="description" content="{rt.escape(description)}">' in empty
    assert 'class="product-tile" data-brand=' not in empty

    slug = "manedslinser-vs-dagslinser"
    guide = rt.GUIDE_CONTENT[slug]
    link = 'Du kan også <a href="/kontaktlinser/dagslinser/">sammenligne priser på dagslinser</a> i hele utvalget.'
    assert guide["body_html"].count(link) == 1
    article = rt.render_guide_page(slug)
    assert article.count(link) == 1
    assert '<a href="/kontaktlinser/soflens/soflens-daily-disposable-30-pack/">SofLens Daily Disposable</a>' in article
    assert f'<link rel="canonical" href="{rt.BASE_URL}/guide/{slug}/">' in article
    # Navigasjonslenke, ingen endring av artikkelmetadata, helsefakta eller datoer.
    assert f'"dateModified": "{guide["updated"]}"' in article
    with patch.dict(guide, {"body_html": guide["body_html"].replace("\n" + link, "")}):
        before = rt.render_guide_page(slug)
    assert article.replace("\n" + link, "") == before


def test_solution_category_intent_links_to_existing_guide():
    from unittest.mock import patch

    slug = "linsevaeske"
    cat = rt.SOLUTION_CATEGORIES[slug]
    products = [p for p in CATALOG["products"] if p.get("solution_category") == slug]
    title = "Billig linsevæske på nett – Sammenlign priser | Kontaktlinser.no"
    description = "Sammenlign priser på linsevæsker og reisepakker fra norske nettbutikker. Se varepriser uten frakt og pris per 100 ml på produktsidene der det er relevant."
    guide_link = '\n      <p>Les også: <a href="/guide/vedlikehold-av-kontaktlinser/">Vedlikehold av kontaktlinser</a>.</p>'
    assert len(title) <= 70 and len(description) <= 155
    assert cat["intro"] == cat["meta_description"] == description
    markup = rt.render_solution_category_page(slug, products, NOW)
    assert f"<title>{rt.escape(title)}</title>" in markup
    assert f'<meta name="description" content="{rt.escape(description)}">' in markup
    assert f'<meta property="og:title" content="{rt.escape(title)}">' in markup
    assert f'<meta property="og:description" content="{rt.escape(description)}">' in markup
    assert f'<h1>Linsevæske</h1>\n      <p>{rt.escape(description)}</p>{guide_link}' in markup
    assert f'<link rel="canonical" href="{rt.BASE_URL}/{slug}/">' in markup
    assert markup.count(guide_link) == 1
    guide = rt.render_guide_page("vedlikehold-av-kontaktlinser")
    assert '<a href="/linsevaeske/">sammenligne priser på linsevæsken du bruker</a>' in guide
    # Priser, kort, identiteter, schema, ordinær navigasjon og øvrig HTML
    # må være identiske bortsett fra de uttrykkelig avgrensede feltene.
    old_fields = {
        "label": "Linsevæske",
        "title_label": "Billig linsevæske",
        "meta_description": "Sammenlign priser på linsevæske og reisepakker hos norske nettbutikker. Se pris per 100 ml, med eller uten frakt.",
        "intro": "Sammenlign priser på linsevæske og reisepakker hos norske nettbutikker. Vi viser pris per 100 ml der det er relevant, slik at store og små flasker er sammenlignbare.",
    }
    with patch.dict(cat, old_fields, clear=True):
        baseline = rt.render_solution_category_page(slug, products, NOW)

    def strip_intent(html):
        head, body = html.split("</head>", 1)
        head = re.sub(r'<title>[^<]*</title>', '', head, count=1)
        head = re.sub(r'<meta name="description" content="[^"]*">', '', head, count=1)
        head = re.sub(r'<meta property="og:(?:title|description)" content="[^"]*">', '', head)
        body = re.sub(r'(<h1>Linsevæske</h1>\s*)<p>[^<]*</p>', r'\1', body, count=1)
        return head + "</head>" + body.replace(guide_link, "")

    assert strip_intent(markup) == strip_intent(baseline)
    empty = rt.render_solution_category_page(slug, [], NOW)
    assert f'<meta name="description" content="{rt.escape(description)}">' in empty
    assert 'class="product-tile">' not in empty
    assert set(k for k, val in rt.SOLUTION_CATEGORIES.items() if val.get("related_guide")) == {slug}
    for other in ("tilbehor", "oyedraper"):
        assert guide_link not in rt.render_solution_category_page(other, [], NOW)


def test_gsc_pilot_metadata_no_history_or_unqualified_price():
    p = next(p for p in LENSES if (p["brand_slug"], p["slug"]) in rt._GSC_PRODUCT_SEO_PILOT)
    empty = copy.deepcopy(p)
    empty["offers"] = []
    html = render(empty)
    title, description = rt._gsc_product_seo_metadata(p["name"], [])
    assert f'<meta name="description" content="{rt.escape(description)}">' in html
    assert "Ingen ferske priser" in description and " kr" not in description
    # Langt butikknavn må ikke føre til avkortet pris eller fraktforbehold.
    _, long_description = rt._gsc_product_seo_metadata(p["name"], [{"price_nok": 299, "retailer": "X" * 200}])
    assert rt._fmt_kr(299) + " uten frakt" in long_description and "X" * 200 not in long_description


def test_product_without_qualified_offers_keeps_visible_breadcrumb_in_schema():
    product = next(p for p in LENSES if p["slug"] == "dailies-total1-90-pack")
    canonical = rt.BASE_URL + "/kontaktlinser/dailies/dailies-total1-90-pack/"
    priced_html = render(product)
    for offers in ([], [{**o, "in_stock": False} for o in product["offers"]]):
        html = render({**product, "offers": offers})
        nodes = [
            node for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.DOTALL)
            for data in [json.loads(block)] for node in data.get("@graph", [data])
        ]
        crumbs, = [n for n in nodes if n.get("@type") == "BreadcrumbList"]
        items = crumbs["itemListElement"]
        assert [i["name"] for i in items] == ["Hjem", "Dagslinser", "Dailies", product["name"]]
        assert [i["position"] for i in items] == [1, 2, 3, 4]
        assert items[-1]["item"] == canonical
        assert f'<link rel="canonical" href="{canonical}">' in html
        assert not any(n.get("@type") == "Product" or "offers" in n for n in nodes)
    assert '"@type": "Product"' in priced_html


def test_solution_unit_price_uses_verified_total_pack_amount():
    for pid, price, unit_text in (
        ("drop-it-20x5ml", 52, "52 kr per 100 ml"),
        ("blephagel-30g", 159, "530 kr per 100 g"),
    ):
        product = next(p for p in CATALOG["products"] if p["id"] == pid)
        offer = {**product["offers"][0], "price_nok": price, "shipping_nok": 59,
                 "checked_at": NOW.isoformat(), "in_stock": True}
        html = rt.render_solution_product_page({**product, "offers": [offer]}, NOW)
        assert f'{unit_text}, ved laveste pris (uten frakt)' in html
        assert f'Det tilsvarer {unit_text} uten frakt.' in html
        no_stock = rt.render_solution_product_page({**product, "offers": []}, NOW)
        assert 'class="price-per-unit"' not in no_stock

    mixed_pack = next(p for p in CATALOG["products"] if p["id"] == "blephasol-duo-100ml-100pads")
    assert 'class="price-per-unit"' not in rt.render_solution_product_page(mixed_pack, NOW)


def test_product_schema_keeps_literal_ampersand_in_visible_product_name():
    slugs = {"air-optix-night-day-aqua-6-pack", "swati-lens-case-tweezers"}
    for product in (p for p in CATALOG["products"] if p["slug"] in slugs):
        if "category_slug" in product:
            html = render(product)
        else:
            html = rt.render_solution_product_page(product, NOW)
        nodes = [
            node for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.DOTALL)
            for data in [json.loads(block)] for node in data.get("@graph", [data])
        ]
        schema, = [node for node in nodes if node.get("@type") == "Product"]
        assert schema["name"] == product["name"] and "&" in schema["name"]
        assert f'<h1>{rt.escape(product["name"])}</h1>' in html
        slugs.remove(product["slug"])
    assert not slugs



 
def test_colored_category_intent_uses_synonym_without_new_product_claims():
    from unittest.mock import patch

    slug = "fargede-linser"
    category = CATALOG["categories"][slug]
    products = [p for p in LENSES if p["category_slug"] == slug
                and p["id"] not in gp.PRODUCT_ALIASES]
    title, description = rt._CATEGORY_SEO_INTENT[slug]
    assert title == "Fargelinser – Sammenlign priser på fargede linser"
    assert description == "Finn fargede linser (fargelinser) i oversikten. Sammenlign varepriser uten frakt hos norske nettbutikker for samme produkt og pakning når tilbud finnes."
    assert len(title) <= 70 and len(description) <= 155
    html = rt.render_category_page(slug, category, products, NOW)
    assert f"<title>{rt.escape(title)}</title>" in html
    assert f'<meta name="description" content="{rt.escape(description)}">' in html
    assert f'<meta property="og:title" content="{rt.escape(title)}">' in html
    assert f'<meta property="og:description" content="{rt.escape(description)}">' in html
    assert f'<h1>Fargede linser</h1>\n      <p>{rt.escape(description)}</p>' in html
    assert f'<link rel="canonical" href="{rt.BASE_URL}/kontaktlinser/{slug}/">' in html

    # Legacy ID/URL is not the package size: preserve the exact existing 10-pack.
    freshlook = next(p for p in products if p["id"] == "freshlook-oneday-30pk")
    assert freshlook["name"] == "FreshLook ONE-DAY 10-pack"
    assert freshlook["slug"] == "freshlook-oneday-30-pack"
    assert "10 linser" in dict(freshlook["specs"])["Pakningsstørrelse"]
    assert "/kontaktlinser/freshlook/freshlook-oneday-30-pack/" in html
    assert "FreshLook ONE-DAY 10-pack" in html

    # Only the four head fields and intro may differ, including when there
    # are no qualifying offers. No changes to cards, price/filter/sort,
    # canonical, existing health facts, structured data or link semantics.
    def without_intent(markup):
        head, body = markup.split("</head>", 1)
        head = re.sub(r'<title>[^<]*</title>', '', head, count=1)
        head = re.sub(r'<meta name="description" content="[^"]*">', '', head, count=1)
        head = re.sub(r'<meta property="og:(?:title|description)" content="[^"]*">', '', head)
        body = re.sub(r'(<h1>Fargede linser</h1>\s*)<p>[^<]*</p>', r'\1', body, count=1)
        return head + "</head>" + body

    legacy_map = {k: v for k, v in rt._CATEGORY_SEO_INTENT.items() if k != slug}
    no_offers = [dict(p, offers=[]) for p in products]
    for subset in (products, no_offers, []):
        actual = rt.render_category_page(slug, category, subset, NOW)
        with patch.dict(rt._CATEGORY_SEO_INTENT, legacy_map, clear=True):
            baseline = rt.render_category_page(slug, category, subset, NOW)
        assert without_intent(actual) == without_intent(baseline)
        assert f'<meta name="description" content="{rt.escape(description)}">' in actual
        assert "alltid billigste tilgjengelige tilbud" not in actual
        if not subset:
            assert 'class="product-tile" data-brand=' not in actual
        elif subset is no_offers:
            assert 'class="product-tile-price-number"' not in actual

    for other in ("dagslinser", "manedslinser"):
        other_products = [p for p in LENSES if p["category_slug"] == other
                          and p["id"] not in gp.PRODUCT_ALIASES]
        other_html = rt.render_category_page(other, CATALOG["categories"][other], other_products, NOW)
        with patch.dict(rt._CATEGORY_SEO_INTENT, legacy_map, clear=True):
            assert rt.render_category_page(other, CATALOG["categories"][other], other_products, NOW) == other_html


def test_monthly_category_intent_preserves_interval_and_pack_price_contract():
    from unittest.mock import patch

    slug = "manedslinser"
    category = CATALOG["categories"][slug]
    products = [p for p in LENSES if p["category_slug"] == slug
                and p["id"] not in gp.PRODUCT_ALIASES]
    assert products and rt._GSC_MONTHLY_CATEGORY_INTENT == {slug}
    mixed = "Sammenlign varepriser uten frakt på månedslinser og linser med kortere bytteintervall, for samme produkt og pakning når tilbud finnes."
    pure = "Sammenlign varepriser uten frakt på månedslinser for samme produkt og pakning når tilbud finnes."
    fallback = "Sammenlign varepriser uten frakt for samme produkt og pakning når tilbud finnes."
    empty = "Ingen produkter i oversikten akkurat nå."
    title = "Billige månedslinser – Sammenlign priser | Kontaktlinser.no"

    def render_monthly(items):
        return rt.render_category_page(slug, category, items, NOW)

    def normalize(markup):
        head, body = markup.split("</head>", 1)
        head = re.sub(r'<meta name="description" content="[^"]*">', '', head, count=1)
        head = re.sub(r'<meta property="og:description" content="[^"]*">', '', head, count=1)
        body = re.sub(r'(<h1>Månedslinser</h1>\s*)<p>[^<]*</p>', r'\1<INTRO>', body, count=1)
        return head + "</head>" + body

    pure_products = [p for p in products if spec(p, "Brukstid") == "Månedslinse"]
    assert 0 < len(pure_products) < len(products)
    short_only = [p for p in products if spec(p, "Brukstid") in ("14-dagerslinse", "Ukelinse (7 dager)")]
    assert short_only
    unknown = copy.deepcopy(pure_products[0])
    unknown["specs"] = [[k, val] for k, val in unknown["specs"] if k != "Brukstid"]
    no_offers = [dict(p, offers=[]) for p in products]
    for items, desc in ((products, mixed), (no_offers, mixed), (pure_products, pure),
                        (short_only, fallback), ([unknown], fallback), ([], empty)):
        actual = render_monthly(items)
        with patch.object(rt, "_GSC_MONTHLY_CATEGORY_INTENT", frozenset()):
            baseline = render_monthly(items)
        assert len(desc) <= 155
        assert f"<title>{rt.escape(title)}</title>" in actual
        assert f'<meta property="og:title" content="{rt.escape(title)}">' in actual
        assert f'<meta name="description" content="{rt.escape(desc)}">' in actual
        assert f'<meta property="og:description" content="{rt.escape(desc)}">' in actual
        assert f'<h1>Månedslinser</h1>\n      <p>{rt.escape(desc)}</p>' in actual
        assert f'<link rel="canonical" href="{rt.BASE_URL}/kontaktlinser/{slug}/">' in actual
        assert normalize(actual) == normalize(baseline)
        if items is products:
            assert 'data-replacement="fortnightly"' in actual
            assert 'data-replacement="weekly"' in actual
            assert 'data-replacement="monthly"' in actual
            assert "Bruk filteret «Bytteintervall» for å avgrense utvalget." in actual
        if items is no_offers:
            assert 'class="product-tile-price-number"' not in actual

    for other in ("dagslinser", "fargede-linser"):
        other_products = [p for p in LENSES if p["category_slug"] == other
                          and p["id"] not in gp.PRODUCT_ALIASES]
        actual = rt.render_category_page(other, CATALOG["categories"][other], other_products, NOW)
        with patch.object(rt, "_GSC_MONTHLY_CATEGORY_INTENT", frozenset()):
            assert rt.render_category_page(other, CATALOG["categories"][other], other_products, NOW) == actual


def test_acuvue_brand_intent_precise_pack_price_and_safe_fallback():
    from unittest.mock import patch

    slug = "acuvue"
    products = [p for p in LENSES if p["brand_slug"] == slug and p["id"] not in gp.PRODUCT_ALIASES]
    assert products and rt._GSC_ACUVUE_BRAND_INTENT == {slug}
    title = "Acuvue linser – Sammenlign priser | Kontaktlinser.no"
    description = "Finn Acuvue-linser i produktoversikten. Sammenlign varepriser uten frakt for samme produkt og pakning hos norske nettbutikker når tilbud finnes."
    empty_description = "Ingen Acuvue-produkter er tilgjengelige i oversikten akkurat nå."
    assert len(title) <= 70 and len(description) <= 155

    def render_brand(items):
        return rt.render_brand_page(slug, products[0]["brand_label"], items,
                                    CATALOG["categories"], FAMILIES, NOW)

    def normalize(markup):
        head, body = markup.split("</head>", 1)
        head = re.sub(r'<title>[^<]*</title>', '', head, count=1)
        head = re.sub(r'<meta name="description" content="[^"]*">', '', head, count=1)
        head = re.sub(r'<meta property="og:(?:title|description)" content="[^"]*">', '', head)
        body = re.sub(r'(<h1>Acuvue</h1>\s*(?:<p class="brand-hero-subtitle">[^<]*</p>\s*)?)<p>[^<]*</p>',
                      r'\1<INTRO>', body, count=1)
        return head + "</head>" + body

    no_offers = [dict(p, offers=[]) for p in products]
    stale = [dict(p, offers=[dict(o, checked_at="2020-01-01T00:00:00+00:00", is_stale=True)
                            for o in p["offers"]]) for p in products]
    for subset in (products, no_offers, stale, []):
        actual = render_brand(subset)
        expected = description if subset else empty_description
        with patch.object(rt, "_GSC_ACUVUE_BRAND_INTENT", frozenset()):
            baseline = render_brand(subset)
        assert normalize(actual) == normalize(baseline)
        assert f"<title>{rt.escape(title)}</title>" in actual
        assert f'<meta name="description" content="{rt.escape(expected)}">' in actual
        assert f'<meta property="og:title" content="{rt.escape(title)}">' in actual
        assert f'<meta property="og:description" content="{rt.escape(expected)}">' in actual
        assert f'<link rel="canonical" href="{rt.BASE_URL}/merke/{slug}/">' in actual
        assert '<h1>Acuvue</h1>' in actual and f'<p>{rt.escape(expected)}</p>' in actual
        assert "alltid billigste tilgjengelige tilbud" not in expected and " kr" not in expected
        if not subset:
            assert 'class="product-tile" data-category=' not in actual
        elif subset is no_offers:
            assert 'class="product-tile-price-number"' not in actual

    for other_slug in ("air-optix", "eyexpert", "everclear"):
        other = [p for p in LENSES if p["brand_slug"] == other_slug and p["id"] not in gp.PRODUCT_ALIASES]
        assert other
        args = (other_slug, other[0]["brand_label"], other, CATALOG["categories"], FAMILIES, NOW)
        unchanged = rt.render_brand_page(*args)
        with patch.object(rt, "_GSC_ACUVUE_BRAND_INTENT", frozenset()):
            assert unchanged == rt.render_brand_page(*args)


def test_biofinity_brand_intent_precise_pack_price_and_safe_fallback():
    from unittest.mock import patch

    slug = "biofinity"
    products = [p for p in LENSES if p["brand_slug"] == slug and p["id"] not in gp.PRODUCT_ALIASES]
    assert products and rt._GSC_BIOFINITY_BRAND_INTENT == {slug}
    title = "Biofinity linser – Sammenlign priser | Kontaktlinser.no"
    description = "Finn Biofinity-linser i produktoversikten. Sammenlign varepriser uten frakt for samme produkt og pakning hos norske nettbutikker når tilbud finnes."
    empty_description = "Ingen Biofinity-produkter er tilgjengelige i oversikten akkurat nå."
    assert len(title) <= 70 and len(description) <= 155

    def render_brand(items):
        return rt.render_brand_page(slug, products[0]["brand_label"], items,
                                    CATALOG["categories"], FAMILIES, NOW)

    def normalize(markup):
        head, body = markup.split("</head>", 1)
        head = re.sub(r'<title>[^<]*</title>', '', head, count=1)
        head = re.sub(r'<meta name="description" content="[^"]*">', '', head, count=1)
        head = re.sub(r'<meta property="og:(?:title|description)" content="[^"]*">', '', head)
        body = re.sub(r'(<h1>Biofinity</h1>\s*(?:<p class="brand-hero-subtitle">[^<]*</p>\s*)?)<p>[^<]*</p>',
                      r'\1<INTRO>', body, count=1)
        return head + "</head>" + body

    no_offers = [dict(p, offers=[]) for p in products]
    stale = [dict(p, offers=[dict(o, checked_at="2020-01-01T00:00:00+00:00", is_stale=True)
                            for o in p["offers"]]) for p in products]
    mixed = [dict(p, offers=[] if p["id"] == "biofinity-6pk" else p["offers"]) for p in products]
    for subset in (products, no_offers, stale, mixed, []):
        actual = render_brand(subset)
        expected = description if subset else empty_description
        with patch.object(rt, "_GSC_BIOFINITY_BRAND_INTENT", frozenset()):
            baseline = render_brand(subset)
        assert normalize(actual) == normalize(baseline)
        assert f"<title>{rt.escape(title)}</title>" in actual
        assert f'<meta name="description" content="{rt.escape(expected)}">' in actual
        assert f'<meta property="og:title" content="{rt.escape(title)}">' in actual
        assert f'<meta property="og:description" content="{rt.escape(expected)}">' in actual
        assert f'<link rel="canonical" href="{rt.BASE_URL}/merke/{slug}/">' in actual
        assert '<h1>Biofinity</h1>' in actual and f'<p>{rt.escape(expected)}</p>' in actual
        assert "alltid billigste tilgjengelige tilbud" not in expected and " kr" not in expected
        if not subset:
            assert 'class="product-tile" data-category=' not in actual
        elif subset is no_offers:
            assert 'class="product-tile-price-number"' not in actual
        elif subset is mixed:
            # A missing pack offer does not become a promise of price or availability.
            card = re.search(r'<a class="product-tile-name-link" href="/kontaktlinser/biofinity/biofinity-6-pack/".*?<a class="product-tile-cta"[^>]*>[^<]*</a>\s*</div>', actual, re.S)
            assert card and "Ingen tilbud tilgjengelig" in card[0]
            assert 'class="product-tile-price-number"' not in card[0]

    for other_slug in ("acuvue", "air-optix", "eyexpert", "everclear"):
        other = [p for p in LENSES if p["brand_slug"] == other_slug and p["id"] not in gp.PRODUCT_ALIASES]
        assert other
        args = (other_slug, other[0]["brand_label"], other, CATALOG["categories"], FAMILIES, NOW)
        unchanged = rt.render_brand_page(*args)
        with patch.object(rt, "_GSC_BIOFINITY_BRAND_INTENT", frozenset()):
            assert unchanged == rt.render_brand_page(*args)


def test_proclear_brand_intent_precise_pack_price_and_safe_fallback():
    from unittest.mock import patch

    slug = "proclear"
    products = [p for p in LENSES if p["brand_slug"] == slug and p["id"] not in gp.PRODUCT_ALIASES]
    assert products and rt._GSC_PROCLEAR_BRAND_INTENT == {slug}
    title = "Proclear linser – Sammenlign priser | Kontaktlinser.no"
    description = "Finn Proclear-linser i produktoversikten. Sammenlign varepriser uten frakt for samme produkt og pakning hos norske nettbutikker når tilbud finnes."
    empty_description = "Ingen Proclear-produkter er tilgjengelige i oversikten akkurat nå."
    assert len(title) <= 70 and len(description) <= 155

    def render_brand(items):
        return rt.render_brand_page(slug, products[0]["brand_label"], items,
                                    CATALOG["categories"], FAMILIES, NOW)

    def normalize(markup):
        head, body = markup.split("</head>", 1)
        head = re.sub(r'<title>[^<]*</title>', '', head, count=1)
        head = re.sub(r'<meta name="description" content="[^"]*">', '', head, count=1)
        head = re.sub(r'<meta property="og:(?:title|description)" content="[^"]*">', '', head)
        body = re.sub(r'(<h1>Proclear</h1>\s*(?:<p class="brand-hero-subtitle">[^<]*</p>\s*)?)<p>[^<]*</p>',
                      r'\1<INTRO>', body, count=1)
        return head + "</head>" + body

    no_offers = [dict(p, offers=[]) for p in products]
    stale = [dict(p, offers=[dict(o, checked_at="2020-01-01T00:00:00+00:00", is_stale=True)
                            for o in p["offers"]]) for p in products]
    mixed = [dict(p, offers=[] if p["id"] == "proclear-sphere-6pk" else p["offers"]) for p in products]
    for subset in (products, no_offers, stale, mixed, []):
        actual = render_brand(subset)
        expected = description if subset else empty_description
        with patch.object(rt, "_GSC_PROCLEAR_BRAND_INTENT", frozenset()):
            baseline = render_brand(subset)
        assert normalize(actual) == normalize(baseline)
        assert f"<title>{rt.escape(title)}</title>" in actual
        assert f'<meta name="description" content="{rt.escape(expected)}">' in actual
        assert f'<meta property="og:title" content="{rt.escape(title)}">' in actual
        assert f'<meta property="og:description" content="{rt.escape(expected)}">' in actual
        assert f'<link rel="canonical" href="{rt.BASE_URL}/merke/{slug}/">' in actual
        assert '<h1>Proclear</h1>' in actual and f'<p>{rt.escape(expected)}</p>' in actual
        assert "alltid billigste tilgjengelige tilbud" not in expected and " kr" not in expected
        if not subset:
            assert 'class="product-tile" data-category=' not in actual
        elif subset is no_offers:
            assert 'class="product-tile-price-number"' not in actual
        elif subset is mixed:
            # A missing pack offer does not become a promise of price or availability.
            card = re.search(r'<a class="product-tile-name-link" href="/kontaktlinser/proclear/proclear-sphere-6-pack/".*?<a class="product-tile-cta"[^>]*>[^<]*</a>\s*</div>', actual, re.S)
            assert card and "Ingen tilbud tilgjengelig" in card[0]
            assert 'class="product-tile-price-number"' not in card[0]

    for other_slug in ("acuvue", "biofinity", "air-optix", "eyexpert", "everclear"):
        other = [p for p in LENSES if p["brand_slug"] == other_slug and p["id"] not in gp.PRODUCT_ALIASES]
        assert other
        args = (other_slug, other[0]["brand_label"], other, CATALOG["categories"], FAMILIES, NOW)
        unchanged = rt.render_brand_page(*args)
        with patch.object(rt, "_GSC_PROCLEAR_BRAND_INTENT", frozenset()):
            assert unchanged == rt.render_brand_page(*args)


def test_clearlii_brand_intent_precise_pack_price_and_safe_fallback():
    from unittest.mock import patch

    slug = "clearlii"
    products = [p for p in LENSES if p["brand_slug"] == slug and p["id"] not in gp.PRODUCT_ALIASES]
    assert products and rt._GSC_CLEARLII_BRAND_INTENT == {slug}
    identities = {(p["id"], p["slug"], p["name"]) for p in products}
    assert {
        ("clearlii-daily-30pk", "clearlii-daily-30-pack", "Clearlii Daily 30-pack"),
        ("clearlii-daily-90pk", "clearlii-daily-90-pack", "Clearlii Daily 90-pack"),
        ("clearlii-monthly-6pk", "clearlii-hydrogel-manedslinser-6-pack", "Clearlii Hydrogel Månedslinser 6-pack"),
        ("clearlii-vitamin-30pk", "clearlii-vitamin-30-pack", "Clearlii Vitamin 30-pack"),
    } <= identities
    title = "Clearlii linser – Sammenlign priser | Kontaktlinser.no"
    description = "Se Clearlii-linser og pakningsstørrelser. Sammenlign varepriser uten frakt hos norske nettbutikker for samme produkt og pakning når tilbud finnes."
    empty_description = "Ingen Clearlii-produkter er tilgjengelige i oversikten akkurat nå."
    assert len(title) <= 70 and len(description) <= 155

    def render_brand(items):
        return rt.render_brand_page(slug, products[0]["brand_label"], items,
                                    CATALOG["categories"], FAMILIES, NOW)

    def normalize(markup):
        head, body = markup.split("</head>", 1)
        head = re.sub(r'<title>[^<]*</title>', '', head, count=1)
        head = re.sub(r'<meta name="description" content="[^"]*">', '', head, count=1)
        head = re.sub(r'<meta property="og:(?:title|description)" content="[^"]*">', '', head)
        body = re.sub(r'(<h1>Clearlii</h1>\s*(?:<p class="brand-hero-subtitle">[^<]*</p>\s*)?)<p>[^<]*</p>',
                      r'\1<INTRO>', body, count=1)
        return head + "</head>" + body

    no_offers = [dict(p, offers=[]) for p in products]
    stale = [dict(p, offers=[dict(o, checked_at="2020-01-01T00:00:00+00:00", is_stale=True)
                            for o in p["offers"]]) for p in products]
    mixed = [dict(p, offers=[] if p["id"] == "clearlii-daily-30pk" else p["offers"]) for p in products]
    for subset in (products, no_offers, stale, mixed, []):
        actual = render_brand(subset)
        expected = description if subset else empty_description
        with patch.object(rt, "_GSC_CLEARLII_BRAND_INTENT", frozenset()):
            baseline = render_brand(subset)
        assert normalize(actual) == normalize(baseline)
        assert f"<title>{rt.escape(title)}</title>" in actual
        assert f'<meta name="description" content="{rt.escape(expected)}">' in actual
        assert f'<meta property="og:title" content="{rt.escape(title)}">' in actual
        assert f'<meta property="og:description" content="{rt.escape(expected)}">' in actual
        assert f'<link rel="canonical" href="{rt.BASE_URL}/merke/{slug}/">' in actual
        assert '<h1>Clearlii</h1>' in actual and f'<p>{rt.escape(expected)}</p>' in actual
        assert "alltid billigste tilgjengelige tilbud" not in expected and " kr" not in expected
        if not subset:
            assert 'class="product-tile" data-category=' not in actual
        elif subset is no_offers or subset is stale:
            assert 'class="product-tile-price-number"' not in actual
        elif subset is mixed:
            # A missing pack offer does not become a promise of price or availability.
            card = re.search(r'<a class="product-tile-name-link" href="/kontaktlinser/clearlii/clearlii-daily-30-pack/".*?<a class="product-tile-cta"[^>]*>[^<]*</a>\s*</div>', actual, re.S)
            assert card and "Ingen tilbud tilgjengelig" in card[0]
            assert 'class="product-tile-price-number"' not in card[0]

    for other_slug in ("acuvue", "biofinity", "air-optix", "eyexpert", "everclear", "proclear"):
        other = [p for p in LENSES if p["brand_slug"] == other_slug and p["id"] not in gp.PRODUCT_ALIASES]
        assert other
        args = (other_slug, other[0]["brand_label"], other, CATALOG["categories"], FAMILIES, NOW)
        unchanged = rt.render_brand_page(*args)
        with patch.object(rt, "_GSC_CLEARLII_BRAND_INTENT", frozenset()):
            assert unchanged == rt.render_brand_page(*args)


def test_biotrue_brand_intent_precise_pack_price_and_safe_fallback():
    from unittest.mock import patch

    slug = "biotrue"
    products = [p for p in LENSES if p["brand_slug"] == slug and p["id"] not in gp.PRODUCT_ALIASES]
    assert products and rt._GSC_BIOTRUE_BRAND_INTENT == {slug}
    identities = {(p["id"], p["slug"], p["name"]) for p in products}
    assert {
        ("biotrue-oneday-30pk", "biotrue-oneday-30-pack", "Biotrue ONEday 30-pack"),
        ("biotrue-oneday-astigmatism-30pk", "biotrue-oneday-for-astigmatism-30-pack", "Biotrue ONEday for Astigmatism 30-pack"),
        ("biotrue-oneday-presbyopia-30pk", "biotrue-oneday-for-presbyopia-30-pack", "Biotrue ONEday for Presbyopia 30-pack"),
        ("biotrue-oneday-90pk", "biotrue-oneday-90-pack", "Biotrue ONEday 90-pack"),
        ("biotrue-oneday-presbyopia-90pk", "biotrue-oneday-for-presbyopia-90-pack", "Biotrue ONEday for Presbyopia 90-pack"),
    } <= identities
    assert all(p["brand_slug"] == "biotrue" for p in products)
    title = "Biotrue linser – Sammenlign priser | Kontaktlinser.no"
    description = "Se Biotrue ONEday-linser og pakningsstørrelser. Sammenlign varepriser uten frakt for samme produkt og pakning hos norske nettbutikker når tilbud finnes."
    empty_description = "Ingen Biotrue-produkter er tilgjengelige i oversikten akkurat nå."
    assert len(title) <= 70 and len(description) <= 155

    def render_brand(items):
        return rt.render_brand_page(slug, products[0]["brand_label"], items,
                                    CATALOG["categories"], FAMILIES, NOW)

    def normalize(markup):
        head, body = markup.split("</head>", 1)
        head = re.sub(r'<title>[^<]*</title>', '', head, count=1)
        head = re.sub(r'<meta name="description" content="[^"]*">', '', head, count=1)
        head = re.sub(r'<meta property="og:(?:title|description)" content="[^"]*">', '', head)
        body = re.sub(r'(<h1>Biotrue</h1>\s*(?:<p class="brand-hero-subtitle">[^<]*</p>\s*)?)<p>[^<]*</p>',
                      r'\1<INTRO>', body, count=1)
        return head + "</head>" + body

    no_offers = [dict(p, offers=[]) for p in products]
    stale = [dict(p, offers=[dict(o, checked_at="2020-01-01T00:00:00+00:00", is_stale=True)
                            for o in p["offers"]]) for p in products]
    mixed = [dict(p, offers=[] if p["id"] == "biotrue-oneday-30pk" else p["offers"]) for p in products]
    for subset in (products, no_offers, stale, mixed, []):
        actual = render_brand(subset)
        expected = description if subset else empty_description
        with patch.object(rt, "_GSC_BIOTRUE_BRAND_INTENT", frozenset()):
            baseline = render_brand(subset)
        assert normalize(actual) == normalize(baseline)
        assert f"<title>{rt.escape(title)}</title>" in actual
        assert f'<meta name="description" content="{rt.escape(expected)}">' in actual
        assert f'<meta property="og:title" content="{rt.escape(title)}">' in actual
        assert f'<meta property="og:description" content="{rt.escape(expected)}">' in actual
        assert f'<link rel="canonical" href="{rt.BASE_URL}/merke/{slug}/">' in actual
        assert '<h1>Biotrue</h1>' in actual and f'<p>{rt.escape(expected)}</p>' in actual
        assert "alltid billigste tilgjengelige tilbud" not in expected and " kr" not in expected
        assert not re.search(r'class="product-tile-name-link" href="/linsevaeske/biotrue-solution/', actual)
        if subset == products:
            assert 'class="brand-serie-card" href="/serie/biotrue-oneday/"' in actual
        if not subset:
            assert 'class="product-tile" data-category=' not in actual
        elif subset is no_offers or subset is stale:
            assert 'class="product-tile-price-number"' not in actual
        elif subset is mixed:
            # A missing pack offer does not become a promise of price or availability.
            card = re.search(r'<a class="product-tile-name-link" href="/kontaktlinser/biotrue/biotrue-oneday-30-pack/".*?<a class="product-tile-cta"[^>]*>[^<]*</a>\s*</div>', actual, re.S)
            assert card and "Ingen tilbud tilgjengelig" in card[0]
            assert 'class="product-tile-price-number"' not in card[0]

    # Test the name-based fallback using a copied fixture only, never a published product.
    non_oneday = [dict(products[0], name="Biotrue test fixture")]
    fallback = render_brand(non_oneday)
    assert '<meta name="description" content="Se Biotrue-linser og pakningsstørrelser. Sammenlign varepriser uten frakt for samme produkt og pakning hos norske nettbutikker når tilbud finnes.">' in fallback
    assert '<p>Se Biotrue-linser og pakningsstørrelser. Sammenlign varepriser uten frakt for samme produkt og pakning hos norske nettbutikker når tilbud finnes.</p>' in fallback

    for other_slug in ("acuvue", "biofinity", "air-optix", "eyexpert", "everclear", "proclear", "clearlii"):
        other = [p for p in LENSES if p["brand_slug"] == other_slug and p["id"] not in gp.PRODUCT_ALIASES]
        assert other
        args = (other_slug, other[0]["brand_label"], other, CATALOG["categories"], FAMILIES, NOW)
        unchanged = rt.render_brand_page(*args)
        with patch.object(rt, "_GSC_BIOTRUE_BRAND_INTENT", frozenset()):
            assert unchanged == rt.render_brand_page(*args)



def test_eyeq_brand_intent_prices_belong_to_existing_catalog_links():
    from unittest.mock import patch

    all_labels = json.loads((ROOT / "private_labels.json").read_text(encoding="utf-8"))["labels"]
    labels = [label for label in all_labels if label["chain"] == "Synsam"]
    assert labels and len({label["slug"] for label in labels}) == len(labels)
    assert all(label["real_product_id"] in BY_ID for label in labels)
    assert rt._GSC_EYEQ_BRAND_INTENT == {"eyeq"}
    title = "EyeQ linser – Produktoversikt og priser | Kontaktlinser.no"
    description = "Finn EyeQ-navnet ditt og se tilknyttede linser. Sammenlign varepriser uten frakt for den oppgitte pakningen når tilbud finnes."
    intro = "Velg EyeQ-navnet ditt i oversikten. Vareprisene uten frakt gjelder produktene og pakningene som er oppgitt, ikke direkte tilbud på EyeQ-pakninger."
    empty_desc = "Se informasjon om EyeQ og optikerkjedenes egne merkenavn. Ingen produktkoblinger er tilgjengelige akkurat nå."
    empty_intro = "Ingen produktkoblinger er tilgjengelige akkurat nå."
    explainer = '<strong>Hva er EyeQ?</strong> EyeQ-navn vises her med tilknyttet produktnavn og pakningsstørrelse. Sjekk produktnavn og pakningsstørrelse hos nettbutikken før du bestiller. Se <a href="/private-label/">oversikten over optikerkjedenes egne merker</a> for hvilken kjede som står bak.'
    empty_explainer = '<strong>Hva er EyeQ?</strong> Se <a href="/private-label/">oversikten over optikerkjedenes egne merker</a> for hvilken kjede som står bak.'
    assert len(title) <= 70 and len(description) <= 155 and " kr" not in description

    def render_brand(items=labels, products=BY_ID, chain="Synsam"):
        return rt.render_private_label_brand_page(chain, items, products, CATALOG["categories"], NOW)

    def normalize(markup):
        head, body = markup.split("</head>", 1)
        head = re.sub(r'<title>[^<]*</title>', '', head, count=1)
        head = re.sub(r'<meta name="description" content="[^"]*">', '', head, count=1)
        head = re.sub(r'<meta property="og:(?:title|description)" content="[^"]*">', '', head)
        body = re.sub(r'(<h1>EyeQ kontaktlinser</h1>\s*<p class="brand-hero-subtitle">[^<]*</p>\s*)<p>[^<]*</p>',
                      r'\1<INTRO>', body, count=1)
        body = re.sub(r'(<div class="private-label-explainer">\s*)<p>.*?</p>',
                      r'\1<EXPLAINER>', body, count=1, flags=re.S)
        return head + "</head>" + body

    no_offers = {pid: {**p, "offers": []} for pid, p in BY_ID.items()}
    stale = {pid: {**p, "offers": [{**o, "checked_at": "2020-01-01T00:00:00+00:00", "is_stale": True}
                                 for o in p["offers"]]} for pid, p in BY_ID.items()}
    missing_id = labels[0]["real_product_id"]
    mixed = {pid: p if pid != missing_id else {**p, "offers": []} for pid, p in BY_ID.items()}
    missing = {pid: p for pid, p in BY_ID.items() if pid != missing_id}

    for items, products in ((labels, BY_ID), (labels, no_offers), (labels, stale),
                            (labels, mixed), (labels, missing), ([], BY_ID), (labels, {})):
        has_rows = any(label["real_product_id"] in products for label in items)
        actual = render_brand(items, products)
        with patch.object(rt, "_GSC_EYEQ_BRAND_INTENT", frozenset()):
            baseline = render_brand(items, products)
        # Only four head fields and two text paragraphs. All prior links,
        # price/source logic, schema and product guidance must be identical.
        assert normalize(actual) == normalize(baseline)
        expected = description if has_rows else empty_desc
        assert f"<title>{rt.escape(title)}</title>" in actual
        assert f'<meta name="description" content="{rt.escape(expected)}">' in actual
        assert f'<meta property="og:title" content="{rt.escape(title)}">' in actual
        assert f'<meta property="og:description" content="{rt.escape(expected)}">' in actual
        assert '<link rel="canonical" href="https://kontaktlinser.no/merke/eyeq/">' in actual
        assert '<h1>EyeQ kontaktlinser</h1>' in actual
        assert f"<p>{intro if has_rows else empty_intro}</p>" in actual
        assert f"<p>{explainer if has_rows else empty_explainer}</p>" in actual
        if not has_rows:
            assert 'class="product-tile" data-category=' not in actual
        else:
            assert "Vær obs på dette før du bytter:" in actual
        if products is no_offers:
            assert "Ingen tilbud tilgjengelig" in actual
            assert 'class="product-tile-price-number"' not in actual

    markup = render_brand()
    for label in labels:
        p = BY_ID[label["real_product_id"]]
        assert f'/private-label/{label["slug"]}/' in markup
        assert f'/kontaktlinser/{p["brand_slug"]}/{p["slug"]}/' in markup
    # The historically corrected XR mapping is a 3-pack, never a 6-pack.
    xr = next(label for label in labels if label["slug"] == "eyeq-24-xr")
    assert xr["real_product_id"] == "biofinity-xr-3pk"

    for chain in sorted({label["chain"] for label in all_labels} - {"Synsam"}):
        other = [label for label in all_labels if label["chain"] == chain]
        unchanged = render_brand(other, chain=chain)
        with patch.object(rt, "_GSC_EYEQ_BRAND_INTENT", frozenset()):
            assert unchanged == render_brand(other, chain=chain)



def test_hydraluxe_series_intent_preserves_pack_price_schema_and_fallback():
    from unittest.mock import patch

    family = next(f for f in FAMILIES if f["slug"] == "acuvue-oasys-1day-hydraluxe")
    ids = family["member_ids"]
    assert set(ids) == {
        "acuvue-oasys-1day-hydraluxe-30pk", "acuvue-oasys-1day-hydraluxe-90pk",
        "acuvue-oasys-1day-hydraluxe-180pk", "acuvue-oasys-1day-astigmatism-30pk",
        "acuvue-oasys-1day-astigmatism-90pk",
    }
    assert rt._GSC_HYDRALUXE_SERIES_INTENT == {family["slug"]}
    desc = "Acuvue Oasys 1-Day with HydraLuxe (30, 90, 180 linser) og for Astigmatism (30, 90). Sammenlign varepriser uten frakt for samme pakning."
    intro = "I oversikten finner du Acuvue Oasys 1-Day with HydraLuxe i 30-, 90- og 180-pakninger og Acuvue Oasys 1-Day for Astigmatism i 30- og 90-pakninger. Sammenlign varepriser uten frakt for samme produkt og pakning når tilbud finnes."
    fallback_desc = "Se Acuvue Oasys 1-Day with HydraLuxe i produktoversikten. Sammenlign varepriser uten frakt for samme pakning når tilbud finnes."
    fallback_intro = "Se variantene og pakningsstørrelsene som finnes i oversikten. Sammenlign varepriser uten frakt for samme produkt og pakning når tilbud finnes."
    assert len(desc) <= 155 and " kr" not in desc and "multifokal" not in desc

    def members(f):
        return [{"display_name": BY_ID[pid]["name"], "href": href(pid), "product": copy.deepcopy(BY_ID[pid])}
                for pid in f["member_ids"]]

    def markup(items, f=family):
        return rt.render_family_page(f["name"], f["slug"], items, CATALOG["categories"], now=NOW)

    def normalize(html):
        html = re.sub(r'<meta name="description" content="[^"]*">', '<META>', html, count=1)
        html = re.sub(r'<meta property="og:description" content="[^"]*">', '<OG>', html, count=1)
        return re.sub(r'(<div class="serie-hero-content">\s*<div class="kicker">[^<]*</div>\s*<h1>[^<]*</h1>\s*)<p>[^<]*</p>',
                      r'\1<INTRO>', html, count=1)

    full = members(family)
    no_offers = copy.deepcopy(full)
    for m in no_offers:
        m["product"]["offers"] = []
    stale = copy.deepcopy(full)
    for m in stale:
        for offer in m["product"]["offers"]:
            offer["checked_at"] = "2020-01-01T00:00:00+00:00"
            offer["is_stale"] = True
    mixed = copy.deepcopy(full)
    mixed[0]["product"]["offers"] = []
    extra = full + [copy.deepcopy(full[0])]
    for items, complete in ((full, True), (no_offers, True), (stale, True), (mixed, True),
                            (full[:-1], False), (full[:1], False), (extra, False), ([], False)):
        actual = markup(items)
        with patch.object(rt, "_GSC_HYDRALUXE_SERIES_INTENT", frozenset()):
            baseline = markup(items)
        # Only the two description fields and visible intro may differ.
        assert normalize(actual) == normalize(baseline), "unexpected series HTML delta"
        expected_desc = desc if complete else fallback_desc
        expected_intro = intro if complete else fallback_intro
        assert f'<meta name="description" content="{expected_desc}">' in actual
        assert f'<meta property="og:description" content="{expected_desc}">' in actual
        assert f"<p>{expected_intro}</p>" in actual
        assert '<link rel="canonical" href="https://kontaktlinser.no/serie/acuvue-oasys-1day-hydraluxe/">' in actual
        assert '<h1>Acuvue Oasys 1-Day with HydraLuxe-serien</h1>' in actual

    actual = markup(full)
    for pid in ids:
        assert f'href="{href(pid)}"' in actual
    for slug in ("acuvue-oasys-max-1day", "biotrue-oneday"):
        other = next(f for f in FAMILIES if f["slug"] == slug)
        other_items = members(other)
        rendered = markup(other_items, other)
        with patch.object(rt, "_GSC_HYDRALUXE_SERIES_INTENT", frozenset()):
            assert rendered == markup(other_items, other)



def test_biomedics_brand_intent_precise_pack_price_and_safe_fallback():
    from unittest.mock import patch

    slug = "biomedics"
    products = [p for p in LENSES if p["brand_slug"] == slug and p["id"] not in gp.PRODUCT_ALIASES]
    assert rt._GSC_BIOMEDICS_BRAND_INTENT == {slug}
    assert len(products) == 5 and {(p["id"], p["brand_slug"], p["slug"], p["name"]) for p in products} == {
        ("biomedics-55-evolution-6pk", "biomedics", "biomedics-55-evolution-6-pack", "Biomedics 55 Evolution 6-pack"),
        ("biomedics-1day-xtra-30pk", "biomedics", "biomedics-1day-extra-30-pack", "Biomedics 1 day Extra 30-pack"),
        ("biomedics-1day-xtra-90pk", "biomedics", "biomedics-1day-extra-90-pack", "Biomedics 1 day Extra 90-pack"),
        ("biomedics-1day-xtra-toric-30pk", "biomedics", "biomedics-1day-extra-toric-30-pack", "Biomedics 1 day Extra Toric 30-pack"),
        ("biomedics-toric-6pk", "biomedics", "biomedics-toric-6-pack", "Biomedics Toric 6-pack"),
    }
    title = "Biomedics linser – Sammenlign priser | Kontaktlinser.no"
    description = "Se Biomedics 1 day Extra, 1 day Extra Toric, 55 Evolution og Toric. Sammenlign varepriser uten frakt for samme produkt og pakning når tilbud finnes."
    fallback_description = "Se Biomedics-linser og pakningsstørrelser. Sammenlign varepriser uten frakt for samme produkt og pakning når tilbud finnes."
    empty_description = "Ingen Biomedics-produkter er tilgjengelige i oversikten akkurat nå."
    assert len(title) <= 70 and len(description) <= 155

    def render_brand(items):
        return rt.render_brand_page(slug, products[0]["brand_label"], items,
                                    CATALOG["categories"], FAMILIES, NOW)

    def normalize(markup):
        head, body = markup.split("</head>", 1)
        head = re.sub(r'<title>[^<]*</title>', '', head, count=1)
        head = re.sub(r'<meta name="description" content="[^"]*">', '', head, count=1)
        head = re.sub(r'<meta property="og:(?:title|description)" content="[^"]*">', '', head)
        body = re.sub(r'(<h1>Biomedics</h1>\s*(?:<p class="brand-hero-subtitle">[^<]*</p>\s*)?)<p>[^<]*</p>',
                      r'\1<INTRO>', body, count=1)
        return head + "</head>" + body

    no_offers = [dict(p, offers=[]) for p in products]
    stale = [dict(p, offers=[dict(o, checked_at="2020-01-01T00:00:00+00:00", is_stale=True)
                            for o in p["offers"]]) for p in products]
    mixed = [dict(p, offers=[] if p["id"] == "biomedics-1day-xtra-30pk" else p["offers"]) for p in products]
    wrong_name = [dict(products[0], name="Biomedics test fixture")] + products[1:]
    for subset, expected in ((products, description), (no_offers, description), (stale, description),
                             (mixed, description), (products[:-1], fallback_description),
                             (products + [products[0]], fallback_description),
                             (wrong_name, fallback_description), ([], empty_description)):
        actual = render_brand(subset)
        with patch.object(rt, "_GSC_BIOMEDICS_BRAND_INTENT", frozenset()):
            baseline = render_brand(subset)
        # All existing HTML, including card, series, prices, links and schema,
        # remains byte-identical outside title/meta/OG/intro.
        assert normalize(actual) == normalize(baseline)
        assert f"<title>{rt.escape(title)}</title>" in actual
        assert f'<meta name="description" content="{rt.escape(expected)}">' in actual
        assert f'<meta property="og:title" content="{rt.escape(title)}">' in actual
        assert f'<meta property="og:description" content="{rt.escape(expected)}">' in actual
        assert f'<link rel="canonical" href="{rt.BASE_URL}/merke/{slug}/">' in actual
        assert '<h1>Biomedics</h1>' in actual and f'<p>{rt.escape(expected)}</p>' in actual
        assert "alltid billigste tilgjengelige tilbud" not in expected and " kr" not in expected
        if subset is products:
            assert 'class="brand-serie-card" href="/serie/biomedics-1day-xtra/"' in actual
            assert 'class="brand-serie-card" href="/serie/biomedics/"' in actual
            for p in products:
                assert f'href="/kontaktlinser/biomedics/{p["slug"]}/"' in actual
        if not subset:
            assert 'class="product-tile" data-category=' not in actual
        elif subset is no_offers or subset is stale:
            assert 'class="product-tile-price-number"' not in actual
        elif subset is mixed:
            card = re.search(r'<a class="product-tile-name-link" href="/kontaktlinser/biomedics/biomedics-1day-extra-30-pack/".*?<a class="product-tile-cta"[^>]*>[^<]*</a>\s*</div>', actual, re.S)
            assert card and "Ingen tilbud tilgjengelig" in card[0]
            assert 'class="product-tile-price-number"' not in card[0]

    for other_slug in ("acuvue", "biofinity", "biotrue", "air-optix", "eyexpert", "everclear", "proclear", "clearlii"):
        other = [p for p in LENSES if p["brand_slug"] == other_slug and p["id"] not in gp.PRODUCT_ALIASES]
        assert other
        args = (other_slug, other[0]["brand_label"], other, CATALOG["categories"], FAMILIES, NOW)
        unchanged = rt.render_brand_page(*args)
        with patch.object(rt, "_GSC_BIOMEDICS_BRAND_INTENT", frozenset()):
            assert unchanged == rt.render_brand_page(*args)


def main() -> int:
    failed = 0
    for fn in [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]:
        try:
            fn()
            print(f"  ok     {fn.__name__}")
        except AssertionError as error:
            failed += 1
            print(f"  [FEIL] {fn.__name__}: {error}")
        except Exception as error:  # noqa: BLE001
            failed += 1
            print(f"  [KRASJ] {fn.__name__}: {type(error).__name__}: {error}")
    print("\n" + ("alle bestatt" if not failed else f"{failed} feilet"))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
