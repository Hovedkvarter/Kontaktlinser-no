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
    def test_price_history_requires_an_observation_on_the_oslo_date(self):
        from generate_pages import _record_same_day_price

        history = {'p': [{'date': '2026-12-27', 'price': 150, 'store': 'A'}]}
        before = copy.deepcopy(history)
        now = datetime.fromisoformat('2026-12-27T23:30:00+00:00')
        reused = dict(in_stock=True, is_stale=False, price_nok=120, retailer='B',
                      checked_at='2026-12-27T22:59:00+00:00')
        verified = dict(reused, price_nok=150, retailer='A',
                        checked_at='2026-12-27T23:15:00+00:00')
        unavailable = dict(verified, in_stock=False, price_nok=100, retailer='C')
        future = dict(verified, price_nok=50, retailer='D',
                      checked_at='2026-12-27T23:45:00+00:00')
        _record_same_day_price(history, 'p', [reused, unavailable, future], now)
        self.assertEqual(history, before)
        _record_same_day_price(history, 'p', [reused, verified, unavailable, future], now)
        self.assertEqual(history['p'], before['p'] + [
            {'date': '2026-12-28', 'price': 150, 'store': 'A'},
        ])
        saved = copy.deepcopy(history)
        _record_same_day_price(history, 'p', [verified], now)
        self.assertEqual(history, saved)
        _record_same_day_price(history, 'p', [verified], now + timedelta(days=1))
        self.assertEqual(history, saved)

    def test_eye_care_uses_reviewed_local_feed_photos(self):
        for pid in ("cleye-10ml", "euphrasia-pollendraper-10ml"):
            with self.subTest(product=pid):
                product = P[pid]
                self.assertTrue(product["offers"])
                image = f"/static/products/{pid}.jpg"
                self.assertTrue(Path(image.lstrip("/")).is_file())
                self.assertEqual(rt._product_image(product), image)
                self.assertEqual(product["image_source"], "affiliate_feed")
                self.assertTrue(any(o["image_url"] == product["image_source_url"] for o in product["offers"]))
                self.assertNotIn(product["image_source_url"], rt.render_solution_product_page(product, NOW))

    def test_care_documentation_matches_catalogue_and_product_schema(self):
        from bs4 import BeautifulSoup
        meta = {
            p["id"]: p for p in json.loads(Path("solutions_meta.json").read_text())["products"]
        }
        packs = {
            "renu-multipurpose-60ml": "60 ml",
            "renu-multipurpose-240ml": "240 ml",
            "renu-multipurpose-360ml": "360 ml",
            "renu-flight-pack-100ml": "100 ml (1 flaske) og linseetui",
            "biotrue-solution-300ml": "300 ml (1 flaske) og linseetui",
            "biotrue-flight-pack-100ml": "100 ml (1 flaske) og linseetui",
            "optifree-puremoist-90ml": "90 ml",
            "optifree-puremoist-300ml": "300 ml",
            "optifree-express-355ml": "355 ml",
            "optifree-express-120ml": "120 ml",
            "aosept-plus-360ml": "360 ml",
            "easysept-120ml": "120 ml (1 flaske) og spesialetui",
            "easysept-360ml": "360 ml (1 flaske) og spesialetui",
            "oxysept-1step-300ml": "300 ml",
            "solocare-aqua-360ml": "360 ml (1 flaske) og MicroBlock-linseetui",
            "acuvue-revitalens-100ml": "100 ml (1 flaske)",
            "acuvue-revitalens-300ml": "300 ml (1 flaske)",
            "swati-lens-solution-100ml": "100 ml (1 flaske)",
            "systane-ultra-10ml": "10 ml (1 flerdoseflaske)",
            "systane-complete-10ml": "10 ml (1 flerdoseflaske)",
            "systane-hydration-10ml": "10 ml (1 flerdoseflaske)",
            "hylo-care-10ml": "10 ml (1 flerdoseflaske)",
            "hylo-gel-10ml": "10 ml (1 flerdoseflaske)",
            "hylo-fresh-10ml": "10 ml (1 flerdoseflaske)",
            "hylo-comod-10ml": "10 ml (1 flerdoseflaske)",
            "hylo-dual-10ml": "10 ml (1 flerdoseflaske)",
            "hylo-dual-intense-10ml": "10 ml (1 flerdoseflaske)",
            "hylo-night-5g": "5 g (1 tube)",
            "oxyal-trehalos-duo-action-10ml": "10 ml (1 flaske)",
            "oxyal-trehalos-triple-action-10ml": "10 ml (1 flaske)",
            "oxyal-triple-action-10ml": "10 ml (1 flaske)",
            "oxyal-care-gel-10g": "10 g (1 tube)",
            "oxyal-total-care-spray-17ml": "17 ml (1 sprayflaske)",
            "thealoz-duo-10ml": "10 ml (1 flaske)",
            "thealoz-duo-gel-30x04g": "30 endosebeholdere à 0,4 g",
            "evotears-3ml": "3 ml (1 flaske)",
            "evotears-omega-3ml": "3 ml (1 flaske)",
            "tearsagain-10ml": "10 ml (1 flerdoseflaske)",
            "tearsagain-spray-10ml": "10 ml (1 sprayflaske)",
            "tearsagain-sensitive-spray-10ml": "10 ml (1 sprayflaske)",
            "eyz-plus-10ml": "10 ml (1 flaske)",
            "eyz-protect-10ml": "10 ml (1 flaske)",
            "eyz-night-5g": "5 g (1 tube)",
            "eyz-clean-20pk": "20 sterile engangsservietter",
            "artelac-10ml": "10 ml (1 flaske)",
            "viscotears-10ml": "10 g (1 tube)",
            "hyprosan-10ml": "10 ml (1 flaske)",
            "add1-10ml": "10 ml (1 flaske)",
            "bevita-eye-pro-forte-10ml": "10 ml (1 flaske)",
            "posiforlid-eye-spray-15ml": "15 ml (1 sprayflaske)",
            "desodrop-8ml": "8 ml (1 flaske)",
            "cleye-10ml": "10 ml (1 flaske)",
            "euphrasia-pollendraper-10ml": "10 ml (1 flaske)",
            "drop-it-20x5ml": "20 engangspipetter à 5 ml",
            "swati-lens-case-tweezers": "1 linseetui og 1 pinsett",
            "ezy-drop-eye-drop-guide": "1 dråpestøtte med propp",
            "medipearl-oyemaske-1stk": "1 øyemaske",
            "blephacura-70ml": "70 ml (1 flaske)",
            "blephaclean-20stk": "20 våtservietter",
            "blephasol-duo-100ml-100pads": "100 ml rensevæske og 100 bomullspads",
            "blephagel-30g": "30 g (1 tube)",
            "posiforlid-eye-wipes-20stk": "20 individuelt pakkede servietter",
            "posiforlid-oyemaske-1stk": "1 øyemaske",
            "everclear-refresh-250ml": "250 ml (1 flaske)",
            "everclear-refresh-x3-750ml": "3 flasker à 250 ml (750 ml totalt)",
            "clearlii-multipurpose-100ml": "100 ml (1 flaske)",
            "extend-100ml": "100 ml (1 flaske)",
            "extend-355ml": "355 ml (1 flaske) og linseetui",
        }
        for pid, pack in packs.items():
            with self.subTest(product=pid):
                product = P[pid]
                self.assertEqual(product["care_specs"], meta[pid]["care_specs"])
                self.assertEqual(product["care_sources"], meta[pid]["care_sources"])
                self.assertEqual(dict(product["care_specs"])["Pakningsinnhold"], pack)
                page = BeautifulSoup(rt.render_solution_product_page(product, NOW), "html.parser")
                table = page.select_one("table.specs-table")
                visible = {r.th.get_text(): r.td.get_text() for r in table.select("tr")}
                for source in product["care_sources"]:
                    link = page.find("a", href=source["url"])
                    self.assertEqual(link.get_text(), source["label"])
                graphs = [
                    item for tag in page.select('script[type="application/ld+json"]')
                    for item in json.loads(tag.string).get("@graph", [])
                ]
                self.assertTrue(any(item["@type"] == "BreadcrumbList" for item in graphs))
                products = [item for item in graphs if item["@type"] == "Product"]
                offers = rt._current_product_offers(rt.reconcile_product(product["offers"], NOW))
                self.assertEqual(len(products), int(bool(offers)))
                if offers:
                    schema = products[0]
                    self.assertEqual(visible, {p["name"]: p["value"] for p in schema["additionalProperty"]})
                    self.assertEqual(schema["offers"]["offerCount"], len(offers))
                    self.assertEqual(schema["offers"]["lowPrice"], offers[0]["price_nok"])
                if pid in {"artelac-10ml", "viscotears-10ml", "hyprosan-10ml"}:
                    expected = {
                        "artelac-10ml": ("Hypromellose 3,2 mg/ml", "Ta ut linsene før drypping. Vent minst 15 minutter før de settes inn igjen.", "Inneholder cetrimid"),
                        "viscotears-10ml": ("Karbomer 2 mg/g", "Ta ut linsene før bruk. Vent 30 minutter før de settes inn igjen.", "Inneholder cetrimid"),
                        "hyprosan-10ml": ("Hypromellose 3,2 mg/ml", "Kan brukes med kontaktlinser", "Uten konserveringsmiddel"),
                    }
                    self.assertEqual((visible["Virkestoff og styrke"], visible["Bruk med kontaktlinser"], visible["Konserveringsmiddel"]), expected[pid])
                    self.assertIn("Les pakningsvedlegget", product["long_description"])
                eye_care_lens_use = {
                    "add1-10ml": "Kan brukes med myke, harde og silikonlinser. Vent minst 30 minutter etter innsetting før drypping.",
                    "bevita-eye-pro-forte-10ml": "Kompatibel med myke kontaktlinser",
                    "posiforlid-eye-spray-15ml": "Produsenten fraråder samtidig bruk med kontaktlinser.",
                    "blephaclean-20stk": "Ta ut kontaktlinsene før bruk.",
                    "posiforlid-eye-wipes-20stk": "Skal ikke brukes mens kontaktlinsene er på.",
                    "posiforlid-oyemaske-1stk": "Ta ut kontaktlinsene før bruk.",
                }
                if pid in eye_care_lens_use:
                    self.assertEqual(visible["Bruk med kontaktlinser"], eye_care_lens_use[pid])
                if pid == "cleye-10ml":
                    self.assertEqual(visible["Virkestoff og styrke"], "Nafazolinhydroklorid 0,12 mg/ml")
                    self.assertEqual(visible["Bruk med kontaktlinser"], "Ta ut linsene før bruk. Vent 15 minutter før de settes inn igjen.")
                    self.assertNotIn("tørre", product["long_description"])
                if pid == "desodrop-8ml":
                    self.assertIn("PHMB", visible["Innhold"])
                    self.assertNotIn("uten konserveringsmidler", product["long_description"])
                if pid == "ezy-drop-eye-drop-guide":
                    self.assertEqual(visible["Norsk varenummer"], "966397")
                    self.assertEqual(visible["Norsk importør"], "Transforma AS, ifølge bruksanvisningen")
                    self.assertNotIn("Produsent", visible)
                if pid == "blephacura-70ml":
                    self.assertEqual(visible["Produsent"], "Optima Pharmazeutische GmbH")
                    self.assertEqual(visible["Norsk distributør"], "Circius Pharma AS")
                if pid == "euphrasia-pollendraper-10ml":
                    self.assertEqual(visible, {
                        "Pakningsinnhold": "10 ml (1 flaske)",
                        "Ingredienser ifølge Bioflora": "Saltvannsløsning og vannuttrekk av øyentrøst",
                    })
                    self.assertEqual(len(product["care_sources"]), 1)
                    self.assertEqual(product["care_sources"][0]["url"], "https://www.bioflora.no/produkt/forkjolelse-1/euphrasia-pollendraper")
                    self.assertIn("bruk med kontaktlinser er ikke bekreftet", product["long_description"])
                if pid == "drop-it-20x5ml":
                    self.assertEqual(visible["Innhold"], "Natriumklorid 0,9 %")
                    self.assertNotIn("Bruk med kontaktlinser", visible)
                if pid == "posiforlid-eye-spray-15ml":
                    self.assertEqual(visible["Påføring"], "På lukkede øyelokk ved direkte spraying")
                if pid.startswith("eyz-"):
                    expected = {
                        "eyz-plus-10ml": ("Øyedråper", "Kan brukes med kontaktlinser"),
                        "eyz-protect-10ml": ("Øyedråper", "Vent 30 minutter etter drypping før kontaktlinsene settes inn."),
                        "eyz-night-5g": ("Øyesalve", "Ta ut linsene før bruk. Vent minst 30 minutter før de settes inn igjen."),
                        "eyz-clean-20pk": ("Øyeservietter", "Egnet for kontaktlinsebrukere"),
                    }
                    self.assertEqual((visible["Produkttype"], visible["Bruk med kontaktlinser"]), expected[pid])
                if pid.startswith("tearsagain-"):
                    is_spray = pid != "tearsagain-10ml"
                    self.assertEqual(visible["Bruk med kontaktlinser"], "Kan brukes med harde og myke kontaktlinser")
                    self.assertEqual(visible["Produkttype"], "Øyespray" if is_spray else "Øyedråper")
                    self.assertEqual(visible.get("Påføring"), "På lett lukkede øyne" if is_spray else None)
                    if pid == "tearsagain-sensitive-spray-10ml":
                        self.assertEqual(visible["Innhold"], "Liposomer og dekspantenol")
                if pid.startswith(("thealoz-", "evotears-")):
                    expected_use = {
                        "thealoz-duo-10ml": "Kan brukes med kontaktlinser",
                        "thealoz-duo-gel-30x04g": "Ta ut linsene før bruk. Vent minst 30 minutter før de settes inn igjen.",
                        "evotears-3ml": "Produsenten fraråder bruk for kontaktlinsebrukere.",
                        "evotears-omega-3ml": "Produsenten fraråder bruk for kontaktlinsebrukere.",
                    }
                    self.assertEqual(visible["Bruk med kontaktlinser"], expected_use[pid])
                if pid.startswith("oxyal-"):
                    expected_use = {
                        "oxyal-triple-action-10ml": "Ta ut linsene før bruk. Vent ca. 15 minutter før de settes inn igjen.",
                        "oxyal-care-gel-10g": "Ta ut linsene før bruk. Vent minst 15 minutter før de settes inn igjen.",
                    }.get(pid, "Kan brukes med kontaktlinser")
                    self.assertEqual(visible["Bruk med kontaktlinser"], expected_use)
                    if pid == "oxyal-total-care-spray-17ml":
                        self.assertEqual(visible["Påføring"], "På lukkede øyelokk")
                if pid.startswith("hylo-"):
                    expected_use = (
                        "Skal ikke brukes mens kontaktlinsene sitter på"
                        if pid in {"hylo-dual-intense-10ml", "hylo-night-5g"}
                        else "Kan brukes med linser. Produsenten anbefaler å vente ca. 30 minutter etter innsetting."
                    )
                    self.assertEqual(visible["Bruk med kontaktlinser"], expected_use)
                if pid == "hylo-night-5g":
                    self.assertIsNotNone(page.find(string="Hvor mange gram er det i Hylo Night 5 g?"))
                    self.assertIsNone(page.find(string="Hvor mange ml er det i Hylo Night 5 g?"))
                if pid.startswith("systane-"):
                    expected_use = (
                        "Brukes før linsene settes inn eller etter at de er tatt ut"
                        if pid == "systane-complete-10ml"
                        else "Kan brukes mens kontaktlinsene sitter på"
                    )
                    self.assertEqual(visible["Bruk med kontaktlinser"], expected_use)
                    self.assertEqual(visible["Konserveringsmiddel"], "Uten konserveringsmiddel")
                if product.get("solution_type") == "peroxide":
                    self.assertIsNotNone(page.select_one(".safety-notice"))
                    self.assertIn("Nøytralisering", visible)
                    if pid == "oxysept-1step-300ml":
                        self.assertIn("nøytraliseringstablett", visible["Nøytralisering"])
                        self.assertNotIn("timer", visible["Nøytralisering"])
                    else:
                        self.assertTrue(visible["Nøytralisering"].startswith("Minst 6 timer"))
                if not product["offers"]:
                    self.assertIsNone(page.select_one(".offer-main"))

    def test_series_keeps_unavailable_variants_as_pages_without_offers(self):
        from bs4 import BeautifulSoup

        spherical = P["biofinity-xr-6pk"]
        toric = P["biofinity-xr-toric-6pk"]
        fresh = dict(spherical["offers"][0], checked_at=NOW.isoformat(), in_stock=True)
        stale = dict(fresh, checked_at=(NOW - timedelta(days=7)).isoformat())
        unavailable_cases = ([], [stale], [dict(fresh, in_stock=False)])
        for unavailable in unavailable_cases:
            with self.subTest(offers=unavailable):
                members = [
                    {"display_name": "iWear Oxygen XR", "href": "/private-label/iwear-oxygen-xr/",
                     "product": dict(spherical, offers=[fresh])},
                    {"display_name": "iWear Oxygen Astigmatism XR 6 pack",
                     "href": "/private-label/iwear-oxygen-astigmatism-xr/",
                     "product": dict(toric, offers=unavailable)},
                ]
                html = rt.render_family_page(
                    "iWear Oxygen XR", "iwear-oxygen-xr", members, C["categories"], now=NOW,
                )
                page = BeautifulSoup(html, "html.parser")
                collection = next(
                    item for tag in page.select('script[type="application/ld+json"]')
                    for item in json.loads(tag.string).get("@graph", [])
                    if item["@type"] == "CollectionPage"
                )
                entries = collection["mainEntity"]["itemListElement"]
                self.assertEqual([entry["position"] for entry in entries], [1, 2])
                self.assertEqual(entries[0]["item"]["@type"], "Product")
                self.assertEqual(entries[0]["item"]["offers"]["lowPrice"], fresh["price_nok"])
                self.assertEqual(entries[1]["item"], {
                    "@type": "WebPage", "name": members[1]["display_name"],
                    "url": rt.BASE_URL + members[1]["href"],
                })
                self.assertIsNotNone(page.find("a", href=members[1]["href"]))

    def test_series_price_links_to_the_exact_priced_pack(self):
        from bs4 import BeautifulSoup

        small = P["biofinity-toric-3pk"]
        large = P["biofinity-toric-6pk"]
        fresh = dict(large["offers"][0], checked_at=NOW.isoformat(), price_nok=479, in_stock=True)
        stale = dict(fresh, price_nok=199, checked_at=(NOW - timedelta(days=7)).isoformat())
        members = [
            {"display_name": small["name"], "href": "/kontaktlinser/biofinity/biofinity-toric-3-pack/",
             "product": dict(small, offers=[stale])},
            {"display_name": large["name"], "href": "/kontaktlinser/biofinity/biofinity-toric-6-pack/",
             "product": dict(large, offers=[fresh])},
        ]
        page = BeautifulSoup(rt.render_family_page(
            "Biofinity", "biofinity", members, C["categories"], now=NOW,
        ), "html.parser")
        row = page.select_one(".spec-table tbody tr")
        self.assertEqual(row.select_one("th a")["href"], members[0]["href"])
        link = row.select_one("td:last-child a.series-price-source")
        self.assertEqual(link["href"], members[1]["href"])
        self.assertEqual(link.get_text(" ", strip=True), "479 kr Biofinity Toric 6-pack")

    def test_undocumented_care_product_keeps_its_existing_layout(self):
        product = dict(P["renu-multipurpose-360ml"])
        del product["care_specs"]
        del product["care_sources"]
        html = rt.render_solution_product_page(product, NOW)
        self.assertNotIn('class="specs-table"', html)
        self.assertNotIn('"additionalProperty"', html)

    def test_gold_catalogue_completion(self):
        from bs4 import BeautifulSoup
        from annual_cost import LensPlan, annual_quantity
        meta = {p['id']: p for p in json.loads(Path('products_meta.json').read_text())['products']}
        self.assertGreaterEqual(len(meta), 176)
        for pid, m in meta.items():
            with self.subTest(product=pid):
                p = P[pid]
                self.assertTrue(m.get('spec_sources'), pid)
                self.assertEqual(p['spec_sources'], m['spec_sources'])
                self.assertEqual(p['specs'], m['specs'])
                self.assertTrue(all(x['url'].startswith('https://') and x['label'] for x in m['spec_sources']))
        candidates = ["everclear-adm-30pk","everclear-adm-90pk","everclear-air-6pk","everclear-elite-30pk","everclear-elite-90pk","everclear-plus-6pk","clear-1-day-30pk","queens-trilogy-2pk","swati-coloured-lenses-1month-2pk","swati-coloured-lenses-6months-2pk","everclear-elite-180pk","everclear-adm-5pk","everclear-air-3pk","everclear-air-1pk","everclear-elite-5pk","everclear-plus-1pk","clearcolor-1-day-phantom-2pk","eyexpert-natural-30pk","everclear-prime-30pk","everclear-prime-astigmatism-30pk","everclear-ultimate1-astigmatism-30pk","everclear-ultimate30-astigmatism-3pk","everclear-ultimate1-90pk","everclear-ultimate30-3pk","everclear-prime-90pk","everclear-prime-astigmatism-90pk","everclear-ultimate1-180pk","everclear-ultimate1-astigmatism-90pk","everclear-ultimate30-6pk","everclear-ultimate30-astigmatism-6pk","freshlook-colorblends-2pk","supra-55-uv-tint-1pk","swati-coloured-lenses-1day-10pk"]
        for pid in candidates:
            with self.subTest(page=pid):
                p = P[pid]
                specs = dict(p['specs'])
                self.assertEqual(len(specs), len(p['specs']))
                self.assertTrue(specs.get('Pakningsstørrelse'))
                page = BeautifulSoup(rt.render_product_page(p, C['categories'], P, [], NOW), 'html.parser')
                for source in p['spec_sources']:
                    self.assertTrue(page.find('a', href=source['url']), pid)
                graph = [node for tag in page.select('script[type="application/ld+json"]')
                         for node in json.loads(tag.string).get('@graph', [])]
                schema = next((node for node in graph if node.get('@type') == 'Product'), None)
                if schema is not None:
                    props = {prop['name']: prop['value'] for prop in schema['additionalProperty']}
                    for key in ('Materiale', 'Vanninnhold', 'Basiskurve', 'Diameter', 'Brukstid'):
                        if key in specs:
                            self.assertEqual(props[key], specs[key])
        for pid, pack in [('everclear-plus-1pk', 1), ('everclear-plus-6pk', 6)]:
            p = P[pid]
            self.assertEqual(dict(p['specs'])['Brukstid'], '14-dagerslinse')
            self.assertEqual(annual_quantity(LensPlan(pack, 'fortnightly'))['packs'], 54 if pack == 1 else 10)
            html = rt.render_product_page(p, C['categories'], P, [], NOW)
            self.assertIn(f'{54 if pack == 1 else 10} esker à {pack} linser', html)
        for size in (5, 30, 90):
            specs = dict(P[f'everclear-adm-{size}pk']['specs'])
            self.assertNotIn('Produsent', specs)
            self.assertNotIn('Vanninnhold', specs)
        for size in (30, 90):
            self.assertEqual(dict(P[f'everclear-prime-{size}pk']['specs'])['Diameter'], '14,2 mm')
            self.assertEqual(dict(P[f'everclear-prime-astigmatism-{size}pk']['specs'])['Diameter'], '14,5 mm')
        self.assertEqual(dict(P['clearcolor-1-day-phantom-2pk']['specs'])['Materiale'], 'Polymacon (hydrogel)')
        self.assertEqual(dict(P['clear-1-day-30pk']['specs'])['Materiale'], 'Hioxifilcon A (hydrogel)')

    def test_freshlook_verified_ten_lens_identity(self):
        from annual_cost import LensPlan, annual_quantity
        from generate_pages import build_public_catalog
        pid = 'freshlook-oneday-30pk'  # stable legacy ID, not pack count
        p = P[pid]
        m = next(x for x in json.loads(Path('products_meta.json').read_text())['products'] if x['id'] == pid)
        self.assertEqual(p['name'], 'FreshLook ONE-DAY 10-pack')
        self.assertEqual(p['slug'], 'freshlook-oneday-30-pack')
        self.assertEqual(p['specs'], m['specs'])
        self.assertEqual(p['spec_sources'], m['spec_sources'])
        self.assertEqual(rt._pack_size_from_id(pid), ('freshlook-oneday', 10))
        self.assertEqual(rt._pack_size_from_id('dailies-total1-30pk'), ('dailies-total1', 30))
        self.assertEqual(annual_quantity(LensPlan(10, 'daily'))['packs'], 74)
        published = build_public_catalog([p], [], NOW)['products'][0]
        self.assertEqual(published['pack_size'], 10)
        self.assertEqual(published['id'], pid)
        self.assertEqual({o['retailer'] for o in p['offers']}, {'Lenson', 'Lensway', 'Shopping4net'})
        mapping = json.loads(Path('product_matching.json').read_text())
        self.assertEqual(sum(list(table.values()).count(pid) for table in mapping.values() if isinstance(table, dict)), 3)
        html = rt.render_product_page(p, C['categories'], P, [], NOW)
        self.assertIn('Én pakke inneholder 10 linser.', html)
        self.assertIn('74 esker à 10 linser', html)
        self.assertNotIn('26 esker à 30 linser', html)
        self.assertNotIn('FreshLook ONE-DAY 30-pack', html)
        self.assertIn('>10<tspan', Path('static/product-illustrations/freshlook-oneday-30pk.svg').read_text())

    def test_gold_clearlii_daysoft_adore_sources(self):
        meta = {p['id']: p for p in json.loads(Path('products_meta.json').read_text())['products']}
        ids = ["adore-bi-tone-2pk","adore-dare-2pk","daysoft-silk-32pk","daysoft-silk-96pk","clearlii-daily-30pk","clearlii-daily-90pk","clearlii-vitamin-30pk","clearlii-monthly-6pk"]
        for pid in ids:
            with self.subTest(pid=pid):
                p = P[pid]
                self.assertEqual(p['specs'], meta[pid]['specs'])
                self.assertEqual(p['spec_sources'], meta[pid]['spec_sources'])
                self.assertTrue(p['spec_sources'])
                html = rt.render_product_page(p, C['categories'], P, [], NOW)
                for source in p['spec_sources']:
                    self.assertIn(source['url'], html)
                if pid.startswith('adore'):
                    self.assertEqual(dict(p['specs'])['Brukstid'], '3 måneder')
                    self.assertNotIn('endagslinser', p['description'])
                if pid.startswith('daysoft'):
                    self.assertNotIn('Dk/t', dict(p['specs']))
                    self.assertEqual(dict(p['specs'])['Dk (materialets oksygenpermeabilitet)'], '26')

    def test_biomedics_precision7_verified_models(self):
        import re
        meta = {p['id']: p for p in json.loads(Path('products_meta.json').read_text())['products']}
        expected = json.loads("{\"biomedics-1day-xtra\":[\"Ocufilcon D (hydrogel)\",\"55 %\",\"8,6 mm (minus), 8,8 mm (pluss)\",\"14,2 mm\",\"26 ved −3,00 D\"],\"biomedics-1day-xtra-toric\":[\"Ocufilcon D (hydrogel)\",\"55 %\",\"8,7 mm\",\"14,5 mm\",\"18 ved −3,00 D\"],\"biomedics-55-evolution\":[\"Ocufilcon D (hydrogel)\",\"55 %\",\"8,6 / 8,9 mm (minus), 8,8 mm (pluss)\",\"14,2 mm\",\"26 ved −3,00 D\"],\"biomedics-toric\":[\"Ocufilcon D (hydrogel)\",\"55 %\",\"8,7 mm\",\"14,5 mm\",\"18 ved −3,00 D\"],\"precision7\":[\"Serafilcon A (silikonhydrogel)\",\"55 %\",\"8,4 mm\",\"14,2 mm\",\"149 ved −3,00 D\"],\"precision7-astigmatism\":[\"Serafilcon A (silikonhydrogel)\",\"55 %\",\"8,6 mm\",\"14,5 mm\",\"119 ved −3,00 D\"]}")
        seen = []
        for pid, product in P.items():
            model = re.sub(r'-\d+pk$', '', pid)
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

    def test_price_answers_use_current_offers_and_confirmed_shipping_across_page_types(self):
        from bs4 import BeautifulSoup

        base = {
            "retailer": "Butikk A", "price_nok": 100, "in_stock": True,
            "shipping_nok": 0, "shipping_policy": None, "source": "scraper",
            "checked_at": NOW.isoformat(), "url": "https://example.org/a",
        }
        available = [
            base,
            {**base, "retailer": "butikk a", "price_nok": 109},
            {**base, "retailer": "Butikk B", "price_nok": 112, "shipping_nok": 40,
             "shipping_policy": {"fee_nok": 40, "free_over": 150}},
            {**base, "retailer": "Butikk C", "price_nok": 150,
             "shipping_policy": {"fee_nok": 35, "free_over": 150}},
            {**base, "retailer": "Utsolgt", "price_nok": 80, "in_stock": False},
            {**base, "retailer": "Utløpt", "price_nok": 70,
             "checked_at": (NOW - timedelta(days=10)).isoformat()},
        ]

        lens = {**P["everclear-plus-6pk"], "offers": available}
        care = {**P["hylo-night-5g"], "offers": available}
        label = {"name": "Et annet merkenavn", "slug": "annet-navn", "chain": "Eksempel"}
        renderers = (
            (lambda offers: rt.render_product_page({**lens, "offers": offers}, C["categories"], now=NOW), "16,67 kr per linse"),
            (lambda offers: rt.render_solution_product_page({**care, "offers": offers}, now=NOW), "2 000 kr per 100 g"),
            (lambda offers: rt.render_private_label_page(label, {**lens, "offers": offers}, C["categories"], now=NOW), "16,67 kr per linse"),
        )

        def answers(html):
            page = BeautifulSoup(html, "html.parser")
            schema = next(data for tag in page.select('script[type="application/ld+json"]')
                          if (data := json.loads(tag.string)).get("@type") == "FAQPage")
            return page, {item["name"]: item["acceptedAnswer"]["text"] for item in schema["mainEntity"]}

        for render_page, expected_unit in renderers:
            with self.subTest(unit=expected_unit):
                page, faq = answers(render_page(available))
                summary = page.select_one(".product-ai-summary").get_text(" ", strip=True)
                self.assertIn("100 kr uten frakt", summary)
                self.assertIn("4 ferske tilbud på lager fra 3 butikker", summary)
                cheapest = next(a for q, a in faq.items() if q.startswith("Hvor er "))
                self.assertIn("Butikk A har lavest produktpris", cheapest)
                self.assertIn("150 kr hos Butikk C", cheapest)
                self.assertIn("For øvrige tilbud beregnes frakten i kassen", cheapest)
                cost = next(a for q, a in faq.items() if q.startswith("Hva koster "))
                self.assertIn(expected_unit + " uten frakt", cost)
                self.assertIn(cheapest, page.select_one(".faq-section").get_text(" ", strip=True))

                _, unknown_faq = answers(render_page([base]))
                cheapest = next(a for q, a in unknown_faq.items() if q.startswith("Hvor er "))
                self.assertIn("100 kr uten frakt", cheapest)
                self.assertIn("totalprisen er ukjent", cheapest)

                _, unavailable_faq = answers(render_page(available[-2:]))
                self.assertFalse(any(q.startswith(("Hvor er ", "Hva koster ")) for q in unavailable_faq))

    def test_datadriven_answers_count_only_consistent_shipping_as_known(self):
        base = {"retailer": "A", "price_nok": 99, "shipping_nok": 0, "in_stock": True,
                "total": 99, "checked_at": NOW.isoformat(), "source": "scraper"}
        for policy in (None, {}, {"fee_nok": 35, "free_over": 100}):
            with self.subTest(policy=policy):
                offer = {**base, "shipping_policy": policy}
                self.assertIsNone(rt._confirmed_shipping_rate(offer))
                _, faq = rt._product_price_copy("Linse", [offer])
                self.assertIn("totalprisen er ukjent", faq[0]["answer"])
        free = {**base, "shipping_policy": {"fee_nok": 0, "free_over": None}}
        self.assertEqual(rt._confirmed_shipping_rate(free), 0)
        self.assertIn("99 kr hos A", rt._product_price_copy("Linse", [free])[1][0]["answer"])
        self.assertEqual(rt._unit_price_text([base], 750, "ml", scale=100), "13,20 kr per 100 ml")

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

    def test_editorial_dates_agree_across_article_and_overview(self):
        from bs4 import BeautifulSoup
        from datetime import date
        from dataclasses import replace
        from unittest.mock import patch
        import lens_news

        overview = BeautifulSoup(lens_news.render(lens_news.INDEX_PATH), 'html.parser')
        self.assertNotIn('datePublished', str(overview))
        self.assertEqual(set(lens_news.page_paths()), {lens_news.INDEX_PATH, *lens_news.ARTICLES})
        for path, article in lens_news.ARTICLES.items():
            with self.subTest(path=path):
                stamp = article.published.isoformat()
                page = BeautifulSoup(lens_news.render(path), 'html.parser')
                structured = next(node for tag in page.select('script[type="application/ld+json"]')
                                  if (node := json.loads(tag.string)).get('@type') == 'Article')
                byline = [tag['datetime'] for tag in page.select('.news-story > small time')]
                self.assertEqual(structured['datePublished'], stamp)
                self.assertEqual(byline[0], stamp)
                card_date = overview.select_one(f'a[href="{path}"].card time')
                if card_date:
                    self.assertEqual(card_date['datetime'], stamp)
                if article.modified:
                    self.assertEqual(structured['dateModified'], article.lastmod)
                    self.assertEqual(byline[1], article.lastmod)
                else:
                    self.assertEqual(article.lastmod, stamp)
                    self.assertNotIn('dateModified', structured)
                    self.assertEqual(len(byline), 1)

        path = '/nyheter/myday-toric-multifocal/'
        updated = replace(lens_news.ARTICLES[path], published=date(2027, 1, 5), modified=date(2027, 2, 10))
        with patch.dict(lens_news.ARTICLES, {path: updated}):
            lens_news.validate_publication_dates(date(2027, 2, 10))
            self.assertIn('5. januar 2027', lens_news.render(path))
            self.assertIn('Oppdatert <time datetime="2027-02-10">10. februar 2027', lens_news.render(path))
            self.assertIn('5. JANUAR', lens_news.render(lens_news.INDEX_PATH))
            index_path = '/nyheter/kontaktlinseindeksen-desember-2026/'
            self.assertIn('"datePublished": "2026-12-20"', lens_news.render(index_path))

    def test_editorial_build_rejects_invalid_and_future_dates(self):
        from datetime import date, timezone
        from dataclasses import replace
        from unittest.mock import patch
        import generate_pages
        import lens_news

        article_path = '/nyheter/myday-toric-multifocal/'
        article = lens_news.ARTICLES[article_path]
        # Isolate the historical date fixture from later real editorial updates.
        with patch.dict(lens_news.ARTICLES, {article_path: article}, clear=True):
            for change in ({'published': None}, {'published': date(2026, 12, 25)},
                           {'modified': date(2026, 12, 19)}, {'modified': date(2026, 12, 25)}):
                with self.subTest(change=change), patch.dict(lens_news.ARTICLES, {article_path: replace(article, **change)}):
                    with self.assertRaisesRegex(ValueError, article_path):
                        generate_pages.build(now=datetime(2026, 12, 24, 22, tzinfo=timezone.utc))

            # The same 25 December publication is valid just after local midnight.
            with patch.dict(lens_news.ARTICLES, {article_path: replace(article, published=date(2026, 12, 25))}):
                with patch.object(generate_pages.json, 'loads', side_effect=RuntimeError('catalog step')):
                    with self.assertRaisesRegex(RuntimeError, 'catalog step'):
                        generate_pages.build(Path('site_generator/catalog_live.json'), datetime(2026, 12, 24, 23, tzinfo=timezone.utc))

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


class MonthlyLensIndexTests(unittest.TestCase):
    def test_frozen_month_and_partial_comparison(self):
        from monthly_lens_index import extract_month, basket_value, full_change, BASELINE
        from datetime import date
        from fractions import Fraction
        data = json.loads(BASELINE.read_text())
        ids = [row['id'] for row in data['basket']]
        self.assertEqual(len(set(ids)), 117)
        self.assertTrue(all(i in P for i in ids))
        dec = data['december_baseline']
        nov = data['november_partial']
        self.assertEqual(basket_value(dec, ids), Fraction(90699539, 1550))
        self.assertEqual(full_change(dec, dec, ids), 0)
        with self.assertRaises(ValueError):
            full_change(dec, nov, ids)
        self.assertEqual(nov['missing'], {'myday-misight-1day-90pk': ['2026-11-17']})

    def test_closed_month_and_duplicate_guards(self):
        from monthly_lens_index import extract_month, basket_value
        from datetime import date
        from fractions import Fraction
        rows = [{'date': f'2028-02-{d:02d}', 'price': 1.23, 'store': 'A'} for d in range(1,30)]
        month = extract_month({'a': rows}, ['a'], '2028-02', date(2028,3,1))
        self.assertEqual(basket_value(month, ['a']), Fraction(123,100))
        with self.assertRaises(ValueError):
            extract_month({'a': rows}, ['a'], '2028-02', date(2028,2,29))
        with self.assertRaises(ValueError):
            extract_month({'a': rows + rows[:1]}, ['a'], '2028-02', date(2028,3,1))
        incomplete = extract_month({'a': rows[:-1]}, ['a'], '2028-02', date(2028,3,1))
        with self.assertRaises(ValueError):
            basket_value(incomplete, ['a'])

if __name__=='__main__':unittest.main()
