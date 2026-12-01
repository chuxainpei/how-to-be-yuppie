#!/usr/bin/env python3
"""Crawl a served copy of the site and check every same-site link/asset answers 200.
   usage: scripts/check_links.py http://127.0.0.1:8765/darioamodei/   (or https://pkusi.com/darioamodei/)"""
import re, sys, urllib.request, urllib.parse, ssl
start = sys.argv[1]
base = urllib.parse.urlparse(start)
prefix = base.path
handlers = [urllib.request.HTTPSHandler(context=ssl.create_default_context())]
if base.hostname in ('127.0.0.1', 'localhost'):  # never send local checks through an HTTP proxy
    handlers.append(urllib.request.ProxyHandler({}))
opener = urllib.request.build_opener(*handlers)
seen, bad, todo = {}, [], list(sys.argv[1:])
def get(u):
    try:
        r = opener.open(urllib.request.Request(u, headers={'User-Agent': 'darioamodei-zh-linkcheck'}), timeout=30)
        return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b''
    except Exception as e:
        return str(e), b''
while todo:
    u = todo.pop()
    if u in seen: continue
    st, body = get(u); seen[u] = st
    if st != 200: bad.append((u, st)); continue
    if not (u.endswith('/') or u.endswith('.html')): continue
    for h in re.findall(rb'(?:href|src)="([^"]+)"', body):
        h = h.decode()
        if h.startswith('#') or h.startswith('mailto:'): continue
        v = urllib.parse.urljoin(u, h).split('#')[0]
        p = urllib.parse.urlparse(v)
        if p.netloc == base.netloc and p.path.startswith(prefix) and v not in seen:
            todo.append(v)
for u, st in sorted(seen.items()):
    print(st, u)
print(f'{len(seen)} URLs checked, {len(bad)} failing')
sys.exit(1 if bad else 0)
