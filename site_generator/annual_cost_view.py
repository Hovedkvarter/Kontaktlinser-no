"""Kontaktlinser.no adapter + Norwegian view for the reusable annual-cost core.

Pass offers already reconciled by the existing site policy. This module never
fetches prices, changes offer ordering, clickouts, schemas or catalogue data.
"""
import hashlib
import json
from decimal import Decimal, InvalidOperation
from html import escape
from pathlib import Path
from annual_cost import AnnualOffer, LensPlan, annual_cost

STATIC = Path(__file__).resolve().parents[1] / 'static'
REPLACEMENTS = {'Ukelinse': 'weekly', 'Ukelinse (7 dager)': 'weekly', '3 måneder': 'quarterly', '6-månederslinse': 'half_yearly', 'Dagslinse': 'daily', '14-dagerslinse': 'fortnightly',
                'Månedslinse': 'monthly', 'Månedslinse (godkjent for kontinuerlig bruk)': 'monthly'}


def minor(value):
    number = Decimal(str(value))
    if not number.is_finite() or number < 0 or number * 100 != (number * 100).to_integral_value():
        raise ValueError('Invalid monetary value')
    return int(number * 100)


def money(value):
    whole, cents = divmod(value, 100)
    return f'{whole:,}'.replace(',', '\u00a0') + (f',{cents:02}' if cents else '') + ' kr'


def adapt_offers(offers):
    adapted = []
    for offer in offers:
        if not offer.get('in_stock') or offer.get('is_stale'):
            continue
        try:
            price = minor(offer['price_nok'])
            if price <= 0:
                continue
        except (ValueError, InvalidOperation, KeyError, TypeError):
            continue
        policy = offer.get('shipping_policy')
        fee = threshold = None
        if isinstance(policy, dict):
            try:
                fee = minor(policy['fee_nok']) if policy.get('fee_nok') is not None else None
                threshold = minor(policy['free_over']) if policy.get('free_over') is not None else None
            except (ValueError, InvalidOperation, TypeError):
                fee = threshold = None
        adapted.append(AnnualOffer(offer['retailer'], price, 'NOK', fee, threshold))
    return adapted


def result_copy(result, pack_size, mode, days, replacement):
    eyes = 1 if mode == 'one' else 2
    usage = 'ett øye' if eyes == 1 else 'begge øyne'
    frequency = 'daglig bruk' if days == 7 else f'{days} ' + ('dag' if days == 1 else 'dager') + ' i uken'
    if replacement != 'daily':
        frequency = 'regelmessig bruk'
    description = f'{usage.capitalize()} · {frequency} · {result["packs"]} esker à {pack_size} linser'
    usage_summary = f'{usage.capitalize()} · {frequency}'
    basis = 'Med frakt ved ett samlet kjøp.' if result['include_shipping'] else 'Uten frakt.'
    if not result['rows']:
        return dict(price='Ingen sammenlignbar pris', saving='', saving_amount='—', saving_label='Prisforskjell', comparison_short='Ingen sammenlignbar pris', usage_summary=usage_summary, description=description,
                    store='Ingen tilgjengelige tilbud med kjent totalpris.', basis=basis,
                    calculation='', leftover='', comparison='', rows=[])
    low, high = result['rows'][0], result['rows'][-1]
    saving = f'Du kan spare {money(result["saving"])}' if result['saving'] else ''
    comparison = (f'mot dyreste sammenlignede butikk: {high["retailer"]} ({money(high["total"])}).'
                  if saving else 'Ingen prisforskjell mellom butikkene.' if result['stores'] > 1
                  else 'Kun én sammenlignbar butikk – ingen besparelse beregnet.')
    prescription = 'Hele esker regnes separat per øye.' if mode == 'different' else 'Eskene kan deles mellom øynene.' if mode == 'same' else 'Hele esker til ett øye.'
    return dict(price=money(result['lowest']), saving=saving,
                saving_amount=money(result['saving']) if result['saving'] else '—',
                saving_label='Du kan spare' if saving else 'Prisforskjell',
                comparison_short='mot dyreste sammenlignede butikk' if saving else 'Ingen beregnet besparelse',
                usage_summary=usage_summary, description=description,
                store=f'Lavest hos {low["retailer"]} · {result["stores"]} butikker sammenlignet', basis=basis,
                calculation=f'{result["used"]} linser i beregnet årsforbruk. {prescription}',
                leftover=f'{result["packs"]} esker gir {result["purchased"]} linser, hvorav {result["leftover"]} er til overs etter perioden.',
                comparison=comparison,
                rows=[{'retailer': row['retailer'], 'total': money(row['total'])} for row in result['rows']])


def render_annual_cost(product, offers, pack_size, checked_label, comparison_product=None):
    replacement = REPLACEMENTS.get(dict(product.get('specs', [])).get('Brukstid'))
    if not replacement or not pack_size:
        return ''
    adapted = adapt_offers(offers)
    if not adapted:
        return ''
    plan = LensPlan(pack_size, replacement)
    scenarios = {}
    for mode in ('different', 'same', 'one'):
        for days in (range(1, 8) if replacement == 'daily' else (7,)):
            for shipping in (False, True):
                result = annual_cost(plan, adapted, currency='NOK', eyes=1 if mode == 'one' else 2,
                                     shared=mode == 'same', days_per_week=days, include_shipping=shipping)
                scenarios[f'{mode}-{days}-{int(shipping)}'] = result_copy(result, pack_size, mode, days, replacement)
    initial = scenarios['different-7-0']
    def field(name):
        return f'<span data-annual-field="{name}">{escape(initial[name])}</span>'
    days_html = ''
    if replacement == 'daily':
        options = ''.join(f'<option value="{d}"{" selected" if d == 7 else ""}>{"Hver dag" if d == 7 else str(d) + (" dag per uke" if d == 1 else " dager per uke")}</option>' for d in range(7, 0, -1))
        days_html = f'<label>Hvor ofte bruker du linser?<select data-annual-days>{options}</select></label>'
    rows = ''.join(f'<tr><th scope="row">{escape(r["retailer"])}</th><td>{escape(r["total"])}</td></tr>' for r in initial['rows'])
    data = json.dumps(scenarios, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    css = (STATIC / 'annual-cost.css').read_text()
    version = hashlib.sha256((STATIC / 'annual-cost.js').read_bytes()).hexdigest()[:12]
    care_note = 'Linsevæske, etui og synsundersøkelse er ikke inkludert.' if replacement != 'daily' else 'Synsundersøkelse er ikke inkludert.'
    product_note = f'<p class="annual-cost-basis">Beregnet for {escape(comparison_product)}.</p>' if comparison_product else ''
    interval_note = ('Månedslinser beregnes med 12 linser per øye. Færre bruksdager forlenger ikke bytteintervallet.' if replacement == 'monthly'
                     else '14-dagerslinser beregnes med 27 linser per øye over 365 dager.' if replacement == 'fortnightly'
                     else 'Ukelinser beregnes med 53 linser per øye over 365 dager.' if replacement == 'weekly'
                     else 'Tremånederslinser beregnes med fire linser per øye i året.' if replacement == 'quarterly'
                     else 'Seksmånederslinser beregnes med to linser per øye i året.' if replacement == 'half_yearly'
                     else 'Året regnes som 365 dager. Ved deltid fordeles bruksdagene over året og rundes opp til hele dager.')
    return f'''<style>{css}</style>
<section class="annual-cost" aria-labelledby="annual-cost-title" data-annual-cost>
  <div class="annual-cost-result" aria-live="polite" aria-atomic="true">
    <div class="annual-cost-intro"><h2 id="annual-cost-title">Hva koster linsene i året?</h2>
      <p class="annual-cost-assumption">{field('usage_summary')}</p>
      <p class="annual-cost-basis">{field('basis')} Basert på dagens priser.</p>{product_note}</div>
    <div class="annual-cost-numbers">
      <div class="annual-cost-total"><p class="annual-cost-label">Beregnet årskjøp fra</p>
        <p class="annual-cost-price">{field('price')}</p><p class="annual-cost-caption">Sammenlign på Kontaktlinser.no</p></div>
      <div class="annual-cost-saving"><p class="annual-cost-label">{field('saving_label')}</p>
        <p class="annual-cost-price">{field('saving_amount')}</p><p class="annual-cost-caption">{field('comparison_short')}</p></div>
    </div>
  </div>
  <details class="annual-cost-details"><summary>Tilpass og se beregningen <span aria-hidden="true">＋</span></summary>
    <div class="annual-cost-controls" hidden>
      <label>Øyne og styrke<select data-annual-mode>
        <option value="different">Begge øyne – ulik styrke / egne esker</option>
        <option value="same">Begge øyne – samme linseverdier</option>
        <option value="one">Ett øye</option></select></label>
      {days_html}
      <label>Frakt<select data-annual-shipping><option value="0">Uten frakt</option><option value="1">Med frakt – ett samlet kjøp</option></select></label>
    </div>
    <div class="annual-cost-explanation"><p><strong>{field('description')}</strong></p><p>{field('store')}. {field('comparison')}</p><p>{field('calculation')} {field('leftover')}</p>
      <p>{interval_note} Velg «samme linseverdier» bare når alle verdiene på linsene er like for begge øyne.</p></div>
    <table class="annual-cost-table"><caption>Pris for beregnet årskjøp hos hver butikk</caption><thead><tr><th scope="col">Butikk</th><th scope="col">Årskjøp</th></tr></thead><tbody>{rows}</tbody></table>
    <p class="annual-cost-note">Estimat beregnet {escape(checked_label)} fra registrerte eskepriser. Priser kan endre seg. Mengderabatter, abonnement og personlige rabattkoder er ikke beregnet. Lagerstatus gjelder produktet; kontroller din styrke og ønsket antall hos butikken. {care_note}</p>
    <p class="annual-cost-note">Frakt beregnes for ett samlet kjøp. Butikker med ukjent frakt utelates når frakt er valgt. Beregningen er uavhengig av antallsvalget i butikklisten over.</p>
  </details>
  <script type="application/json" data-annual-data>{data}</script>
</section><script src="/static/annual-cost.js?v={version}" defer></script>'''
