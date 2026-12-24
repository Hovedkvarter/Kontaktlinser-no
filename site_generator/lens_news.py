"""Versioned editorial content and dates for the news section.

Register each new article with its actual local publication date. Set the
separate modified date only for a documented editorial change. For a dated
card in index.html, use {{published:/canonical/path/}} to reuse the date.
"""
import json
import re
from dataclasses import dataclass
from datetime import date
from html import escape
from pathlib import Path

DIR = Path(__file__).with_name('editorial')
INDEX_PATH = '/nyheter/'
INDEX_TITLE = 'Nyheter om kontaktlinser'
INDEX_DESCRIPTION = 'Les om nye linser, se prisutviklingen i Kontaktlinseindeksen og sammenlign linsemodeller.'


@dataclass(frozen=True)
class Article:
    title: str
    description: str
    published: date
    modified: date | None = None

    @property
    def lastmod(self) -> str:
        return (self.modified or self.published).isoformat()


ARTICLES = {
    '/nyheter/kontaktlinseindeksen-desember-2026/': Article(
        'Kontaktlinseindeksen for desember 2026',
        'Vi sammenligner prisene på 117 linsepakninger fra august til desember. Se hele prisutviklingen og hvilke linser som falt mest i pris.',
        published=date(2026, 12, 20),
        modified=date(2026, 12, 23),
    ),
    '/nyheter/myday-toric-multifocal/': Article(
        'MyDay Toric Multifocal er presentert i USA',
        'CooperVision presenterer en ny dagslinse for astigmatisme og alderssyn. Hva vet vi om tilgjengeligheten i Norge?',
        published=date(2026, 12, 20),
    ),
    '/guide/dailies-total1-vs-precision1/': Article(
        'Dailies Total1 eller Precision1 – hva er forskjellen?',
        'Sammenlign mål, materialer og pris per linse for 30 og 90 dagslinser fra Alcon.',
        published=date(2026, 12, 20),
    ),
}
_CARD_DATE = re.compile(r"\{\{published:(/[^}]+/)\}\}")


def page_paths() -> tuple[str, ...]:
    return INDEX_PATH, *ARTICLES


def validate_publication_dates(as_of: date) -> None:
    """Validate dates before building any pages, using the Oslo calendar."""
    for path, article in ARTICLES.items():
        if type(article.published) is not date or article.published > as_of:
            raise ValueError(f"{path}: published må være en gyldig dato senest {as_of}")
        if article.modified is not None and (
            type(article.modified) is not date
            or not article.published < article.modified <= as_of
        ):
            raise ValueError(f"{path}: modified må ligge etter published og senest {as_of}")


def fragment(name):
    return (DIR / (name + '.html')).read_text(encoding='utf-8')


def home_news():
    return '<section class="lens-news news-home">' + fragment('home') + '</section>'


def render(path):
    import render_templates as site
    index = path == INDEX_PATH
    article = None if index else ARTICLES[path]
    title, description = (INDEX_TITLE, INDEX_DESCRIPTION) if index else (article.title, article.description)
    url = site.BASE_URL + path
    name = 'index' if index else path.strip('/').split('/')[-1]
    crumbs = 'Nyheter' if index else '<a href="/nyheter/">Nyheter</a> › ' + escape(title)
    schema = {'@context': 'https://schema.org', '@type': 'CollectionPage' if index else 'Article',
              'name': title, 'url': url, 'inLanguage': 'nb-NO', 'description': description}

    def time_tag(stamp: date, *, card: bool = False) -> str:
        iso = stamp.isoformat()
        label = site._format_no_date(iso, with_year=not card)
        return f'<time datetime="{iso}">{label.upper() if card else label}</time>'

    body = fragment(name)
    if index:
        body = _CARD_DATE.sub(lambda match: time_tag(ARTICLES[match[1]].published, card=True), body)
    else:
        byline = time_tag(article.published)
        schema.update(headline=title, datePublished=article.published.isoformat(),
                      author={'@type': 'Organization', 'name': 'Kontaktlinser.no', 'url': site.BASE_URL + '/'})
        if article.modified:
            byline += ' · Oppdatert ' + time_tag(article.modified)
            schema['dateModified'] = article.modified.isoformat()
        body = f'<small>{byline} · </small>' + body
    full_title = title + ' | Kontaktlinser.no'
    return f'''<!doctype html>
<html lang="nb"><head>{site.GTM_HEAD}
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(full_title)}</title>
<meta name="description" content="{escape(description)}">
<link rel="canonical" href="{url}">
{site._og_meta(full_title,description,url)}
{site.FONT_LINKS}
<style>{site.SHARED_STYLE}{STYLES}</style>
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
</head><body>{site.TOPBAR_HTML}
<main class="wrap {'wrap-wide' if index else ''}">
<p class="breadcrumb"><a href="/">Hjem</a> › {crumbs}</p>
<div class="lens-news {'news-list' if index else 'news-story'}">{body}</div>
</main>{site.render_footer()}{site.CONSENT_BANNER_HTML}{site.CONSENT_SCRIPT}</body></html>'''


HOME_STYLE = """
.lens-news{line-height:1.6;margin:24px 0 40px;min-width:0}
.lens-news .tab{overflow:auto;max-width:100%;margin:14px 0}
.lens-news table{border-collapse:collapse;width:100%;text-align:left;font-size:.9rem;background:#fff}
.lens-news th,.lens-news td{padding:10px 8px;border-bottom:1px solid var(--border)}
.lens-news th{background:#edf3ff}
.lens-news small{font-size:.74rem;font-weight:800;color:#164bb4;letter-spacing:.05em}
.lens-news .mini,.lens-news .grid{display:grid;gap:16px;grid-template-columns:minmax(0,1fr)}
.lens-news .mini a,.lens-news .card{display:block;padding:20px;border-radius:18px;background:white;color:var(--ink);text-decoration:none;border:1px solid var(--border)}
.lens-news .mini b{display:block;margin:6px 0}
.lens-news .mini a:hover,.lens-news .card:hover{border-color:var(--blue)}
.lens-news h3{margin:24px 0 4px}
.lens-news .muted{color:#486282;font-size:.9rem}
@media(min-width:750px){.lens-news .mini{grid-template-columns:repeat(3,1fr)}}
@media(max-width:480px){.lens-news td,.lens-news th{font-size:.8rem;padding:8px 4px}}
"""
STYLES = HOME_STYLE + """
.news-story{border:1px solid var(--border);background:white;padding:clamp(14px,3vw,34px);border-radius:20px}
.lens-news h1,.lens-news h2{line-height:1.18;margin:12px 0 18px}
.lens-news h1{font-size:clamp(1.75rem,4vw,2.7rem)}
.lens-news h2{font-size:clamp(1.25rem,3vw,1.7rem)}
.lens-news p{margin:10px 0 20px}
.lens-news .card span{font-weight:800;color:#174fb4}
.lens-news .lead{display:grid;background:var(--ink,#0b2545);color:#fff;grid-column:1/-1;align-items:center}
.lens-news .lead h2{color:white}
.lens-news .lead p,.lens-news .lead small,.lens-news .lead span{color:#d9e9ff}
.lens-news svg{width:100%;max-width:480px;display:block;margin:auto}
.lens-news .stat{font-size:2.6rem;font-weight:900}
.lens-news details{margin:16px 0}
.lens-news summary{cursor:pointer;font-weight:800;padding:12px 0}
.lens-news .art{display:flex;align-items:center;justify-content:center;background:#f5f9fa;border-radius:14px;margin-bottom:16px;height:165px}
.lens-news .art img{width:46%;max-height:98%;object-fit:contain;height:auto;mix-blend-mode:multiply}
.lens-news .rings{background:repeating-radial-gradient(circle,#eaf3ff 0 30px,#bad4fb 31px 32px);font-size:1.5rem;font-weight:900;color:#164b9f}
@media(min-width:750px){.lens-news .grid,.lens-news .lead{grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}}
"""
