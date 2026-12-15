# ::ILANG
# [TYPE:code][PROJECT:vps-deals]
# ::ROLE{读取 content 清单批量渲染日更指南；一篇一个缺口；不校验价格真实性}
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

from config import ROOT
from linode_article import publish_document

MANIFEST = ROOT / 'content' / 'daily_articles.json'
BODY_DIR = ROOT / 'content' / 'articles'

ALLOWED_INTERNAL = {
    '/', '/compare/', '/methodology/', '/pricing/', '/guides/',
    '/pricing/vultr/', '/pricing/hostinger-vps/', '/pricing/azure-virtual-server/',
    '/pricing/digitalocean/', '/pricing/linode/', '/pricing/aws-lightsail/',
    '/pricing/hetzner/', '/oracle-cloud-free-tier/',
    '/provider-guides/linode/', '/provider-guides/aws-lightsail/',
    '/providers/digitalocean/',
}

CJK = re.compile(r'[　-〿㐀-䶿一-鿿＀-￯]')


def _load_manifest():
    if not MANIFEST.exists():
        return []
    return json.loads(MANIFEST.read_text(encoding='utf-8'))


def _validate(entry, all_routes):
    route = entry['route']
    assert re.fullmatch(r'/[a-z0-9-]+(/[a-z0-9-]+)*/', route), route
    assert route not in (all_routes - {route}), 'duplicate route ' + route
    for field in ('title', 'description', 'gap', 'checked'):
        assert entry.get(field, '').strip(), (route, field)
    body_path = BODY_DIR / entry['body_file']
    assert body_path.is_file(), body_path
    body = body_path.read_text(encoding='utf-8')
    for field, text in (('title', entry['title']), ('description', entry['description']), ('body', body)):
        assert not CJK.search(text), ('CJK trace', route, field)
    assert re.match(r'\s*<h1>.*?</h1>\s*<p>', body, re.S), ('h1 then answer paragraph', route)
    allowed = ALLOWED_INTERNAL | all_routes
    for href in re.findall(r'(?:href|src)="([^"]+)"', body):
        if href.startswith('/') and not href.startswith('//'):
            target = urlsplit(href).path.strip('/')
            assert ('/' + target + '/') in allowed or target == '', (route, href)
    return body


def _date(checked):
    return (checked or '')[:10]


def publish_daily_articles(output, cfg):
    entries = _load_manifest()
    all_routes = {e['route'] for e in entries}
    pages = []
    seen = set()
    for entry in entries:
        if entry.get('status') != 'published':
            continue
        body = _validate(entry, all_routes)
        body = body + '<p class="back-home"><a href="/guides/">All cost guides</a></p>'
        pages.append(publish_document(
            output, cfg, entry['route'], entry['title'],
            entry['description'], body, entry['checked']))
        seen.add(entry['route'])
    return pages


def publish_guides_index(output, cfg):
    """Aggregate hub at /guides/ linking every published cost guide, newest first."""
    entries = [e for e in _load_manifest() if e.get('status') == 'published']
    if not entries:
        return None
    entries.sort(key=lambda e: e.get('checked', ''), reverse=True)
    cards = ''
    for e in entries:
        cards += ('<a href="' + escape(e['route'], quote=True) + '"><div>'
                  '<h2>' + escape(e['title']) + '</h2>'
                  '<p>' + escape(e['description']) + '</p>'
                  '<p class="guide-index-date">Checked ' + escape(_date(e['checked'])) + '</p>'
                  '</div></a>')
    latest = entries[0].get('checked', '')
    body = (
        '<section class="page-head"><h1>VPS cost guides: billing questions checked line by line</h1>'
        '<p>These guides work through specific VPS cost questions from official list prices and already-recorded observations. '
        'Each entry keeps its own check date; anything we could not read from an official source or a verified observation is marked '
        '<strong>Not obtained</strong>, not estimated. Provider-by-provider billing checks are on the <a href="/pricing/">pricing guide index</a>.</p></section>'
        '<section class="prose"><div class="guide-list">' + cards + '</div>'
        '<p class="back-home"><a href="/">Home</a> · <a href="/compare/">Compare published plans</a></p></section>'
    )
    title = 'VPS cost guides: billing questions checked line by line'
    description = ('Indexed list of VPS cost guides covering extra fees, hourly billing, twelve-month totals, '
                   'bandwidth break-even, entry prices, workload sizing, prepayment and region checks, each with its own source-check date.')
    return publish_document(output, cfg, '/guides/', title, description, body, latest)
