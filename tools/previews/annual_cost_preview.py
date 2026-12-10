"""Offline preview only. Does not run imports, publish, or edit catalogue/history."""
import base64
import json
import mimetypes
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from bs4 import BeautifulSoup
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'site_generator')]
import render_templates as rt


def create(output):
    catalog = json.loads((ROOT / 'site_generator/catalog_live.json').read_text())
    product = next(p for p in catalog['products'] if p['id'] == 'dailies-total1-90pk')
    now = datetime.now(timezone.utc)
    # Only this offline preview: no analytics, consent storage or remote scripts.
    rt.GTM_HEAD = rt.GTM_BODY = rt.CONSENT_SCRIPT = rt.CONSENT_BANNER_HTML = ''
    html = rt.render_product_page(product, catalog['categories'],
        products_by_id={p['id']: p for p in catalog['products']},
        price_history=json.loads((ROOT / 'site_generator/price_history.json').read_text()).get(product['id'], []),
        now=now, annual_cost_preview=True)
    soup = BeautifulSoup(html, 'html.parser')
    meta = soup.new_tag('meta', attrs={'name':'robots','content':'noindex,nofollow'})
    soup.head.append(meta)
    badge = soup.new_tag('div', attrs={'style':'padding:10px 20px;background:#0b2545;color:white;font:14px Mulish,sans-serif;text-align:center'})
    badge.string = 'FORHÅNDSVISNING · Ikke publisert · Prisgrunnlag 10. desember 2026'
    soup.body.insert(0, badge)
    def local(url):
        if not url or not url.startswith('/') or url.startswith('//'):
            return None
        path = url.split('?')[0].lstrip('/')
        for base in (ROOT, ROOT / 'site_generator/build'):
            target = base / path
            if target.is_file(): return target
        return None
    def data_uri(path):
        mime = mimetypes.guess_type(str(path))[0] or 'application/octet-stream'
        return f'data:{mime};base64,' + base64.b64encode(path.read_bytes()).decode()
    for tag in soup.select('script[src]'):
        path = local(tag['src'])
        if path:
            del tag['src']; tag.string = path.read_text()
        else:
            tag.decompose()
    for tag in soup.select('iframe'):
        tag.decompose()
    for tag in soup.select('img'):
        path = local(tag.get('src'))
        if path:
            tag['src'] = data_uri(path)
        tag.attrs.pop('srcset', None)
        tag['loading'] = 'eager'
    for tag in soup.select('source'):
        tag.decompose()
    for tag in soup.select('link'):
        if 'canonical' in tag.get('rel',[]): continue
        path = local(tag.get('href'))
        if path and 'stylesheet' in tag.get('rel',[]):
            style = soup.new_tag('style'); style.string = path.read_text(); tag.replace_with(style)
        else:
            tag.decompose()
    for style in soup.select('style'):
        def replace(match):
            url = match.group(1).strip('\"\'')
            path = local(url)
            return 'url("' + data_uri(path) + '")' if path else match.group(0)
        style.string = re.sub(r'url\(([^)]+)\)', replace, style.get_text())
    # Keep the full real page, but prevent purchase/tracking in the offline demo.
    for a in soup.select('a[href]'):
        if a['href'].startswith(('http', '/go/')) and 'kontaktlinser.no' not in a['href']:
            a['href'] = '#annual-cost-title'
    if len(sys.argv) > 2:
        image_path = Path(sys.argv[2])
        for image in soup.select('img'):
            if image.get('src', '').startswith('https://www.interoptik.no/'):
                image['src'] = data_uri(image_path)
    output.write_text(str(soup))
    print(json.dumps({'file':str(output),'product':product['name'],'time':now.isoformat(),
                      'widget':bool(soup.select_one('[data-annual-cost]'))}))

if __name__ == '__main__':
    create(Path(sys.argv[1]))
