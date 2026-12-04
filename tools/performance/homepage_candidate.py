"""Apply only the PR's image changes to a frozen public homepage for a lab audit."""
import json
import re
import sys
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'site_generator'), str(ROOT)]
from render_templates import _home_card_image, _defer_home_card_photo, HOME_CARD_IMAGES_SCRIPT


def candidate(html):
    manifest = json.loads((ROOT / 'data/home_card_images.json').read_text())['images']
    matched = set()
    cards = list(re.finditer(r'<a class="brand-card\b[^\"]*"[^>]*>.*?</a>', html, re.S))
    if len(cards) != 33 or 'home-card-photo-template' in html:
        raise ValueError('Live homepage changed; review baseline instead of guessing')
    pieces, end = [], 0
    for index, match in enumerate(cards):
        card = match[0]
        def resize(image):
            source = re.search(r'\bsrc="([^"]+)"', image[0])
            alt = re.search(r'\balt="([^"]*)"', image[0])
            url = unescape(source[1]) if source else ''
            if url not in manifest:
                return image[0]
            matched.add(url)
            return _home_card_image(url, unescape(alt[1]) if alt else '')
        card = re.sub(r'<img\b[^>]*>', resize, card)
        if index >= 2:
            card = _defer_home_card_photo(card)
        pieces.extend([html[end:match.start()], card])
        end = match.end()
    if matched != set(manifest):
        raise ValueError('The five expected image references do not match the live page')
    pieces.extend([HOME_CARD_IMAGES_SCRIPT, html[end:]])
    return ''.join(pieces)


if __name__ == '__main__':
    Path(sys.argv[2]).write_text(candidate(Path(sys.argv[1]).read_text()))
