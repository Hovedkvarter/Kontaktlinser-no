"""
ingest_feed.py

Leser inn affiliate-feeds (Adtraction, Partner-ads, Awin, ...) og normaliserer
dem til det delte Offer-skjemaet i offer.py.

En feed-fil fra én forhandler inneholder normalt MANGE produkter for et
merke, ikke bare ett. Derfor matches hver rad mot et internt produkt-id via
en SKU/produktnummer-oppslagstabell (product_matching.json, lastet av
build_catalog.py og gitt inn som `product_match`). En rad hvis SKU ikke
finnes i oppslagstabellen blir ALDRI limt til et produkt basert på gjetning
(f.eks. "det er det eneste Acuvue-produktet i feeden") - den hoppes over.

reconcile() beregner deretter is_lowest per produkt-id fra tilbud som
faktisk er på lager og ikke utdaterte -- det er DEN ENESTE tingen som skal
utløse mint-fargen ("lavest pris") på siden. Sett aldri is_lowest manuelt.
"""

from dataclasses import asdict
from datetime import datetime, timezone
from typing import Optional
import csv
import io
import json
import re
import time
from decimal import Decimal, InvalidOperation
from urllib.robotparser import RobotFileParser
from bs4 import BeautifulSoup
from urllib.parse import urlsplit, unquote, quote

import requests

from offer import Offer, mark_staleness, compute_shipping_nok

LICENSED_IMAGE_SOURCES = {"affiliate_feed", "manufacturer_kit"}


def _resolve_product_ids(product_match: dict, sku: Optional[str]) -> list[str]:
    """product_matching.json sin verdi er normalt en enkelt product_id-streng,
    men kan også være en liste -- brukt der to produkter i katalogen (f.eks.
    "Focus Dailies" og "Dailies All Day Comfort", samme fysiske vare under to
    navn, bekreftet 2026-08-27) begge skal vise SAMME feed-tilbud. Én rad
    matcher da til flere produkt-id-er i stedet for å måtte dupliseres i
    feeden (som ikke finnes to ganger der)."""
    if not sku:
        return []
    match = product_match.get(sku)
    if match is None:
        return []
    return match if isinstance(match, list) else [match]


def map_adtraction_row(row: dict, product_match: dict[str, str], retailer_cfg: dict) -> list[Offer]:
    """Adtraction sin faktiske eksport er et Google Shopping-formatert feed
    (id/title/link/image_link/price/availability/brand osv.) -- bekreftet mot
    ekte feed fra ExtraOptical 2026-08-12, IKKE den samme kolonnestrukturen
    som ble gjettet før noen ekte avtale fantes. 'link' er allerede den
    ferdige affiliate-trackinglenken (Adtraction sin egen domain, med
    butikkens url som et parameter i den), ikke butikkens rå produkt-url --
    limes rett inn som Offer.url uten videre bearbeiding. 'price' har
    valutakode som suffiks (f.eks. "495 NOK").

    Delt mapper for ALLE Adtraction-forhandlere (ExtraOptical, Apotekhjem,
    ...) siden det er samme feed-format uansett annonsør -- retailer/frakt
    hentes fra retailer_cfg (display_name/shipping fra sources_config.json)
    i stedet for å hardkodes, siden en samle-feed for flere forhandlere
    aldri finnes her (én Adtraction-feed = én forhandler, id-navnerommet
    er IKKE delt på tvers av forhandlere -- derfor også egen
    product_matching-nøkkel per forhandler, se sources_config.json sin
    'network'-verdi for hver)."""
    sku = row.get("id")
    product_ids = _resolve_product_ids(product_match, sku)
    if not product_ids:
        return []  # ukjent produkt - hopp over i stedet for å gjette

    price_text = row.get("sale_price") or row.get("price") or ""
    price_match = re.search(r"[\d.,]+", price_text)
    if not price_match:
        return []

    try:
        price_nok = float(price_match.group().replace(",", "."))
        checked_at = datetime.now(timezone.utc).isoformat()
        shipping_policy = retailer_cfg.get("shipping")
        return [mark_staleness(Offer(
            retailer=retailer_cfg["display_name"],
            brand="",  # settes av build_catalog.py fra products_meta etter matching
            source="affiliate_feed",
            network="adtraction",
            price_nok=price_nok,
            shipping_nok=compute_shipping_nok(price_nok, shipping_policy),
            shipping_policy=shipping_policy,
            url=row["link"],
            in_stock=row.get("availability") == "in_stock",
            checked_at=checked_at,
            image_url=row.get("image_link") or None,
            image_source="affiliate_feed" if row.get("image_link") else "unlicensed",
            product_id=product_id,
        )) for product_id in product_ids]
    except (KeyError, ValueError):
        return []  # logg og hopp over feilformede rader i stedet for å publisere feil data


def _brilleland_nok(text: str | None) -> Decimal | None:
    """Strict NOK amount; no guessing from malformed text."""
    if not text:
        return None
    match = re.fullmatch(r"([0-9]+(?:[.,][0-9]{1,2})?)\s*(?:NOK|kr)", text.replace("\u00a0", "").replace(" ", "").strip(), re.I)
    if not match:
        return None
    try:
        value = Decimal(match[1].replace(",", "."))
        return value if value > 0 else None
    except InvalidOperation:
        return None


def parse_brilleland_listing_prices(html: str) -> dict[str, Decimal]:
    """Observed price on public product cards, keyed by exact merchant URL."""
    result = {}
    for card in BeautifulSoup(html, "html.parser").select("article.product-block-outer"):
        link = card.select_one("a[href]")
        if not link:
            continue
        path = link["href"]
        if not re.fullmatch(r"/kontaktlinser/[^/]+/[A-Z0-9]{8,}", path):
            continue
        prices = card.select('[data-t^="price-"]')
        if len(prices) == 1 and prices[0].get("data-t") == "price-original":
            current = prices[0]
        else:
            sale = [p for p in prices if p.get("data-t") in {"price-sale", "price-discounted"}]
            if len(sale) != 1 or len(prices) != 2:
                continue
            current = sale[0]
        price = _brilleland_nok(current.get_text(strip=True))
        if price is not None:
            result["https://www.brilleland.no" + path] = price
    return result


def fetch_brilleland_public_prices() -> dict[str, Decimal]:
    """Bounded, read-only daily audit of the merchant's public lens listing.
    No affiliate tracking requests, no redirects, no customer data.
    """
    origin = "https://www.brilleland.no"
    agent = "kontaktlinser.no-feedbot/1.0"
    headers = {"User-Agent": agent}
    prices = {}
    try:
        robots = requests.get(origin + "/robots.txt", headers=headers, timeout=8, allow_redirects=False)
        if robots.status_code != 200:
            return {}
        parser = RobotFileParser()
        parser.parse(robots.text.splitlines())
        delay = max(3, parser.crawl_delay(agent) or 0)
        for page in range(1, 5):
            path = "/kontaktlinser" + ("" if page == 1 else f"?page={page}")
            target = origin + path
            if not parser.can_fetch(agent, target):
                break
            time.sleep(delay)
            resp = requests.get(target, headers=headers, timeout=12, allow_redirects=False)
            if resp.status_code != 200:
                break
            found = parse_brilleland_listing_prices(resp.text)
            if not found or set(found) <= set(prices):
                break
            prices.update(found)
            if len(found) < 24:
                break
    except requests.RequestException:
        pass
    print(f"  [Brilleland price audit] {len(prices)} public product prices observed; no affiliate clicks")
    return prices


def choose_brilleland_price(row: dict, retailer_cfg: dict) -> dict | None:
    """Select only a feed price supported by public evidence; regular price
    is the conservative fallback if the listing cannot be observed.
    """
    if not retailer_cfg.get("public_price_verification"):
        return row
    sku = row.get("id")
    regular = _brilleland_nok(row.get("price"))
    sale = _brilleland_nok(row.get("sale_price"))
    link = row.get("link", "")
    target = next((unquote(part[4:]) for part in link.split("&") if part.startswith("url=")), "")
    observed = retailer_cfg.get("_public_prices", {}).get(target)
    if observed is not None:
        if regular is not None and observed == regular:
            if sale is not None and sale < regular:
                print(f"  [Brilleland price audit] SKU {sku}: unverified feed discount ignored")
            return dict(row, sale_price="")
        if sale is not None and regular is not None and sale <= regular and observed == sale:
            return row
        print(f"  [Brilleland price audit] SKU {sku}: held; public price differs from feed")
        return None
    if sku in retailer_cfg.get("price_holds", {}):
        print(f"  [Brilleland price audit] SKU {sku}: held pending verified feed price")
        return None
    if regular is None:
        return None
    if sale is not None and sale < regular:
        print(f"  [Brilleland price audit] SKU {sku}: unverified feed discount ignored")
    return dict(row, sale_price="")


def map_brilleland_row(row: dict, product_match: dict, retailer_cfg: dict) -> list[Offer]:
    """Correct a verified stale destination without changing affiliate parameters.

    Only a documented old destination (or its changing eight-hex suffix) is
    replaced for the same SKU. A future feed URL wins.
    """
    correction = retailer_cfg.get("destination_corrections", {}).get(row.get("id"))
    link = row.get("link", "")
    hold = retailer_cfg.get("destination_holds", {}).get(row.get("id"))
    if hold:
        destination = next((unquote(part[4:]) for part in link.split("&") if part.startswith("url=")), "")
        status = "unchanged broken destination" if destination == hold["old_url"] else "changed; identity review required"
        print(f"  [Brilleland URL] SKU {row.get('id')}: temporarily withheld ({status})")
        return []
    if correction and urlsplit(link).hostname == "to.brilleland.no":
        parts = link.split("&")
        for i, part in enumerate(parts):
            if not part.startswith("url="):
                continue
            target_old = unquote(part[4:])
            prefix = correction.get("old_hash_prefix")
            if (target_old == correction["old_url"] or
                    (prefix and re.fullmatch(re.escape(prefix) + r"[0-9a-f]{8}/", target_old))):
                target = correction["new_url"]
                parts[i] = "url=" + (target if part[4:].startswith("https://") else quote(target, safe=""))
                row = dict(row, link="&".join(parts))
                print(f"  [Brilleland URL] SKU {row.get('id')}: temporary correction still needed")
                break
            if target_old == correction["new_url"]:
                print(f"  [Brilleland URL] SKU {row.get('id')}: feed now supplies verified destination")
            else:
                print(f"  [Brilleland URL] SKU {row.get('id')}: feed destination changed; review identity (no override)")
            break
    if row.get("id") not in product_match:
        return []
    selected = choose_brilleland_price(row, retailer_cfg)
    return map_adtraction_row(selected, product_match, retailer_cfg) if selected is not None else []


def map_partner_ads_row(row: dict, product_match: dict[str, str], retailer_cfg: dict) -> list[Offer]:
    """Juster feltnavn til Partner-ads sine faktiske eksport-kolonner.
    Forventer en 'produktnummer'-kolonne som finnes i product_match.
    retailer_cfg er ubrukt her -- Partner-ads er en samle-feed med egen
    'shop'-kolonne per rad, retailer-navnet kommer derfra, ikke fra config."""
    sku = row.get("produktnummer")
    product_ids = _resolve_product_ids(product_match, sku)
    if not product_ids:
        return []

    try:
        return [mark_staleness(Offer(
            retailer=row["shop"],
            brand="",
            source="affiliate_feed",
            network="partner-ads",
            price_nok=float(row["pris"]),
            shipping_nok=float(row.get("frakt", 0) or 0),
            url=row["link"],
            in_stock=row.get("lager", "yes") == "yes",
            checked_at=row["oppdatert"],
            image_url=row.get("bilde_url") or None,
            image_source="affiliate_feed" if row.get("bilde_url") else "unlicensed",
            product_id=product_id,
        )) for product_id in product_ids]
    except (KeyError, ValueError):
        return []


def map_tradedoubler_row(product: dict, product_match: dict[str, str], retailer_cfg: dict) -> list[Offer]:
    """Delt mapper for ALLE Tradedoubler-forhandlere (Shopping4net, Lenson,
    Lensway, ...) -- samme feed-format uansett annonsør. Hvert 'produkt' er
    et nøstet JSON-objekt (offers[0] med pris/lenke/lagerstatus,
    categories[] med full kategoristi, productImage.url), ikke en flat
    CSV-rad -- se load_tradedoubler_feed() for selve HTTP/paginering-delen.

    Filtrerer ALLTID på kategoristi her, ikke bare i søket som henter
    feeden (q=... i feed_url er et uverifisert/udokumentert søkefilter,
    Tradedoubler sitt API har ingen dokumentert kategori-parameter) --
    dette er sikkerhetsnettet mot at et løst relatert produkt noensinne
    limes inn som en linse/væske ved en feiltakelse. Gyldige kategoristi-
    prefikser er FORHANDLER-SPESIFIKKE (retailer_cfg["category_prefixes"])
    siden hver Tradedoubler-annonsør setter sin egen taksonomi -- Shopping4net
    bruker "Kontaktlinser >"/"Apotek > ...", Lenson bruker "Kontaktlinser >"/
    "Tilbehør", Lensway bruker "Linser >"/"Tilbehør" (bekreftet ulikt
    2026-08-29 -- Lensway selger i tillegg briller/solbriller under helt
    andre kategorier, som MÅ filtreres bort her).

    offers[0].sourceProductId brukes som SKU-nøkkel i product_matching.json
    (Tradedoubler sin egen, stabile produktkode -- mer robust enn Adtraction
    sin navnebaserte 'id'). Rader der feedens EGET navn og URL/produktkode
    motsier hverandre på pakningsstørrelse (f.eks. ReNu Multipurpose '360 ml'
    med produktkode/URL som sier '355ml'), eller der vi sporer FLERE
    pakningsstørrelser av samme produktnavn uten at feeden skiller dem
    (f.eks. bare 'Biofinity XR' uten 3-/6-pack-angivelse), er bevisst IKKE
    tatt med i product_matching -- samme prinsipp som Adtraction-feeden."""
    categories = [c.get("name", "") for c in product.get("categories", [])]
    category_prefixes = tuple(retailer_cfg["category_prefixes"])
    if not any(c.startswith(category_prefixes) for c in categories):
        return []

    offers = product.get("offers") or []
    if not offers:
        return []
    offer = offers[0]
    sku = offer.get("sourceProductId")
    product_ids = _resolve_product_ids(product_match, sku)
    if not product_ids:
        return []

    price_history = offer.get("priceHistory") or []
    if not price_history:
        return []
    try:
        price_nok = float(price_history[0]["price"]["value"])
    except (KeyError, ValueError, TypeError):
        return []

    image_url = (product.get("productImage") or {}).get("url") or None
    checked_at = datetime.now(timezone.utc).isoformat()
    shipping_policy = retailer_cfg.get("shipping")
    # Retailers may use different free-shipping thresholds by department.
    for prefix, policy in retailer_cfg.get("shipping_by_category", {}).items():
        if any(category.startswith(prefix) for category in categories):
            shipping_policy = policy
            break
    # Ulike Tradedoubler-annonsører formaterer dette feltet ulikt -- bekreftet
    # 2026-08-29: Shopping4net sier "in_stock"/"out_of_stock" (understrek,
    # små bokstaver), Lenson/Lensway sier "In stock" (mellomrom, stor
    # forbokstav). Normaliserer i stedet for å sammenligne mot én hardkodet
    # streng -- den opprinnelige eksakte sammenligningen viste ALLE Lenson/
    # Lensway-tilbud som utsolgt ved første forsøk, siden "In stock" != "in_stock".
    availability = (offer.get("availability") or "").strip().lower().replace(" ", "_")
    return [mark_staleness(Offer(
        retailer=retailer_cfg["display_name"],
        brand="",  # settes av build_catalog.py fra products_meta etter matching
        source="affiliate_feed",
        network="tradedoubler",
        price_nok=price_nok,
        shipping_nok=compute_shipping_nok(price_nok, shipping_policy),
        shipping_policy=shipping_policy,
        url=offer.get("productUrl"),
        in_stock=availability == "in_stock",
        checked_at=checked_at,
        image_url=image_url,
        image_source="affiliate_feed" if image_url else "unlicensed",
        product_id=product_id,
    )) for product_id in product_ids]


NETWORK_MAPPERS = {
    "adtraction": map_adtraction_row,
    "adtraction_apotekhjem": map_adtraction_row,
    "adtraction_interoptik": map_adtraction_row,
    "adtraction_brilleland": map_brilleland_row,
    "partner-ads": map_partner_ads_row,
}


def _load_feed_rows(rows: csv.DictReader, network: str, product_match: dict[str, str], source_label: str, retailer_cfg: dict) -> list[Offer]:
    mapper = NETWORK_MAPPERS[network]
    offers = []
    skipped = 0
    total = 0
    brilleland_legacy = 0
    brilleland_verified_new = 0
    for row in rows:
        total += 1
        if network == "adtraction_brilleland" and row.get("id") in product_match:
            # Observe source URLs, before any correction; never request tracking URLs.
            target = next((unquote(p[4:]) for p in row.get("link", "").split("&") if p.startswith("url=")), "")
            if re.fullmatch(r"https://www\.brilleland\.no/kontaktlinser/[^/]+/[^/]+/", target):
                brilleland_legacy += 1
            elif target and target == retailer_cfg.get("destination_corrections", {}).get(row.get("id"), {}).get("new_url"):
                brilleland_verified_new += 1
        row_offers = mapper(row, product_match, retailer_cfg)
        if row_offers:
            offers.extend(row_offers)
        else:
            skipped += 1
            if network == "adtraction_brilleland" and row.get("id") in product_match and "_withheld_skus" in retailer_cfg:
                retailer_cfg["_withheld_skus"].append(row["id"])
    if network == "adtraction_brilleland":
        print(f"  [Brilleland URL] Raw feed: {brilleland_legacy} matched rows using legacy URL format; "
              f"{brilleland_verified_new} already use a verified replacement. No affiliate clicks performed.")
    if total == 0:
        # Skiller seg bevisst fra "alle rader hoppet over" (skipped == total,
        # men total > 0) under -- 0 rader i det hele tatt betyr feeden kom
        # tilbake TOM (f.eks. et midlertidig tomt 200-svar fra leverandøren),
        # ikke at produktkatalogen vår ikke traff noe i en ellers fylt feed.
        # Fanget i praksis 2026-09-19: Extra Optical-feeden ga 0 rader i én
        # kjøring uten noen feilmelding, siden en tom feed ikke er et HTTP-
        # eller parse-avvik -- kun synlig ved å faktisk telle radene.
        print(f"  [{network}] ADVARSEL: {source_label} returnerte 0 rader totalt (mulig midlertidig tom feed hos leverandøren)")
    elif skipped:
        print(f"  [{network}] {skipped} rad(er) i {source_label} kunne ikke matches til et kjent produkt")
    return offers


def load_feed(path: str, network: str, product_match: dict[str, str], retailer_cfg: dict) -> list[Offer]:
    with open(path, newline="", encoding="utf-8") as f:
        return _load_feed_rows(csv.DictReader(f), network, product_match, path, retailer_cfg)


def load_feed_url(url: str, network: str, product_match: dict[str, str], retailer_cfg: dict) -> list[Offer]:
    """Henter en feed direkte over HTTP i stedet for fra en lokal fil --
    brukes for ekte affiliate-feeds som skal hentes ferske ved hver bygging
    (live pris/lager-data), ikke en fil noen har lastet ned og kan glemme å
    oppdatere. Feiler hentingen, publiseres ingen tilbud fra denne feeden
    denne runden -- IKKE gjenbruk gårsdagens data stille."""
    try:
        resp = requests.get(url, headers={"User-Agent": "kontaktlinser.no-feedbot/1.0"}, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"  [{network}] klarte ikke å hente feed fra URL: {e}")
        return []
    if network == "adtraction_brilleland" and retailer_cfg.get("public_price_verification"):
        # Share only the runtime hold list with build_catalog's dropout guard.
        retailer_cfg["_withheld_skus"] = []
        retailer_cfg = dict(retailer_cfg, _public_prices=fetch_brilleland_public_prices())
    return _load_feed_rows(csv.DictReader(io.StringIO(resp.text)), network, product_match, url, retailer_cfg)


def _load_tradedoubler_query(url: str, product_match: dict[str, str], retailer_cfg: dict) -> tuple[list[Offer], int]:
    """Henter ALLE sider for ETT søk (q=...) i Tradedoubler sin paginerte
    JSON-API. url skal IKKE inneholde et eget ;page=-segment -- det settes
    her per side, rett før ?token=... (Tradedoubler sitt matrix-parameter-
    format). Henter side for side til en side returnerer færre produkter enn
    pageSize (siste side), med et hardt tak på 20 sider (2000 produkter) som
    sikkerhetsnett mot en uendelig løkke hvis APIet oppfører seg uventet."""
    if "?" not in url:
        print(f"  [tradedoubler] uventet feed_url-format (mangler ?token=): {url}")
        return [], 0
    base, token_part = url.split("?", 1)

    offers: list[Offer] = []
    skipped = 0
    page = 1
    while page <= 20:
        page_url = f"{base};page={page}?{token_part}"
        try:
            resp = requests.get(page_url, headers={"User-Agent": "kontaktlinser.no-feedbot/1.0"}, timeout=30)
            resp.raise_for_status()
            data = resp.json()
        except (requests.RequestException, ValueError) as e:
            print(f"  [tradedoubler] klarte ikke å hente side {page} av {url}: {e}")
            break
        products = data.get("products", [])
        for product in products:
            product_offers = map_tradedoubler_row(product, product_match, retailer_cfg)
            if product_offers:
                offers.extend(product_offers)
            else:
                skipped += 1
        if len(products) < 100:
            break
        page += 1
    return offers, skipped


def load_tradedoubler_feed(urls: list[str], product_match: dict[str, str], retailer_cfg: dict) -> list[Offer]:
    """Shopping4Net sin feed dekkes ikke av ETT søk -- q=kontaktlinser og
    q=øyedråper gir DELVIS overlappende, men ikke identiske, treffsett
    (Tradedoubler sitt q-filter er et uverifisert/udokumentert
    relevanssøk, ingen ekte kategori-parameter er funnet). Henter derfor
    flere søk (urls) og slår sammen -- samme produkt kan dukke opp i mer enn
    ett søk, så resultatet dedupliseres på product_id til slutt (siste
    treff vinner; prisen er uansett identisk siden det er samme rad i
    Tradedoubler sin database uansett hvilket søk som fant den). Lenson og
    Lensway sine kataloger er derimot små nok til å hentes med ETT
    usøkt/upaginert-filtrert kall (ren sideinndeling, ingen q=) -- urls har
    da bare ett element."""
    all_offers: list[Offer] = []
    total_skipped = 0
    for url in urls:
        offers, skipped = _load_tradedoubler_query(url, product_match, retailer_cfg)
        all_offers.extend(offers)
        total_skipped += skipped
    if total_skipped:
        print(f"  [tradedoubler] {total_skipped} produkt-forekomst(er) matchet ikke et kjent produkt eller falt utenfor sporet kategori")

    deduped: dict[str, Offer] = {}
    for offer in all_offers:
        deduped[offer.product_id] = offer
    return list(deduped.values())


def pick_product_image(offers: list[Offer]) -> Optional[str]:
    """Én produktside har ett bilde, ikke ett per forhandler. Velg det første
    lisensierte bildet blant tilbudene - scrapede tilbud har image_source
    'unlicensed' og blir aldri valgt her, uansett hvor fint bildet ser ut."""
    for o in offers:
        if o.image_source in LICENSED_IMAGE_SOURCES and o.image_url:
            return o.image_url
    return None


def _pick_lowest(eligible: list[Offer]) -> Offer | None:
    """Velger ÉN vinner blant tilbud på lager og ikke utdaterte, ved eksakt
    lik totalpris (2026-08-18, etter avtale med brukeren):
    1) foretrekk et tilbud vi har en affiliate-avtale med (source ==
       "affiliate_feed") fremfor et vi ikke har,
    2) blant flere med avtale, velg den med best provisjon for oss -- IKKE
       implementert ennå, kun Extra Optical har avtale i dag, så det finnes
       ingenting å sammenligne. Bygges når en to. avtale finnes.
    Prisen er identisk for kunden i alle disse tilfellene uansett -- regelen
    avgjør kun hvem som får "Lavest pris"-merket når det ikke er noen reell
    prisforskjell å vise frem. Se disclosure-teksten på produktsidene."""
    if not eligible:
        return None
    lowest_total = min(o.price_nok + o.shipping_nok for o in eligible)
    tied = [o for o in eligible if o.price_nok + o.shipping_nok == lowest_total]
    if len(tied) == 1:
        return tied[0]
    with_deal = [o for o in tied if o.source == "affiliate_feed"]
    return with_deal[0] if with_deal else tied[0]


def reconcile(product_id_to_offers: dict[str, list[Offer]]) -> dict:
    """Beregner is_lowest per produkt basert KUN på tilbud som er på lager og
    ikke utdaterte. Et utdatert eller utsolgt tilbud kan aldri "vinne" mint-
    merket, selv om tallet er lavest -- å vise mint på en pris kunden ikke
    faktisk kan få er nøyaktig den feilen denne pipelinen skal forhindre."""
    result = {}
    for product_id, offers in product_id_to_offers.items():
        eligible = [o for o in offers if o.in_stock and not o.is_stale]
        winner = _pick_lowest(eligible)
        for o in offers:
            o.is_lowest = winner is not None and o is winner
        result[product_id] = [asdict(o) for o in offers]
    return result


if __name__ == "__main__":
    # Se build_catalog.py for faktisk sammenkobling av feeds, scraping og
    # produktkatalog. Denne filen er kun normaliserings- og beregningslaget.
    pass
