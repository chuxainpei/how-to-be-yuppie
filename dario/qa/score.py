#!/usr/bin/env python3
"""Objective similarity score: darioamodei.com (original) vs the zh-CN localization.

    python3 qa/score.py --label after                  # all pages, 1440 + 390
    python3 qa/score.py --label after --pages home essay/machines-of-loving-grace --widths 1440
    python3 qa/score.py --report before after           # print the per-page table from saved runs

Localized pages are read from a LOCAL server:
  * articles from the private full-body render (python3 build.py --render-drafts → site-private/), the eventual product;
  * home from the production build (site/).
Originals are read live from https://darioamodei.com/.
Weights and metric definitions: qa/score.md.   Output: qa/score/<label>.json, sbs images in qa/sbs-full/.
"""
import argparse, asyncio, json, math, os, subprocess, sys, time, urllib.parse
from pathlib import Path

import numpy as np
from PIL import Image
from skimage.metrics import structural_similarity as ssim
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
QA = ROOT / 'qa'
PAGES = ['home', 'essay/the-adolescence-of-technology', 'essay/machines-of-loving-grace',
         'post/we-must-pace-the-frontier-part-2', 'post/we-must-pace-the-frontier', 'post/policy-on-the-ai-exponential',
         'post/the-urgency-of-interpretability', 'post/on-deepseek-and-export-controls']
VIEWS = {1440: (1440, 900), 390: (390, 844)}
PUB_PORT, PRIV_PORT = 8771, 8772
SITE_DIR, PRIV_DIR = ROOT / 'site', ROOT / 'site-private'

# ------------------------------------------------------------------ weights (documented in qa/score.md)
# metric: (group, weight inside group, kind, tolerance)
#   kind 'rel': s = max(0, 1 - |a-b| / (tol * max(|a|,|b|,1)))   kind 'abs': s = max(0, 1 - |a-b| / tol)
#   kind 'eq' : s = 1 if equal else max(0, 1 - |a-b|/max(a,b,1))  kind 'bool': s = 1 if equal else 0
ARTICLE_METRICS = {
    'container_x':   ('layout', 2, 'abs', 40),  'container_w':  ('layout', 2, 'rel', .25),
    'text_x':        ('layout', 2, 'abs', 40),  'text_w':       ('layout', 2, 'rel', .25),
    'header_h':      ('layout', 1, 'rel', .25), 'h1_top':       ('layout', 2, 'abs', 60),
    'body_top':      ('layout', 1, 'rel', .35), 'toc_present':  ('layout', 1, 'bool', 0),
    'toc_x':         ('layout', 1, 'abs', 40),  'toc_w':        ('layout', 1, 'rel', .25),
    'h1_fs':         ('type', 2, 'rel', .25),   'h1_fw':        ('type', 1, 'rel', .25),
    'h2_fs':         ('type', 2, 'rel', .25),   'h2_fw':        ('type', 1, 'rel', .25),
    'p_fs':          ('type', 3, 'rel', .25),   'lh_ratio':     ('type', 2, 'rel', .25),
    'para_gap_em':   ('type', 2, 'rel', .5),    'date_fs':      ('type', 1, 'rel', .25),
    'fn_fs':         ('type', 1, 'rel', .25),   'toc_fs':       ('type', 1, 'rel', .25),
    'h2_count':      ('struct', 2, 'eq', 0),    'fn_count':     ('struct', 2, 'eq', 0),
    'toc_count':     ('struct', 1, 'eq', 0),    'fn_heading':   ('struct', 1, 'bool', 0),
    'backtotop':     ('struct', 1, 'bool', 0),
    'bg':            ('color', 2, 'color', 0),  'fg':           ('color', 2, 'color', 0),
    'link':          ('color', 1, 'color', 0),  'secondary':    ('color', 1, 'color', 0),
}
HOME_METRICS = {
    'container_x':   ('layout', 2, 'abs', 40),  'container_w':  ('layout', 2, 'rel', .25),
    'header_h':      ('layout', 1, 'rel', .25), 'intro_top':    ('layout', 2, 'abs', 60),
    'first_h2_x':    ('layout', 2, 'abs', 40),  'li_x':         ('layout', 2, 'abs', 40),
    'intro_fs':      ('type', 3, 'rel', .25),   'lh_ratio':     ('type', 2, 'rel', .25),
    'h2_fs':         ('type', 2, 'rel', .25),   'h2_fw':        ('type', 1, 'rel', .25),
    'li_fs':         ('type', 2, 'rel', .25),   'li_gap':       ('type', 1, 'rel', .5),
    'h2_count':      ('struct', 2, 'eq', 0),    'li_count':     ('struct', 2, 'eq', 0),
    'bg':            ('color', 2, 'color', 0),  'fg':           ('color', 2, 'color', 0),
    'link':          ('color', 1, 'color', 0),
}
GROUP_W = {'layout': .35, 'type': .25, 'struct': .10, 'color': .05, 'ssim_fold': .10, 'mid_struct': .15}

JS = r'''(isHome) => {
 const q = s => document.querySelector(s), qa = s => [...document.querySelectorAll(s)];
 const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); return {x: r.x, y: r.y + scrollY, w: r.width, h: r.height}; };
 const cs = e => e ? getComputedStyle(e) : null, px = v => v ? parseFloat(v) : null;
 const vis = e => e && e.getClientRects().length && cs(e).display !== 'none' && cs(e).visibility !== 'hidden';
 const out = {};
 const header = q('header'); out.header_h = R(header).h;
 const cont = q('main article > div'); const rc = R(cont); out.container_x = rc.x; out.container_w = rc.w;
 out.bg = cs(document.body).backgroundColor; out.fg = cs(document.body).color;
 if (isHome) {
   const intro = q('main section p'); out.intro_top = R(intro).y; out.intro_fs = px(cs(intro).fontSize);
   out.lh_ratio = px(cs(intro).lineHeight) / px(cs(intro).fontSize);
   const h2s = qa('main h2').filter(vis); out.h2_count = h2s.length;
   out.first_h2_x = h2s.length ? R(h2s[0]).x : null; out.h2_fs = h2s.length ? px(cs(h2s[0]).fontSize) : null; out.h2_fw = h2s.length ? px(cs(h2s[0]).fontWeight) : null;
   const lis = qa('main ul li').filter(vis); out.li_count = lis.length; out.li_x = lis.length ? R(lis[0]).x : null;
   const a = lis.length ? lis[0].querySelector('a') : null; out.li_fs = a ? px(cs(a).fontSize) : null; out.link = a ? cs(a).color : null;
   out.li_gap = lis.length > 1 ? (R(lis[1]).y - (R(lis[0]).y + R(lis[0]).h)) : null;
   return out;
 }
 const h1 = qa('main h1').filter(vis)[0]; out.h1_top = R(h1).y; out.h1_fs = px(cs(h1).fontSize); out.h1_fw = px(cs(h1).fontWeight);
 const mc = q('#main-content'); const rm = R(mc); out.body_top = rm.y; out.main_h = rm.h;
 const ps = qa('#main-content > p'); const p = ps[0];
 out.text_x = R(p).x; out.text_w = R(p).w; out.p_fs = px(cs(p).fontSize); out.lh_ratio = px(cs(p).lineHeight) / px(cs(p).fontSize);
 const gaps = []; for (let i = 1; i < Math.min(ps.length, 12); i++) { if (ps[i].previousElementSibling !== ps[i-1]) continue; gaps.push(R(ps[i]).y - R(ps[i-1]).y - R(ps[i-1]).h); }
 out.para_gap_em = gaps.length ? (gaps.sort((a,b)=>a-b)[Math.floor(gaps.length/2)] / out.p_fs) : null;
 const h2 = qa('#main-content h2')[0]; out.h2_fs = h2 ? px(cs(h2).fontSize) : null; out.h2_fw = h2 ? px(cs(h2).fontWeight) : null;
 out.h2_count = qa('#main-content h2').length;
 const t = q('main time'); out.date_fs = t ? px(cs(t.parentElement).fontSize) : null;
 const a = q('#main-content p a'); out.link = a ? cs(a).color : null; out.secondary = t ? cs(t.parentElement).color : null;
 const fns = qa('section[aria-labelledby=footnotes] li[id^="fn"]'); out.fn_count = fns.length;
 out.fn_fs = fns.length ? px(cs(fns[0]).fontSize) : null; out.fn_heading = !!q('section[aria-labelledby=footnotes] h2');
 out.backtotop = !!q('a[href="#top"]');
 const toc = q('nav#contents'); out.toc_present = !!(toc && vis(toc) && R(toc).w > 0);
 if (out.toc_present) { const r = R(toc); out.toc_x = r.x; out.toc_w = r.w; }
 out.toc_count = qa('nav#contents li').length;
 const tl = q('nav#contents a'); out.toc_fs = tl ? px(cs(tl).fontSize) : null;
 return out;
}'''


def parse_color(c):
    if not c:
        return None
    v = [float(x) for x in c[c.find('(') + 1:c.find(')')].replace('/', ',').split(',')[:3]]
    return v


def metric_score(kind, tol, a, b):
    if kind == 'bool':
        return 1.0 if bool(a) == bool(b) else 0.0
    if a is None and b is None:
        return 1.0
    if a is None or b is None:
        return 0.0
    if kind == 'color':
        ca, cb = parse_color(a), parse_color(b)
        d = math.dist(ca, cb)  # RGB euclidean; 0 identical, ~441 max
        return max(0.0, 1 - d / 60)
    a, b = float(a), float(b)
    if kind == 'eq':
        return 1.0 if a == b else max(0.0, 1 - abs(a - b) / max(a, b, 1))
    if kind == 'abs':
        return max(0.0, 1 - abs(a - b) / tol)
    return max(0.0, 1 - abs(a - b) / (tol * max(abs(a), abs(b), 1)))


def gray(path, scale=1.0):
    im = Image.open(path).convert('L')
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    return np.asarray(im, dtype=np.float64) / 255.0


def fold_ssim(pa, pb):
    a, b = gray(pa, .5), gray(pb, .5)
    h = min(a.shape[0], b.shape[0]); w = min(a.shape[1], b.shape[1])
    return float(ssim(a[:h, :w], b[:h, :w], data_range=1.0, gaussian_weights=True, sigma=1.5, use_sample_covariance=False))


def block_mask(path):
    """Ink → text-block mask: dark pixels, closed horizontally (merges glyphs into lines) and vertically by one line gap."""
    g = gray(path)
    ink = g < 0.55
    ink = ndimage.binary_closing(ink, structure=np.ones((1, 25)))
    ink = ndimage.binary_dilation(ink, structure=np.ones((9, 1)))
    return ink


def mid_struct(pa, pb):
    """Structural comparison of a mid-article viewport, language-independent:
       0.4 · IoU of 16-px block grids of the text mask
     + 0.3 · similarity of the column-occupancy profile (where text sits horizontally: margins, column width)
     + 0.3 · similarity of ink density (how much of the viewport is text)"""
    a, b = block_mask(pa), block_mask(pb)
    h = min(a.shape[0], b.shape[0]); w = min(a.shape[1], b.shape[1]); a, b = a[:h, :w], b[:h, :w]
    def grid(m, c=16):
        H, W = m.shape[0] // c, m.shape[1] // c
        return m[:H * c, :W * c].reshape(H, c, W, c).mean(axis=(1, 3)) > 0.15
    ga, gb = grid(a), grid(b)
    iou = (ga & gb).sum() / max(1, (ga | gb).sum())
    ca, cb = a.mean(axis=0), b.mean(axis=0)
    ca = (ca > 0.05).astype(float); cb = (cb > 0.05).astype(float)
    col = 1 - np.abs(ca - cb).mean()
    da, db = a.mean(), b.mean()
    dens = 1 - abs(da - db) / max(da, db, 1e-6)
    return float(0.4 * iou + 0.3 * col + 0.3 * dens), dict(iou=float(iou), col=float(col), density=float(dens))


def sbs(paths, out, labels=('darioamodei.com', 'pkusi.com/darioamodei (private full-body render)'), scale=1.0, maxh=None):
    from PIL import ImageDraw
    ims = [Image.open(p).convert('RGB') for p in paths]
    if scale != 1.0:
        ims = [im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS) for im in ims]
    if maxh:
        ims = [im.crop((0, 0, im.width, min(im.height, maxh))) for im in ims]
    pad, top = 24, 36
    W = sum(im.width for im in ims) + pad * 3; H = max(im.height for im in ims) + top + pad
    can = Image.new('RGB', (W, H), (200, 198, 190)); d = ImageDraw.Draw(can); x = pad
    for im, lab in zip(ims, labels):
        d.text((x, 10), lab, fill=(20, 20, 20)); can.paste(im, (x, top)); x += im.width + pad
    can.save(out, optimize=True) if out.suffix == '.png' else can.save(out, quality=82)


async def capture(browser, url, vw, vh, tag, is_home, full=False):
    ctx = await browser.new_context(viewport=dict(width=vw, height=vh), device_scale_factor=1, color_scheme='light',
                                    ignore_https_errors=True)
    pg = await ctx.new_page()
    for attempt in range(3):
        try:
            await pg.goto(url, wait_until='load', timeout=60000); break
        except Exception:
            if attempt == 2: raise
            await asyncio.sleep(3)
    await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(500)
    m = await pg.evaluate(JS, is_home)
    raw = QA / 'score' / 'raw'; raw.mkdir(parents=True, exist_ok=True)
    fold = raw / f'{tag}_fold.png'
    await pg.screenshot(path=str(fold))
    mid = None
    if not is_home:
        # mid-article viewport, aligned on the same structural landmark on both sides: the middle h2 of the body
        # (headings correspond 1:1 between original and translation), placed 120 px below the viewport top
        y = await pg.evaluate('''() => { const hs = [...document.querySelectorAll('#main-content h2')];
            const h = hs[Math.floor(hs.length / 2)]; return h ? h.getBoundingClientRect().top + scrollY - 120 : null; }''')
        if y is None:
            y = int(m['body_top'] + m['main_h'] * 0.5)
        await pg.evaluate(f'window.scrollTo(0,{int(y)})'); await pg.wait_for_timeout(400)
        mid = raw / f'{tag}_mid.png'
        await pg.screenshot(path=str(mid))
        await pg.evaluate('window.scrollTo(0,0)')
    fullp = None
    if full:
        fullp = raw / f'{tag}_full.png'
        try:
            await pg.screenshot(path=str(fullp), full_page=True, timeout=90000)
        except Exception as e:
            print('full-page capture failed', tag, e); fullp = None
    await ctx.close()
    return m, fold, mid, fullp


def score_pair(mo, mz, fold_o, fold_z, mid_o, mid_z, is_home):
    spec = HOME_METRICS if is_home else ARTICLE_METRICS
    groups, detail = {}, {}
    for k, (g, w, kind, tol) in spec.items():
        if k.startswith('toc_') and k != 'toc_present' and not (mo.get('toc_present') and mz.get('toc_present')):
            if kind != 'eq':
                continue  # positional TOC metrics only when both show a TOC column (desktop)
        s = metric_score(kind, tol, mo.get(k), mz.get(k))
        detail[k] = dict(orig=mo.get(k), zh=mz.get(k), s=round(s, 3))
        groups.setdefault(g, [0, 0]); groups[g][0] += w * s; groups[g][1] += w
    gs = {g: v[0] / v[1] for g, v in groups.items()}
    gs['ssim_fold'] = fold_ssim(fold_o, fold_z)
    if not is_home:
        gs['mid_struct'], detail['mid_parts'] = mid_struct(mid_o, mid_z)
    wsum = sum(GROUP_W[g] for g in gs)
    total = 100 * sum(GROUP_W[g] * v for g, v in gs.items()) / wsum
    return round(total, 1), {g: round(v, 3) for g, v in gs.items()}, detail


def serve(directory, port):
    return subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1'], cwd=directory,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


async def run(pages, widths, label, full):
    from playwright.async_api import async_playwright
    px = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy') or os.environ.get('HTTP_PROXY') or os.environ.get('http_proxy')
    kw = {}
    if px:
        u = urllib.parse.urlparse(px)
        kw['proxy'] = {'server': f'{u.scheme}://{u.hostname}:{u.port}', 'bypass': '127.0.0.1,localhost'}
        if u.username:
            kw['proxy'].update(username=urllib.parse.unquote(u.username), password=urllib.parse.unquote(u.password or ''))
    outf = QA / 'score' / f'{label}.json'
    res = json.loads(outf.read_text()) if outf.exists() else {}
    (QA / 'sbs-full').mkdir(exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(**kw)
        async def one(page, wd):
            is_home = page == 'home'
            vw, vh = VIEWS[wd]
            ou = 'https://darioamodei.com/' + ('' if is_home else page)
            zu = (f'http://127.0.0.1:{PUB_PORT}/darioamodei/' if is_home else f'http://127.0.0.1:{PRIV_PORT}/darioamodei/{page}/')
            tag = page.replace('/', '-') + f'_{wd}'
            (mo, fo, mido, fullo), (mz, fz, midz, fullz) = await asyncio.gather(
                capture(b, ou, vw, vh, tag + '_orig', is_home, full), capture(b, zu, vw, vh, tag + '_zh', is_home, full))
            total, gs, detail = score_pair(mo, mz, fo, fz, mido, midz, is_home)
            res[f'{page}@{wd}'] = dict(score=total, groups=gs, metrics=detail, at=time.strftime('%Y-%m-%d %H:%M'))
            sbs([fo, fz], QA / 'sbs-full' / f'{tag}_fold.png')
            if mido:
                sbs([mido, midz], QA / 'sbs-full' / f'{tag}_mid.png')
            if fullo and fullz:
                sc = 0.5 if wd == 1440 else 1.0
                sbs([fullo, fullz], QA / 'sbs-full' / f'{tag}_full.jpg', scale=sc, maxh=30000)
            print(f'{page}@{wd}: {total}  {gs}', flush=True)
        sem = asyncio.Semaphore(3)
        async def guarded(pg, wd):
            async with sem:
                await one(pg, wd)
        await asyncio.gather(*(guarded(pg, wd) for pg in pages for wd in widths))
        await b.close()
    outf.write_text(json.dumps(res, indent=1, ensure_ascii=False))


def report(labels):
    runs = [json.loads((QA / 'score' / f'{l}.json').read_text()) for l in labels]
    keys = [f'{p}@{w}' for p in PAGES for w in (1440, 390)]
    print('| page @ width | ' + ' | '.join(labels) + ' |'); print('|---|' + '---|' * len(labels))
    for k in keys:
        print(f'| {k} | ' + ' | '.join(str(r.get(k, {}).get('score', '–')) for r in runs) + ' |')
    for l, r in zip(labels, runs):
        v = [r[k]['score'] for k in keys if k in r]
        if v:
            print(f'{l}: overall mean {sum(v)/len(v):.1f}, min {min(v)} over {len(v)} page-widths')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--label', default='run'); ap.add_argument('--pages', nargs='*', default=PAGES)
    ap.add_argument('--widths', nargs='*', type=int, default=[1440, 390]); ap.add_argument('--full', action='store_true')
    ap.add_argument('--report', nargs='*')
    ap.add_argument('--site', help='production build root to serve (default site/)')
    ap.add_argument('--private', help='private render root to serve (default site-private/)')
    a = ap.parse_args()
    if a.report:
        return report(a.report)
    s1, s2 = serve(Path(a.site or SITE_DIR), PUB_PORT), serve(Path(a.private or PRIV_DIR), PRIV_PORT)
    try:
        time.sleep(1)
        asyncio.run(run(a.pages, a.widths, a.label, a.full))
    finally:
        s1.kill(); s2.kill()


if __name__ == '__main__':
    main()
