#!/usr/bin/env python3
"""抓取外刊 RSS/Atom，输出候选文章清单（标题 / 链接 / 时间 / 摘要）

用法：
    python3 fetch_feeds.py guard:science bbc:science conversation --n 8
    python3 fetch_feeds.py guard:international --json candidates.json

feed 代号见 references/sources.md；--json 落盘时可直接作为后续稿件骨架
"""
import json
import re
import sys
import urllib.request
from html import unescape

FEEDS = {
    'guard:international': 'https://www.theguardian.com/international/rss',
    'guard:world': 'https://www.theguardian.com/world/rss',
    'guard:science': 'https://www.theguardian.com/science/rss',
    'guard:life': 'https://www.theguardian.com/lifeandstyle/rss',
    'guard:comment': 'https://www.theguardian.com/commentisfree/rss',
    'guard:culture': 'https://www.theguardian.com/culture/rss',
    'bbc:top': 'https://feeds.bbci.co.uk/news/rss.xml',
    'bbc:world': 'https://feeds.bbci.co.uk/news/world/rss.xml',
    'bbc:science': 'https://feeds.bbci.co.uk/news/science_and_environment/rss.xml',
    'bbc:business': 'https://feeds.bbci.co.uk/news/business/rss.xml',
    'conversation': 'https://theconversation.com/articles.atom',
}


def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'})
    return urllib.request.urlopen(req, timeout=timeout).read().decode('utf-8', 'ignore')


def strip_tags(s):
    s = re.sub(r'<[^>]+>', ' ', s or '')
    s = unescape(s)
    return re.sub(r'\s+', ' ', s).strip()


def parse(xml, source):
    items = re.findall(r'<item>(.*?)</item>', xml, re.S) or re.findall(r'<entry>(.*?)</entry>', xml, re.S)
    out = []
    for it in items:
        t = re.search(r'<title(?:[^>]*)>(.*?)</title>', it, re.S)
        l = re.search(r'<link[^>]*href="([^"]+)"', it) or re.search(r'<link>(.*?)</link>', it, re.S)
        d = re.search(r'<pubDate>(.*?)</pubDate>', it) or re.search(r'<updated>(.*?)</updated>', it) \
            or re.search(r'<published>(.*?)</published>', it)
        s = re.search(r'<description>(.*?)</description>', it, re.S) or re.search(r'<summary>(.*?)</summary>', it, re.S)
        out.append({
            'source': source,
            'title': strip_tags(t.group(1)) if t else '',
            'url': (l.group(1).strip() if l else ''),
            'date': (re.sub(r'<[^>]+>', '', d.group(1)).strip()[:25] if d else ''),
            'summary': strip_tags(s.group(1))[:160] if s else '',
        })
    return [x for x in out if x['url']]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    n = 8
    if '--n' in sys.argv:
        n = int(sys.argv[sys.argv.index('--n') + 1])
        args = [a for a in args if a != str(n)]
    json_out = None
    if '--json' in sys.argv:
        json_out = sys.argv[sys.argv.index('--json') + 1]
        args = [a for a in args if a != json_out]

    feeds = [(a, FEEDS[a]) for a in args if a in FEEDS] or list(FEEDS.items())[:3]
    rows = []
    for name, url in feeds:
        try:
            rows.extend(parse(fetch(url), name)[:n])
        except Exception as e:
            print('!! %s 抓取失败: %s' % (name, e), file=sys.stderr)

    for i, r in enumerate(rows, 1):
        print('%2d. [%s] %s\n    %s\n    %s' % (i, r['source'], r['title'], r['date'], r['url']))
    if json_out:
        json.dump(rows, open(json_out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('\n-> %s（%d 条）' % (json_out, len(rows)))


if __name__ == '__main__':
    main()
