"""Isolated outbound navigation guard, using the generated current site.

No request is continued: every local file and synthetic destination is
fulfilled from memory/disk, and every other network request is aborted.
This is a frontend contract test, not live edge/affiliate reconciliation.
"""
import html
import json
import mimetypes
from pathlib import Path
from urllib.parse import urlsplit

from bs4 import BeautifulSoup

ORIGIN = 'https://fixture.invalid'
MERCHANT = 'https://merchant.invalid'
PRODUCT = '/kontaktlinser/biotrue/biotrue-oneday-30-pack/'
CARE = '/linsevaeske/biotrue-solution/biotrue-300-ml/'
BRAND = '/merke/biotrue/'
GUIDE = '/guide/hva-koster-kontaktlinser/'


def _fixture(root, path):
    """Change only the outgoing URL strings; retain all production JS/attrs."""
    markup = (root / path.strip('/') / 'index.html').read_text()
    dom = BeautifulSoup(markup, 'html.parser')
    assert not dom.select('link[rel~=prefetch], link[rel~=prerender], script[type=speculationrules]')
    anchors = dom.select('a[data-retailer]')
    if not anchors:
        return markup, {}, None
    assert all(a.get('target') == '_blank' for a in anchors)
    qualified = [a for a in anchors if a.get('data-affiliate') == '1']
    assert len({a['data-retailer'] for a in qualified}) >= 2
    route_retailer = next((a['data-retailer'] for a in qualified
                          if a['data-retailer'] == 'Lensway'), qualified[0]['data-retailer'])
    targets = {}
    for a in anchors:
        seller = a['data-retailer']
        if seller == route_retailer:
            targets[a['href']] = '/go/synthetic-offer'
        else:
            targets[a['href']] = f'{MERCHANT}/purchase/{len(targets) + 1}'
    data = dom.select_one('#qty-offers-data')
    if data:
        for offer in json.loads(data.text):
            if offer['url'] not in targets:
                targets[offer['url']] = ('/go/synthetic-offer' if offer['retailer'] == route_retailer
                                           else f'{MERCHANT}/purchase/{len(targets) + 1}')
    for old, new in sorted(targets.items(), key=lambda pair: -len(pair[0])):
        markup = markup.replace(html.escape(old, quote=True), new).replace(old, new)
        markup = markup.replace(old.replace('&', '\\u0026'), new)
    fixture = BeautifulSoup(markup, 'html.parser')
    assert all(a['href'] in targets.values() for a in fixture.select('a[data-retailer]'))
    if data:
        assert all(o['url'] in targets.values()
                   for o in json.loads(fixture.select_one('#qty-offers-data').text))
    # Ensure the attribute contract survived substitution exactly.
    def contract(a):
        return (a.get('data-retailer'), a.get('data-affiliate'), a.get('rel'), a.get('target'))
    assert [contract(a) for a in anchors] == [contract(a) for a in fixture.select('a[data-retailer]')]
    return markup, targets, route_retailer


def _events(page):
    return page.evaluate("""() => (window.dataLayer || []).filter(e => e && e.event === 'outbound_click')
        .map(e => ({retailer:e.retailer, affiliate:e.affiliate}))""")


def review_outbound_navigation(pw, root: Path, out: Path):
    """Mouse, keyboard and actual touch; verify zero passive outbound navigation."""
    root = root.resolve()
    fixtures = {}
    original_targets = set()
    for path in (PRODUCT, CARE, BRAND, GUIDE, '/'):
        markup, targets, retailer = _fixture(root, path)
        fixtures[path] = (markup, retailer)
        original_targets.update(targets)
    # Existing search index is local and internal-only. Never follow a purchase URL here.
    index = json.loads((root / 'data/search-index.json').read_text())
    assert index and all(row['href'].startswith('/') and
                         not row['href'].startswith(('/go/', '//')) for row in index)
    report = []
    # DNS is disabled in addition to mandatory context-level interception.
    browser = pw.chromium.launch(args=['--host-resolver-rules=MAP * ~NOTFOUND',
                                      '--disable-background-networking'])
    try:
        for mode, width, touch in [('mouse', 1440, False), ('keyboard', 1440, False),
                                   ('touch', 390, True)]:
            context = browser.new_context(viewport={'width': width, 'height': 900},
                                          has_touch=touch, is_mobile=touch,
                                          service_workers='block')
            nav, bad, page_errors = [], [], []
            def intercept(route):
                request = route.request
                parsed = urlsplit(request.url)
                path = parsed.path
                if parsed.netloc == 'merchant.invalid' or (
                        parsed.netloc == 'fixture.invalid' and path.startswith('/go/')):
                    if not ((path == '/go/synthetic-offer' or
                             (parsed.netloc == 'merchant.invalid' and path.startswith('/purchase/')))
                            and request.method == 'GET' and request.resource_type == 'document'):
                        bad.append('not an intentional synthetic document navigation')
                    nav.append((path, request.method, request.resource_type))
                    return route.fulfill(status=200, content_type='text/html',
                                         body='<title>Offline destination</title><p>Synthetic checkout.</p>')
                if parsed.netloc == 'fixture.invalid':
                    if path in fixtures:
                        return route.fulfill(status=200, content_type='text/html',
                                             body=fixtures[path][0])
                    if request.resource_type != 'document':
                        file = (root / path.lstrip('/')).resolve()
                        if file.is_relative_to(root) and file.is_file():
                            return route.fulfill(status=200, path=str(file),
                                                 content_type=mimetypes.guess_type(file.name)[0]
                                                 or 'application/octet-stream')
                # Same-origin /go/ or external purchase attempts without deliberate synthetic
                # activation must never bypass the mock; GTM and all third-party resources blocked.
                if request.url in original_targets or request.resource_type in ('document', 'fetch', 'xhr', 'ping'):
                    bad.append(f'unexpected blocked {request.resource_type}')
                return route.abort()
            context.route('**/*', intercept)
            try:
                page = context.new_page()
                page.on('pageerror', lambda _: page_errors.append('pageerror'))
                def open_path(path):
                    page.goto(ORIGIN + path, wait_until='domcontentloaded')
                    reject = page.locator('#consent-reject')
                    if reject.count() and reject.is_visible():
                        reject.click()
                    page.wait_for_timeout(250)
                def zero(stage):
                    assert not nav and not _events(page) and not bad, (mode, stage, len(nav), bad)
                def activate(element):
                    if mode == 'keyboard':
                        element.focus()
                        element.press('Enter')
                    elif touch:
                        element.tap()
                    else:
                        element.click()
                print('OUTBOUND test mode:', mode, flush=True)
                open_path(BRAND)
                zero('brand-render')
                card = page.locator(f'a.product-tile-cta[href="{PRODUCT}"]').first
                assert card.count() == 1
                if not touch:
                    card.hover()
                    card.focus()
                page.wait_for_timeout(200)
                zero('card-hover-focus')
                activate(card)
                page.wait_for_url(ORIGIN + PRODUCT, wait_until='domcontentloaded')
                assert urlsplit(page.url).path == PRODUCT
                zero('card-internal-navigation')
                print('OUTBOUND internal card PASS:', mode, flush=True)
                for path in (PRODUCT, CARE):
                    if path != PRODUCT:
                        open_path(path)
                    assert page.locator('a[data-retailer]').count()
                    for a in page.locator('a[data-retailer]').all():
                        if a.is_visible() and not touch:
                            a.hover()
                            a.focus()
                    page.wait_for_timeout(200)
                    zero('offer-hover-focus')
                    for quantity in ('2', '4', '10', '1'):
                        button = page.locator(f'[data-qty="{quantity}"]').first
                        if button.count() and button.is_visible():
                            button.click()
                    chip = page.locator('#ship-chip')
                    if chip.count() and chip.is_visible():
                        chip.click()
                        chip.click()
                    page.wait_for_timeout(200)
                    zero('quantity-and-shipping')
                    route_seller = fixtures[path][1]
                    # retailer attribute is on the anchor itself, not its descendants.
                    routed = page.locator(f'a.offer-card[data-retailer="{route_seller}"]').first
                    direct = page.locator('a.offer-card[data-affiliate="1"][href^="https://merchant.invalid/"]').first
                    winner = page.locator('#winner-band-link')
                    for link, kind in ((routed, 'route'), (direct, 'fallback'), (winner, 'winner')):
                        assert link.count() and link.is_visible()
                        href = link.get_attribute('href')
                        assert href.startswith(('/go/synthetic-', MERCHANT + '/purchase/'))
                        expected = {'retailer': link.get_attribute('data-retailer'),
                                    'affiliate': link.get_attribute('data-affiliate') == '1'}
                        n, e = len(nav), len(_events(page))
                        with context.expect_page() as popup:
                            activate(link)
                        destination = popup.value
                        destination.wait_for_load_state('domcontentloaded')
                        page.wait_for_timeout(100)
                        assert len(nav) == n + 1 and nav[-1] == (urlsplit(href).path, 'GET', 'document')
                        assert len(_events(page)) == e + 1 and _events(page)[-1] == expected
                        assert urlsplit(destination.url).path == urlsplit(href).path
                        assert urlsplit(page.url).path == path and not bad
                        destination.close()
                        report.append({'mode': mode, 'width': width, 'surface': path,
                                       'activation': kind, 'synthetic_get': 1, 'local_event': 1})
                    print('OUTBOUND product surface PASS:', mode, path, flush=True)
                    nav.clear()
                open_path(GUIDE)
                zero('guide-render')
                search = page.locator('.search-input:visible').first
                search.fill('Biotrue ONEday 30-pack')
                matches = page.locator('.search-suggestion:visible')
                matches.first.wait_for()
                hrefs = matches.evaluate_all('(els)=>els.map(e=>e.getAttribute("href"))')
                assert PRODUCT in hrefs and all(h.startswith('/') and not h.startswith(('/go/', '//')) for h in hrefs)
                zero('search-suggestions')
                if mode == 'keyboard':
                    for _ in range(hrefs.index(PRODUCT) + 1):
                        search.press('ArrowDown')
                    search.press('Enter')
                else:
                    activate(page.locator(f'.search-suggestion:visible[href="{PRODUCT}"]').first)
                page.wait_for_url(ORIGIN + PRODUCT, wait_until='domcontentloaded')
                assert urlsplit(page.url).path == PRODUCT
                zero('search-internal-navigation')
                report.append({'mode': mode, 'width': width, 'passive_navigation': 'pass',
                               'search_index_rows': len(index), 'unexpected_requests': 0,
                               'page_errors': len(page_errors)})
                assert not page_errors
            finally:
                context.close()
    finally:
        browser.close()
    (out / 'outbound-navigation.json').write_text(json.dumps(report, indent=2))
    print('OUTBOUND NAVIGATION PASS:', json.dumps(report))
    return report
