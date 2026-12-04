"""Shared, offline display assets. Originals and SEO references stay unchanged.

Only files inside this site's static directory qualify. Content-addressed output
is safe for long browser caching; changed bytes necessarily get a different URL.
"""
import hashlib
import io
import re
from functools import lru_cache
from html import escape, unescape
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / 'static'
OUTPUT = ROOT / 'site_generator/build/static/immutable'
LOCAL_HOST = 'kontaktlinser.no'
CARD_SIZES = ('(min-width: 1320px) 312px, (min-width: 1024px) calc((100vw - 70px) / 4), '
              '(min-width: 800px) 247px, (min-width: 560px) calc((100vw - 60px) / 3), '
              'calc((100vw - 50px) / 2)')
GUIDE_SIZES = '(min-width: 1320px) 304px, (min-width: 900px) calc((100vw - 82px) / 4), (min-width: 640px) calc((100vw - 54px) / 2), calc(100vw - 40px)'


def local_file(url):
    parsed = urlsplit(unescape(url))
    if parsed.netloc and parsed.netloc != LOCAL_HOST:
        return None
    if parsed.scheme not in ('', 'https') or not parsed.path.startswith('/static/'):
        return None
    if parsed.query or parsed.fragment or parsed.path.startswith('/static/immutable/'):
        return None
    path = (ROOT / parsed.path.lstrip('/')).resolve()
    if not path.is_relative_to(STATIC.resolve()) or not path.is_file():
        return None
    return path


def publish_bytes(data, suffix):
    digest = hashlib.sha256(data).hexdigest()[:24]
    name = digest + suffix
    OUTPUT.mkdir(parents=True, exist_ok=True)
    target = OUTPUT / name
    if not target.exists():
        target.write_bytes(data)
    return '/static/immutable/' + name


@lru_cache(maxsize=2048)
def version_url(url):
    path = local_file(url)
    if path is None or path.suffix.lower() not in {'.webp', '.png', '.jpg', '.jpeg', '.svg', '.woff2', '.css', '.js', '.ico'}:
        return url
    return publish_bytes(path.read_bytes(), path.suffix.lower())


@lru_cache(maxsize=512)
def variants(url):
    path = local_file(url)
    if path is None or path.suffix.lower() not in {'.webp', '.png', '.jpg', '.jpeg'}:
        return None
    from PIL import Image, ImageOps
    with Image.open(path) as original:
        original = ImageOps.exif_transpose(original)
        if original.mode not in ('RGB', 'RGBA'):
            original = original.convert('RGBA' if 'transparency' in original.info else 'RGB')
        widths = sorted({min(w, original.width) for w in (160, 240, 320, 480, 640, 960)})
        result = []
        for width in widths:
            height = max(1, round(original.height * width / original.width))
            image = original.resize((width, height), Image.Resampling.LANCZOS)
            buffer = io.BytesIO()
            image.save(buffer, format='WEBP', quality=85, method=6)
            data = buffer.getvalue()
            result.append((publish_bytes(data, '.webp'), width, height, len(data)))
        return result


def responsive_image(url, alt, sizes=CARD_SIZES, style=''):
    choices = variants(url)
    if not choices:
        return None
    fallback = min(choices, key=lambda v: abs(v[1] - 480))
    srcset = ', '.join(f'{src} {w}w' for src, w, _, _ in choices)
    styling = f' style="{escape(style, quote=True)}"' if style else ''
    return (f'<img src="{fallback[0]}" srcset="{srcset}" sizes="{escape(sizes)}" '
            f'alt="{escape(alt)}" width="{fallback[1]}" height="{fallback[2]}" '
            f'loading="lazy" decoding="async"{styling}>')


def compile_assets(html):
    """Version render resources, never canonical, links, JSON-LD or JS data.

    Keep raw HTML intact except selected resource attribute/CSS URL values.
    Templates and noscript deliberately receive the same transformation.
    """
    def css_urls(text):
        return re.sub(r'''url\((['"]?)(/static/[^)'"\s]+)\1\)''',
                      lambda m: 'url(' + m[1] + version_url(m[2]) + m[1] + ')', text)
    def tag(match):
        text = match[0]
        if text.lower().startswith('<style'):
            return css_urls(text)
        if text.lower().startswith('<script'):
            end = text.find('>')
            return resource_tag(text[:end + 1]) + text[end + 1:]
        return resource_tag(text)
    def resource_tag(text):
        def attribute(m):
            name, value = m[1], m[2]
            if name == 'href' and not re.match(r'<link\b', text, re.I):
                return m[0]
            if name == 'srcset':
                value = ', '.join(' '.join([version_url(parts[0]), *parts[1:]])
                                  for item in value.split(',') if (parts := item.split()))
            elif name == 'style':
                value = css_urls(value)
            else:
                value = version_url(value)
            return f'{name}="{value}"'
        return re.sub(r'\b(srcset|src|href|style)="([^"]*)"', attribute, text)
    return re.sub(r'<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>|<[^>]+>', tag, html, flags=re.S | re.I)
