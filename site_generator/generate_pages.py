"""
generate_pages.py

Kjør denne som siste steg i bygge-jobben, etter at ingest_feed.py/scraper.py
har oppdatert prisdataene. Leser catalog.json, skriver én HTML-fil per
produkt og én per kategori til build/, og oppdaterer til slutt
site_content.json + sitemap.xml slik at nye/endrede sider faktisk blir
oppdaget.

    python3 generate_pages.py

Output-struktur (matcher URL-skjemaet fra informasjonsarkitekturen):
    build/kontaktlinser/{brand_slug}/{product_slug}/index.html
    build/kontaktlinser/{category_slug}/index.html
"""

import json
from product_page_cleanup import PRODUCT_ALIASES, ALIAS_PATHS, alias_page
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))  # for generate_sitemap.py, price_history.py

from render_templates import render_product_page, render_category_page, render_home_page, render_guide_page, render_guides_index_page, render_brand_page, render_privacy_page, render_about_page, render_404_page, render_solution_product_page, render_solution_category_page, render_private_label_page, render_private_label_index_page, render_private_label_brand_page, render_manufacturer_page, render_illustration_disclaimer_page, render_terms_page, render_family_page, render_pricing_methodology_page, render_product_matching_page, render_editorial_principles_page, render_affiliate_disclosure_page, render_report_error_page, PRIVATE_LABEL_SUBBRANDS, MANUFACTURERS, BRAND_TO_MANUFACTURER, reconcile_product, _pack_size_from_id, build_search_index, GUIDE_CONTENT, oslo_date, _product_image
import lens_news
from budget_landing import render_budget_landing
from black_friday import render_black_friday
from price_history import load_history, record_price, save_history
from lastmod import resolve_lastmods

BUILD_DIR = Path(__file__).parent / "build"
CATALOG_PATH = Path(__file__).parent / "catalog.json"
SITE_CONTENT_PATH = Path(__file__).parent.parent / "site_content.json"
PRIVATE_LABELS_PATH = Path(__file__).parent.parent / "private_labels.json"
PRODUCT_FAMILIES_PATH = Path(__file__).parent.parent / "product_families.json"
PRODUCTS_META_PATH = Path(__file__).parent.parent / "products_meta.json"
EDITORIAL_DESCRIPTION_IDS = {"acuvue-oasys-1day-astigmatism-30pk", "acuvue-oasys-1day-astigmatism-90pk"}


def write_file(path: Path, content: str) -> None:
    if path.suffix == ".html":
        for old_path, target in ALIAS_PATHS.items():
            content = content.replace(f'href="{old_path}"', f'href="{target}"')
            content = content.replace(f'href="https://kontaktlinser.no{old_path}"', f'href="https://kontaktlinser.no{target}"')
        from render_templates import LENS_SEARCH_JS
        from search_assets import compile_search
        content = compile_search(content, LENS_SEARCH_JS)
        from template_assets import compile_assets
        content = compile_assets(content)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


PUBLIC_CATALOG_VERSION = "1"


def _public_offers(offers: list[dict], now: datetime) -> list[dict]:
    """Bruker SAMME reconcile_product()-logikk som nettsidens egne
    tilbudskort -- pris/frakt/totalpris/lagerstatus i den offentlige
    feeden skal ALDRI kunne avvike fra det som faktisk vises på siden.
    checked_at (2026-08-27, dag 1 av kontrakten, ingen ekstern konsument
    ennå -- billigst mulig tidspunkt å legge den til) eksponerer data vi
    allerede har internt (brukt til is_stale i reconcile_product selv),
    siden ulike forhandlere/kilder kan ha ulik alder på prisen sin."""
    return [
        {
            "merchant": o["retailer"],
            "price": o["price_nok"],
            "shipping": o["shipping_nok"],
            "total_price": o["total"],
            "availability": "in_stock" if o["in_stock"] else "out_of_stock",
            "url": o["url"],
            "checked_at": o["checked_at"],
        }
        for o in reconcile_product(offers, now)
    ]


def build_public_catalog(lens_products: list[dict], solution_products: list[dict], now: datetime) -> dict:
    """Bygger den OFFENTLIGE, versjonerte data-kontrakten på /data/catalog.json
    -- en bevisst kuratert eksportform for eksterne integrasjoner (f.eks.
    Cartbooster), IKKE en rå kopi av catalog_live.json. catalog_live.json er
    et internt byggeformat som kan endre feltnavn/struktur når som helst uten
    varsel (se build_catalog.py); denne funksjonen er den ENESTE plassen som
    får lov til å endre formen på /data/catalog.json, og KUN med en økt
    "version" hvis endringen bryter bakoverkompatibilitet -- eksterne
    konsumenter skal kunne stole på formen uten å følge interne refaktoreringer.
    Ingen felt her er noe som ikke allerede vises offentlig et sted på en
    produktside (pris/frakt/lenke/lagerstatus) -- ingen ny eksponering.

    STABILE ID-ER: p["id"] (fra products_meta.json/solutions_meta.json) ER
    den offentlige kontraktens id-felt -- eksterne konsumenter (Cartbooster)
    forventes å lagre/referere denne på tvers av samtaler/analytics/AI-
    anbefalinger. Regel: ENDRE ALDRI en eksisterende produkt-id (selv om
    navn/URL/kategori endres) -- kun legg til nye id-er for nye produkter.
    Samme prinsipp som vi allerede fulgte ubevisst (ingen id er noensinne
    blitt endret i dette prosjektet), nå skrevet ned som en eksplisitt regel
    siden id-en har fått en ekstern konsument å svare til.

    CURRENCY: "NOK" er hardkodet på toppnivå, ikke per tilbud -- riktig
    design er én valuta per feed/marked (en fremtidig UK-versjon av denne
    kontrakten ville hatt sin egen "currency": "GBP", ikke blandet valuta i
    samme fil)."""
    products_out = []
    for p in lens_products:
        parsed = _pack_size_from_id(p["id"])
        manufacturer = MANUFACTURERS.get(BRAND_TO_MANUFACTURER.get(p["brand_slug"], ""), {}).get("name")
        products_out.append({
            "id": p["id"],
            "name": p["name"],
            "brand": p["brand_label"],
            "category": p["category_slug"],
            "pack_size": parsed[1] if parsed else None,
            "attributes": {"manufacturer": manufacturer} if manufacturer else {},
            "offers": _public_offers(p["offers"], now),
        })
    for p in solution_products:
        manufacturer = MANUFACTURERS.get(BRAND_TO_MANUFACTURER.get(p["brand_slug"], ""), {}).get("name")
        attributes = {"size_ml": p.get("size_ml")}
        if manufacturer:
            attributes["manufacturer"] = manufacturer
        products_out.append({
            "id": p["id"],
            "name": p["name"],
            "brand": p["brand_label"],
            "category": p["solution_category"],
            "pack_size": None,
            "attributes": attributes,
            "offers": _public_offers(p["offers"], now),
        })
    return {
        "version": PUBLIC_CATALOG_VERSION,
        "generated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "currency": "NOK",
        "products": products_out,
    }


def family_lookup_entry(family: dict) -> dict:
    """Det produktsiden trenger om serien den hører til. "alt_name" er en valgfri,
    eksplisitt alternativ stavemåte av serienavnet (se product_families.json)."""
    entry = {"slug": family["slug"], "name": family["name"]}
    if family.get("alt_name"):
        entry["alt_name"] = family["alt_name"]
    return entry


def build(catalog_path: Path = CATALOG_PATH, now: datetime | None = None,
          clickouts: dict | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    lens_news.validate_publication_dates(oslo_date(now.isoformat()))
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))

    # Chillout-clickouts, hentet EN gang for hele bygget. `None` betyr "sporr
    # kontrakten"; en dict betyr "bruk denne" og er hvordan testene kjorer
    # uten nett. Tom dict er trygt og betyr at hvert kort beholder sin egen
    # leverandor-URL.
    if clickouts is None:
        import chillout_clickout
        clickouts = chillout_clickout.clickout_urls(catalog["products"])

    # Linsevæske o.l. (fra solutions_meta.json, slått sammen inn i samme
    # katalog av build_catalog.py) har en annen datamodell -- ingen
    # category_slug -- og skal IKKE inn i de kontaktlinse-spesifikke løkkene
    # under (kategori-/merkesider leser categories[p["category_slug"]] og
    # ville krasjet på et produkt uten det feltet). Skilt ut her én gang.
    lens_products = [p for p in catalog["products"] if "category_slug" in p and p["id"] not in PRODUCT_ALIASES]
    solution_products = [p for p in catalog["products"] if "category_slug" not in p]

    private_labels = json.loads(PRIVATE_LABELS_PATH.read_text(encoding="utf-8"))["labels"] if PRIVATE_LABELS_PATH.exists() else []

    private_labels = [{**label, "real_product_id": PRODUCT_ALIASES.get(label["real_product_id"], label["real_product_id"])} for label in private_labels]

    # Motsatt retning av private_labels.json sin vanlige bruk: her grupperer vi
    # etter det EKTE produktet, slik at produktsiden kan vise "selges også som"
    # -- private-label-siden lenker allerede den andre veien (til det ekte
    # produktet), men ikke omvendt før nå.
    aliases_by_product_id: dict[str, list[dict]] = {}
    for label in private_labels:
        aliases_by_product_id.setdefault(label["real_product_id"], []).append(label)

    # Serie-sidene i søkeindeksen (se build_search_index() sin kommentar) --
    # beregnet HER, tidlig, fordi forsiden trenger den samme listen til sin
    # egen innebygde søkeindeks. Selve HTML-en for hver serie-side bygges
    # fortsatt lenger nede (uendret) -- denne blokken dupliserer bevisst kun
    # den lette "hvilke familier/kjede-varianter finnes"-logikken derfra,
    # IKKE render_family_page()-kallet.
    _products_by_id_early = {p["id"]: p for p in lens_products}
    product_families = json.loads(PRODUCT_FAMILIES_PATH.read_text(encoding="utf-8"))["families"] if PRODUCT_FAMILIES_PATH.exists() else []
    family_search_entries: list[dict] = []
    for _family in product_families:
        _valid_ids = [mid for mid in _family["member_ids"] if mid in _products_by_id_early]
        if len(_valid_ids) < 2:
            continue
        _img = next((im for mid in _valid_ids if (im := _product_image(_products_by_id_early[mid]))), None)
        family_search_entries.append({"name": _family["name"], "slug": _family["slug"], "image": _img, "count": len(_valid_ids)})
        _member_set = set(_valid_ids)
        _by_chain: dict[str, dict[str, dict]] = {}
        for _label in private_labels:
            if _label["real_product_id"] not in _member_set:
                continue
            _by_chain.setdefault(_label["chain"], {}).setdefault(_label["real_product_id"], _label)
        for _chain, _by_product in _by_chain.items():
            if len(_by_product) < 2:
                continue
            _primary = min(_by_product.values(), key=lambda l: len(l["slug"]))
            family_search_entries.append({"name": _primary["name"], "slug": _primary["slug"], "image": None, "count": len(_by_product)})

    home_html = render_home_page({**catalog, "products": lens_products}, now, private_labels=private_labels, solution_products=solution_products, families=family_search_entries)
    write_file(BUILD_DIR / "index.html", home_html)
    print("  forside  -> /")
    write_file(BUILD_DIR / "billige-linser-pa-nett" / "index.html",
               render_budget_landing({**catalog, "products": lens_products}, now))

    write_file(BUILD_DIR / "black-friday-kontaktlinser" / "index.html",
               render_black_friday({**catalog, "products": lens_products}, now))

    # Guide-sidene henter denne først når noen fokuserer søkefeltet (forsiden
    # har samme indeks innebygd) -- holder guide-HTML-en lett.
    write_file(
        BUILD_DIR / "data" / "search-index.json",
        json.dumps(build_search_index(lens_products, private_labels, solution_products, family_search_entries), ensure_ascii=False, separators=(",", ":")),
    )

    products_by_id = {p["id"]: p for p in lens_products}

    # Lastes tidlig (ikke bare ved serie-side-bygget lenger nede) slik at
    # produktsidene kan lenke til sin egen serieside -- serie-sidene hadde
    # tidligere INGEN innkommende interne lenker noe sted (kun i sitemap.xml),
    # og ble derfor stort sett sittende som "Oppdaget - ikke indeksert" i
    # Search Console (2026-09-18, 47 av 49 serie-sider berørt) -- klassisk
    # foreldreløs-side-problem, ikke et innholds- eller kvalitetsproblem.
    product_families = json.loads(PRODUCT_FAMILIES_PATH.read_text(encoding="utf-8"))["families"] if PRODUCT_FAMILIES_PATH.exists() else []
    family_by_product_id: dict[str, dict] = {}
    # Samme, for private label-varianten av en serieside (f.eks. EyeQ/iWear/
    # Ascend/Easyvision) -- disse manglet lenker enda mer systematisk, siden
    # de ikke en gang har en tilsvarende ekte-produkt-side å arve fra. Speiler
    # nøyaktig samme gruppering/primær-slug-logikk som selve serie-side-
    # bygget lenger nede (min(slug) = alltid sfærisk/base-varianten).
    label_family_by_slug: dict[str, dict] = {}
    for family in product_families:
        valid_member_ids = [mid for mid in family["member_ids"] if mid in products_by_id]
        if len(valid_member_ids) < 2:
            continue
        for mid in valid_member_ids:
            family_by_product_id[mid] = family_lookup_entry(family)

        member_id_set = set(valid_member_ids)
        labels_for_family_by_chain: dict[str, dict[str, dict]] = {}
        for label in private_labels:
            if label["real_product_id"] not in member_id_set:
                continue
            by_product = labels_for_family_by_chain.setdefault(label["chain"], {})
            by_product.setdefault(label["real_product_id"], label)
        for chain, by_product in labels_for_family_by_chain.items():
            if len(by_product) < 2:
                continue
            matched_labels = list(by_product.values())
            primary_label = min(matched_labels, key=lambda l: len(l["slug"]))
            for matched_label in matched_labels:
                label_family_by_slug[matched_label["slug"]] = {"slug": primary_label["slug"], "name": primary_label["name"]}

    price_history = load_history()
    today = now.date().isoformat()

    # Publiser de verifiserte beskrivelsene også når bygget bruker en eldre priskatalog.
    # Dette gjelder bare produktsidene, og kilden er den ordinære produktkatalogen.
    descriptions = {}
    if EDITORIAL_DESCRIPTION_IDS & products_by_id.keys():
        metadata = json.loads(PRODUCTS_META_PATH.read_text(encoding="utf-8"))
        descriptions = {
            p["id"]: p["long_description"]
            for p in metadata["products"] if p["id"] in EDITORIAL_DESCRIPTION_IDS
        }

    products_written = []
    for product in lens_products:
        offers = reconcile_product(product["offers"], now)
        best = next((o for o in offers if o["is_lowest"]), None)
        # Prishistorikk-grafen skal vise laveste PRODUKTPRIS (uten frakt),
        # ikke laveste totalpris -- kan være en ANNEN forhandler enn den som
        # vinner på total (den med lavest frakt vinner ikke nødvendigvis på
        # ren produktpris). Regnes derfor ut separat fra best["total"].
        eligible = [o for o in offers if o["in_stock"]]
        if eligible:
            cheapest = min(eligible, key=lambda o: o["price_nok"])
            record_price(price_history, product["id"], today, cheapest["price_nok"], cheapest["retailer"])

        display_product = product
        if product["id"] in descriptions:
            display_product = {**product, "long_description": descriptions[product["id"]]}
        html = render_product_page(display_product, catalog["categories"], products_by_id, price_history.get(product["id"], []), now, aliases_by_product_id.get(product["id"], []), family_by_product_id.get(product["id"]), clickouts)
        out_path = BUILD_DIR / "kontaktlinser" / product["brand_slug"] / product["slug"] / "index.html"
        write_file(out_path, html)
        products_written.append(product)
        print(f"  produkt  -> /kontaktlinser/{product['brand_slug']}/{product['slug']}/")

    solutions_written = []
    for product in solution_products:
        offers = reconcile_product(product["offers"], now)
        best = next((o for o in offers if o["is_lowest"]), None)
        eligible = [o for o in offers if o["in_stock"]]
        if eligible:
            cheapest = min(eligible, key=lambda o: o["price_nok"])
            record_price(price_history, product["id"], today, cheapest["price_nok"], cheapest["retailer"])

        cat_slug = product["solution_category"]
        html = render_solution_product_page(product, now, clickouts, price_history=price_history.get(product["id"], []))
        out_path = BUILD_DIR / cat_slug / product["brand_slug"] / product["slug"] / "index.html"
        write_file(out_path, html)
        solutions_written.append(product)
        print(f"  {cat_slug} -> /{cat_slug}/{product['brand_slug']}/{product['slug']}/")

    save_history(price_history)

    # Retain stable public IDs and all original offer data, including the alias ID.
    public_catalog = build_public_catalog([p for p in catalog["products"] if "category_slug" in p], solution_products, now)
    for old_path, target in ALIAS_PATHS.items():
        write_file(BUILD_DIR / old_path.strip('/') / 'index.html', alias_page(target))
    write_file(BUILD_DIR / "data" / "catalog.json", json.dumps(public_catalog, indent=2, ensure_ascii=False))
    print(f"  data     -> /data/catalog.json ({len(public_catalog['products'])} produkter)")

    solution_categories = sorted({p["solution_category"] for p in solution_products})
    for cat_slug in solution_categories:
        products_in_cat = [p for p in solution_products if p["solution_category"] == cat_slug]
        write_file(BUILD_DIR / cat_slug / "index.html", render_solution_category_page(cat_slug, products_in_cat, now))
        print(f"  {cat_slug} -> /{cat_slug}/")

    for category_slug, category in catalog["categories"].items():
        products_in_category = [p for p in lens_products if p["category_slug"] == category_slug]
        html = render_category_page(category_slug, category, products_in_category, now)
        out_path = BUILD_DIR / "kontaktlinser" / category_slug / "index.html"
        write_file(out_path, html)
        print(f"  kategori -> /kontaktlinser/{category_slug}/")

    brand_labels = {p["brand_slug"]: p["brand_label"] for p in lens_products}
    for brand_slug, brand_label in brand_labels.items():
        products_for_brand = [p for p in lens_products if p["brand_slug"] == brand_slug]
        html = render_brand_page(brand_slug, brand_label, products_for_brand, catalog["categories"], product_families, now, price_history=price_history)
        out_path = BUILD_DIR / "merke" / brand_slug / "index.html"
        write_file(out_path, html)
        print(f"  merke    -> /merke/{brand_slug}/")

    brand_counts = {slug: len([p for p in lens_products if p["brand_slug"] == slug]) for slug in brand_labels}
    for manufacturer_slug in MANUFACTURERS:
        html = render_manufacturer_page(manufacturer_slug, brand_counts, brand_labels, lens_products, catalog["categories"], product_families, now)
        out_path = BUILD_DIR / "produsent" / manufacturer_slug / "index.html"
        write_file(out_path, html)
        print(f"  produsent -> /produsent/{manufacturer_slug}/")

    if private_labels:
        for label in private_labels:
            real_product = products_by_id.get(label["real_product_id"])
            if real_product is None:
                print(f"  [advarsel] private label '{label['slug']}' peker til ukjent produkt-id: {label['real_product_id']}")
                continue
            html = render_private_label_page(label, real_product, catalog["categories"], now, label_family_by_slug.get(label["slug"]), clickouts, price_history=price_history.get(real_product["id"], []))
            write_file(BUILD_DIR / "private-label" / label["slug"] / "index.html", html)
            print(f"  private-label -> /private-label/{label['slug']}/")

        write_file(BUILD_DIR / "private-label" / "index.html", render_private_label_index_page(private_labels, products_by_id, catalog["categories"], now))
        print("  private-label -> /private-label/")

        labels_by_chain: dict[str, list[dict]] = {}
        for label in private_labels:
            labels_by_chain.setdefault(label["chain"], []).append(label)
        for chain, chain_labels in labels_by_chain.items():
            slug = PRIVATE_LABEL_SUBBRANDS.get(chain, chain).lower()
            html = render_private_label_brand_page(chain, chain_labels, products_by_id, catalog["categories"], now, price_history=price_history)
            write_file(BUILD_DIR / "merke" / slug / "index.html", html)
            print(f"  merke    -> /merke/{slug}/ ({chain})")

    # Produktserie-sider (/serie/{slug}/) -- se product_families.json sin
    # $comment for hvorfor familiene er manuelt kuratert (id-mønstrene er
    # for inkonsekvente til trygg auto-utledning). For HVER kuraterte
    # familie bygges én side under det ekte merkenavnet, PLUSS én ekstra
    # side per optikerkjede der private_labels.json har minst 2 av
    # familiens medlemmer koblet inn -- avledet automatisk, ingen egen
    # private label-kurering trengs (se render_family_page sin docstring).
    families_written: list[str] = []
    if product_families:
        for family in product_families:
            member_products = []
            for member_id in family["member_ids"]:
                p = products_by_id.get(member_id)
                if p is None:
                    print(f"  [advarsel] produktserie '{family['slug']}' peker til ukjent produkt-id: {member_id}")
                    continue
                member_products.append(p)
            if len(member_products) < 2:
                print(f"  [advarsel] produktserie '{family['slug']}' har færre enn 2 gyldige medlemmer, hoppes over")
                continue

            real_members = [
                {"display_name": p["name"], "href": f'/kontaktlinser/{p["brand_slug"]}/{p["slug"]}/', "product": p}
                for p in member_products
            ]
            html = render_family_page(family["name"], family["slug"], real_members, catalog["categories"], now=now, price_history=price_history)
            write_file(BUILD_DIR / "serie" / family["slug"] / "index.html", html)
            families_written.append(family["slug"])
            print(f"  serie    -> /serie/{family['slug']}/")

            # Private label-variant: grupper denne familiens matchende
            # private_labels.json-oppføringer per kjede, dedupliser på
            # real_product_id (noen kjeder har flere alias-navn for samme
            # ekte produkt, f.eks. Specsavers sin Easyvision Umere/Sential
            # -- begge er Clariti 1 day, vi bygger kun ÉN serieside for de).
            member_id_set = {p["id"] for p in member_products}
            labels_for_family_by_chain: dict[str, dict[str, dict]] = {}
            for label in private_labels:
                if label["real_product_id"] not in member_id_set:
                    continue
                by_product = labels_for_family_by_chain.setdefault(label["chain"], {})
                by_product.setdefault(label["real_product_id"], label)
            for chain, by_product in labels_for_family_by_chain.items():
                if len(by_product) < 2:
                    continue
                matched_labels = list(by_product.values())
                # Korteste slug er (empirisk bekreftet mot alle 11 pilot-
                # familiene) alltid den sfæriske/base-varianten -- brukes
                # som navn/slug for selve serie-siden.
                primary_label = min(matched_labels, key=lambda l: len(l["slug"]))
                pl_members = [
                    {"display_name": label["name"], "href": f'/private-label/{label["slug"]}/', "product": products_by_id[label["real_product_id"]], "label": label}
                    for label in matched_labels
                ]
                pl_html = render_family_page(primary_label["name"], primary_label["slug"], pl_members, catalog["categories"], chain=chain, now=now, price_history=price_history)
                write_file(BUILD_DIR / "serie" / primary_label["slug"] / "index.html", pl_html)
                families_written.append(primary_label["slug"])
                print(f"  serie    -> /serie/{primary_label['slug']}/ ({chain})")

    for slug in GUIDE_CONTENT:
        html = render_guide_page(slug)
        write_file(BUILD_DIR / "guide" / slug / "index.html", html)
        print(f"  guide    -> /guide/{slug}/")

    write_file(BUILD_DIR / "guider" / "index.html", render_guides_index_page())
    print("  guider   -> /guider/")
    for path in lens_news.page_paths():
        write_file(BUILD_DIR / path.strip("/") / "index.html", lens_news.render(path))

    write_file(BUILD_DIR / "personvern" / "index.html", render_privacy_page())
    print("  personvern -> /personvern/")

    write_file(BUILD_DIR / "vilkar" / "index.html", render_terms_page())
    print("  vilkar   -> /vilkar/")

    write_file(BUILD_DIR / "om-oss" / "index.html", render_about_page())
    print("  om oss   -> /om-oss/")

    write_file(BUILD_DIR / "slik-sammenligner-vi-priser" / "index.html", render_pricing_methodology_page())
    print("  metodikk -> /slik-sammenligner-vi-priser/")

    write_file(BUILD_DIR / "slik-matcher-vi-produkter" / "index.html", render_product_matching_page())
    print("  metodikk -> /slik-matcher-vi-produkter/")

    write_file(BUILD_DIR / "redaksjonelle-prinsipper" / "index.html", render_editorial_principles_page())
    print("  metodikk -> /redaksjonelle-prinsipper/")

    write_file(BUILD_DIR / "affiliate-og-finansiering" / "index.html", render_affiliate_disclosure_page())
    print("  metodikk -> /affiliate-og-finansiering/")

    write_file(BUILD_DIR / "meld-feil" / "index.html", render_report_error_page())
    print("  metodikk -> /meld-feil/")

    write_file(BUILD_DIR / "om-produktillustrasjoner" / "index.html", render_illustration_disclaimer_page())
    print("  illustrasjoner -> /om-produktillustrasjoner/")

    write_file(BUILD_DIR / "404.html", render_404_page())
    print("  404      -> /404.html")

    static_src = Path(__file__).parent.parent / "static"
    if static_src.exists():
        static_out = BUILD_DIR / "static"
        shutil.copytree(static_src, static_out, dirs_exist_ok=True)
    # Brukes KUN av update_site_content() rett under -- unngår å måtte
    # gjenta hele familie/private-label-kryssrefererings-logikken der (ville
    # driftet fra hverandre over tid). Havner aldri i data/catalog.json,
    # siden den bygges separat fra lens_products/solution_products direkte.
    catalog["_family_slugs_written"] = families_written
    return catalog


def update_site_content(catalog: dict, now: datetime) -> None:
    """Skriver site_content.json på nytt fra katalogen. lastmod er ÆRLIG (se
    lastmod.py): guider bruker sin redaksjonelle "updated"-dato, alle andre
    sider får ny dato kun når den ferdige HTML-en faktisk har endret seg --
    ikke "i dag" ved hvert bygg."""
    today = now.date().isoformat()
    lens_products = [p for p in catalog["products"] if "category_slug" in p and p["id"] not in PRODUCT_ALIASES]
    solution_products = [p for p in catalog["products"] if "category_slug" not in p]
    solution_categories = sorted({p["solution_category"] for p in solution_products})
    private_labels = json.loads(PRIVATE_LABELS_PATH.read_text(encoding="utf-8"))["labels"] if PRIVATE_LABELS_PATH.exists() else []

    static_paths = list(lens_news.page_paths()) + [
        "/", "/billige-linser-pa-nett/", "/black-friday-kontaktlinser/", "/personvern/", "/om-oss/", "/slik-sammenligner-vi-priser/", "/slik-matcher-vi-produkter/",
        "/redaksjonelle-prinsipper/", "/affiliate-og-finansiering/", "/meld-feil/", "/om-produktillustrasjoner/", "/vilkar/",
    ] + [f"/{cat_slug}/" for cat_slug in solution_categories] + (["/private-label/"] if private_labels else [])
    category_slugs = list(catalog["categories"].keys())
    brand_slugs = sorted({p["brand_slug"] for p in lens_products}) + [
        PRIVATE_LABEL_SUBBRANDS.get(chain, chain).lower() for chain in sorted({label["chain"] for label in private_labels})
    ]
    manufacturer_slugs = list(MANUFACTURERS)
    guide_slugs = list(GUIDE_CONTENT)
    product_paths = {p["id"]: f"/kontaktlinser/{p['brand_slug']}/{p['slug']}/" for p in lens_products}
    solution_paths = {p["id"]: f"/{p['solution_category']}/{p['brand_slug']}/{p['slug']}/" for p in solution_products}
    label_paths = [f"/private-label/{label['slug']}/" for label in private_labels]
    family_paths = [f"/serie/{slug}/" for slug in catalog.get("_family_slugs_written", [])]

    all_paths = (
        static_paths
        + [f"/kontaktlinser/{s}/" for s in category_slugs]
        + [f"/merke/{s}/" for s in brand_slugs]
        + [f"/produsent/{s}/" for s in manufacturer_slugs]
        + ["/guider/"]
        + [f"/guide/{s}/" for s in guide_slugs]
        + list(product_paths.values()) + list(solution_paths.values()) + label_paths + family_paths
    )
    fixed = {f"/guide/{s}/": GUIDE_CONTENT.get(s, {}).get("updated", today) for s in guide_slugs}
    fixed.update({path: article.lastmod for path, article in lens_news.ARTICLES.items()})

    # Datoen prisene sist ble bekreftet (nyeste checked_at) for sider med prisdata.
    def verified_date(products: list[dict]) -> str | None:
        stamps = [o["checked_at"] for p in products for o in p.get("offers", [])]
        return oslo_date(max(stamps)).isoformat() if stamps else None

    by_id = {p["id"]: p for p in catalog["products"]}
    sitewide = verified_date(catalog["products"])
    floors: dict[str, str] = {}

    def set_floor(path: str, value: str | None) -> None:
        if value:
            floors[path] = value

    set_floor("/", sitewide)
    set_floor("/billige-linser-pa-nett/", sitewide)
    set_floor("/black-friday-kontaktlinser/", sitewide)
    for p in lens_products:
        set_floor(product_paths[p["id"]], verified_date([p]))
    for p in solution_products:
        set_floor(solution_paths[p["id"]], verified_date([p]))
    for cat_slug in solution_categories:
        set_floor(f"/{cat_slug}/", verified_date([p for p in solution_products if p["solution_category"] == cat_slug]))
    for s in category_slugs:
        set_floor(f"/kontaktlinser/{s}/", verified_date([p for p in lens_products if p["category_slug"] == s]))
    for s in sorted({p["brand_slug"] for p in lens_products}):
        set_floor(f"/merke/{s}/", verified_date([p for p in lens_products if p["brand_slug"] == s]))
    for chain in sorted({label["chain"] for label in private_labels}):
        real = [by_id[l["real_product_id"]] for l in private_labels if l["chain"] == chain and l["real_product_id"] in by_id]
        set_floor(f"/merke/{PRIVATE_LABEL_SUBBRANDS.get(chain, chain).lower()}/", verified_date(real))
    for label in private_labels:
        real = by_id.get(label["real_product_id"])
        set_floor(f"/private-label/{label['slug']}/", verified_date([real]) if real else None)
    set_floor("/private-label/", sitewide)
    for path in family_paths:  # serie-sider viser laveste pris på tvers av flere produkter
        set_floor(path, sitewide)

    lm = resolve_lastmods(BUILD_DIR, all_paths, today, fixed, floors)

    site_content = {
        "static_pages": [{"path": path, "lastmod": lm[path]} for path in static_paths],
        "categories": [{"slug": s, "lastmod": lm[f"/kontaktlinser/{s}/"]} for s in category_slugs],
        "brands": [{"slug": s, "lastmod": lm[f"/merke/{s}/"]} for s in brand_slugs],
        "manufacturers": [{"slug": s, "lastmod": lm[f"/produsent/{s}/"]} for s in manufacturer_slugs],
        # Guide-oversikten (/guider/) er en indekserbar landingsside for alle guidene og
        # hører hjemme i guide-sitemapen. lastmod er innholds-signaturbasert som for andre sider.
        "guide_index": {"path": "/guider/", "lastmod": lm["/guider/"]},
        "guides": [{"slug": s, "lastmod": lm[f"/guide/{s}/"]} for s in guide_slugs],
        "products": [
            {"brand_slug": p["brand_slug"], "product_slug": p["slug"], "lastmod": lm[product_paths[p["id"]]]}
            for p in lens_products
        ],
        "solutions": [
            {"solution_category": p["solution_category"], "brand_slug": p["brand_slug"], "slug": p["slug"], "lastmod": lm[solution_paths[p["id"]]]}
            for p in solution_products
        ],
        "private_labels": [{"slug": label["slug"], "lastmod": lm[f"/private-label/{label['slug']}/"]} for label in private_labels],
        "product_families": [{"slug": slug, "lastmod": lm[f"/serie/{slug}/"]} for slug in catalog.get("_family_slugs_written", [])],
    }
    SITE_CONTENT_PATH.write_text(json.dumps(site_content, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    catalog_path = Path(sys.argv[1]) if len(sys.argv) > 1 else CATALOG_PATH
    print(f"Bygger sider fra {catalog_path} ...")

    now = datetime.now(timezone.utc)
    catalog = build(catalog_path, now)

    print("Oppdaterer site_content.json ...")
    update_site_content(catalog, now)

    print("Regenererer sitemap ...")
    import generate_sitemap
    import os
    os.chdir(Path(__file__).parent.parent)
    generate_sitemap.main()

    print("Ferdig.")
