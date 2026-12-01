#!/usr/bin/env python3
"""Live checks for https://pkusi.com/darioamodei/ (run by publish.sh after the push; safe to run any time).

    python3 scripts/verify_live.py [https://pkusi.com]

1. every route in site/darioamodei/routes.json answers 200
2. /darioamodei/_preview/ and /darioamodei/_preview/test-essay/ answer 404
3. no banned internal word in the live HTML/XML/TXT of any route (+ sitemap.xml, robots.txt, routes.json)
4. for every content file that is not `status: approved`: none of its distinctive body sentences is live
5. the rest of pkusi.com is intact: / contains id="r-yuppie"; /gift/ /human/ /yuppie/ answer 200
Exit 1 on any failure.
"""
import importlib.util, json, re, ssl, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIVE = (sys.argv[1] if len(sys.argv) > 1 else 'https://pkusi.com').rstrip('/')
BANNED = re.compile(r'测试|预览|待授权|test|preview|fixture|draft|placeholder|TODO|lorem|internal note', re.I)
spec = importlib.util.spec_from_file_location('build', ROOT / 'build.py'); build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


def get(path):
    url = f'{LIVE}{path}{"&" if "?" in path else "?"}cb={int(time.time() * 1000)}'
    req = urllib.request.Request(url, headers={'User-Agent': 'pkusi-verify/1.0', 'Cache-Control': 'no-cache'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode('utf-8', 'ignore')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'ignore')


fails = []
def check(ok, msg):
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok:
        fails.append(msg)


routes = json.loads((ROOT / 'site/darioamodei/routes.json').read_text())
extra = ['/darioamodei/sitemap.xml', '/darioamodei/robots.txt', '/darioamodei/routes.json']
pages = {}
for r in routes + extra:
    code, body = get(r)
    pages[r] = body
    check(code == 200, f'{code} {r}')
for r in ('/darioamodei/_preview/', '/darioamodei/_preview/test-essay/'):
    code, _ = get(r)
    check(code == 404, f'{code} {r} (expect 404)')

hits = []
for r, body in pages.items():
    for m in BANNED.finditer(body):
        hits.append(f'{r}: …{body[max(0, m.start() - 40):m.end() + 40]}…')
check(not hits, f'banned-word scan of {len(pages)} live files: {len(hits)} hit(s)')
for h in hits[:20]:
    print('   ', h.replace('\n', ' '))

text = re.sub(r'<[^>]+>', '', ''.join(pages.values()))
for f in sorted((ROOT / 'content').glob('[ep]*/*.zh.md')):
    p = build.load_md(f)
    if p['status'] == 'approved':
        print(f'SKIP {f.name}: approved, its body is meant to be live')
        continue
    probes = build.body_probes(p['body_md'])
    leaked = [x for x in probes if x in text]
    check(not leaked, f'{f.name}: {len(leaked)}/{len(probes)} distinctive body sentences live (e.g. “{probes[0]}”)')

code, home = get('/')
check(code == 200 and 'id="r-yuppie"' in home, f'{code} / contains id="r-yuppie": {"id=\"r-yuppie\"" in home}')
for r in ('/gift/', '/human/', '/yuppie/'):
    code, _ = get(r)
    check(code == 200, f'{code} {r}')
print('ALL LIVE CHECKS PASSED' if not fails else f'{len(fails)} LIVE CHECK(S) FAILED')
sys.exit(1 if fails else 0)
