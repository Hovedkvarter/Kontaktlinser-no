"""Explicit NO presentation rules. Feed IDs, offers and matching remain intact."""
from html import escape

# Same physical product and pack, confirmed in product_matching.json.
PRODUCT_ALIASES = {'dailies-all-day-comfort-90pk': 'focus-dailies-90pk'}
ALIAS_PATHS = {'/kontaktlinser/dailies/dailies-all-day-comfort-90-pack/':
               '/kontaktlinser/dailies/focus-dailies-90-pack/'}
REVIEWED_PRODUCTS = {'focus-dailies-90pk', 'dailies-aquacomfort-plus-90pk',
                     'dailies-total1-180pk', 'everclear-ultimate1-30pk'}

def alias_page(target):
    url = 'https://kontaktlinser.no' + target
    return f'''<!doctype html><html lang="nb"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Focus Dailies All Day Comfort 90-pack</title>
<link rel="canonical" href="{escape(url)}">
<meta http-equiv="refresh" content="0;url={escape(target)}">
</head><body><p>Vi har samlet produktet på én side.</p>
<a href="{escape(target)}">Focus Dailies All Day Comfort 90-pack – sammenlign priser</a></body></html>'''


def render_pack_comparison(product, products_by_id, now, reconcile, find_siblings, parse_pack):
    """Same model only; available/fresh product prices, always excluding shipping.

    This deliberately does not follow the independent offer-list quantity toggle:
    every row explicitly compares one pack, not a multi-pack shopping basket.
    """
    if product['id'] not in REVIEWED_PRODUCTS or not products_by_id:
        return ''
    parsed = parse_pack(product['id'])
    if not parsed:
        return ''
    members = [(parsed[1], product)] + find_siblings(product, products_by_id)
    rows = []
    for size, item in sorted(members, key=lambda x: x[0]):
        offers = [o for o in reconcile(item.get('offers', []), now)
                  if o.get('in_stock') and not o.get('is_stale') and o.get('price_nok', 0) > 0]
        lowest = min(offers, key=lambda o: o['price_nok'], default=None)
        rows.append((size, item, lowest['price_nok'] if lowest else None))
    current = next((price / size for size, item, price in rows
                    if item['id'] == product['id'] and price is not None), None)
    cards = []
    def kr(value):
        return f'{value:,.2f}'.replace(',', ' ').replace('.', ',')
    for size, item, price in rows:
        selected = item['id'] == product['id']
        href = f'/kontaktlinser/{item["brand_slug"]}/{item["slug"]}/'
        state = ' aria-current="page"' if selected else ''
        value = f'<strong>{kr(price / size)} kr/linse</strong><span>Fra {kr(price)} kr per pakning</span>' if price is not None else '<span>Ingen fersk pris tilgjengelig</span>'
        diff = ''
        if not selected and current and price is not None and price / size < current * .99:
            diff = f'<span class="pack-choice-saving">{(1 - price / size / current) * 100:.0f} % lavere enhetspris</span>'
        cards.append(f'<a class="pack-choice" href="{escape(href)}"{state}><span>{size} linser{" · valgt" if selected else ""}</span>{value}{diff}</a>')
    return '''<section class="pack-comparison" aria-labelledby="pack-comparison-heading">
<h2 id="pack-comparison-heading">Velg pakningsstørrelse</h2>
<p>Samme linse og variant. Prisene gjelder én pakning, uten frakt.</p>
<div class="pack-choices">''' + ''.join(cards) + '''</div>
<p class="pack-comparison-note">Sammenlign pris per linse før du velger. Eventuell besparelse er mot pakningen på denne siden. Frakt og antall pakninger kan endre hva som lønner seg.</p></section>'''

PACK_STYLE = '''
.pack-comparison {margin:20px 0;padding:20px;background:#fff;border:1px solid var(--border);border-radius:16px;}
.pack-comparison h2 {font-size:1.15rem;margin:0 0 8px;}
.pack-comparison p {color:var(--muted);font-size:.85rem;line-height:1.6;margin:0 0 14px;}
.pack-choices {display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;}
.pack-choice {display:flex;flex-direction:column;gap:7px;color:var(--ink);text-decoration:none;border:1px solid var(--border);border-radius:12px;padding:15px;}
.pack-choice[aria-current] {border:2px solid var(--blue);background:var(--blue-tint);padding:14px;}
.pack-choice strong {font-size:1.15rem;}.pack-choice span {font-size:.8rem;}
.pack-choice .pack-choice-saving {color:#06734c;font-weight:700;}
.pack-choice:focus-visible {outline:3px solid var(--blue);outline-offset:3px;}
.pack-comparison .pack-comparison-note {margin:14px 0 0;font-size:.76rem;}
@media(max-width:480px){.pack-choices{grid-template-columns:1fr}.pack-choice{gap:5px}}
'''
