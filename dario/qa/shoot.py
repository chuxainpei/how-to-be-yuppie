"""QA screenshots: original (darioamodei.com) vs localized (local build served on :8765)."""
import asyncio, json, sys
from playwright.async_api import async_playwright
ROUTES = [('home', '', ''),
 ('essay-the-adolescence-of-technology','essay/the-adolescence-of-technology','essay/the-adolescence-of-technology/'),
 ('essay-machines-of-loving-grace','essay/machines-of-loving-grace','essay/machines-of-loving-grace/'),
 ('post-we-must-pace-the-frontier-part-2','post/we-must-pace-the-frontier-part-2','post/we-must-pace-the-frontier-part-2/'),
 ('post-we-must-pace-the-frontier','post/we-must-pace-the-frontier','post/we-must-pace-the-frontier/'),
 ('post-policy-on-the-ai-exponential','post/policy-on-the-ai-exponential','post/policy-on-the-ai-exponential/'),
 ('post-the-urgency-of-interpretability','post/the-urgency-of-interpretability','post/the-urgency-of-interpretability/'),
 ('post-on-deepseek-and-export-controls','post/on-deepseek-and-export-controls','post/on-deepseek-and-export-controls/'),
 ('preview-test-essay-vs-machines','essay/machines-of-loving-grace','_preview/test-essay/')]
VIEWS = {'1440': dict(width=1440, height=1000, clip=1500), '390': dict(width=390, height=844, clip=1700)}
LOCAL = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765/darioamodei/'
only = sys.argv[2:] or None
async def main():
    async with async_playwright() as p:
        import os, urllib.parse
        px = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy') or os.environ.get('HTTP_PROXY') or os.environ.get('http_proxy')
        kw = {}
        if px:
            u = urllib.parse.urlparse(px)
            kw['proxy'] = {'server': f'{u.scheme}://{u.hostname}:{u.port}', 'bypass': '127.0.0.1,localhost'}
            if u.username: kw['proxy'].update(username=urllib.parse.unquote(u.username), password=urllib.parse.unquote(u.password or ''))
        b = await p.chromium.launch(**kw)
        metrics = {}
        for name, o, l in ROUTES:
            if only and name not in only: continue
            for vn, v in VIEWS.items():
                ctx = await b.new_context(viewport=dict(width=v['width'], height=v['height']), device_scale_factor=1, color_scheme='light', ignore_https_errors=True)
                for side, url in (('orig', 'https://darioamodei.com/' + o), ('zh', LOCAL + l)):
                    pg = await ctx.new_page()
                    await pg.goto(url, wait_until='load', timeout=45000)
                    await pg.wait_for_load_state('domcontentloaded')
                    await pg.evaluate('document.fonts.ready')
                    await pg.wait_for_timeout(400)
                    h = await pg.evaluate('(document.scrollingElement||document.body).scrollHeight')
                    m = await pg.evaluate('''() => { const q=s=>document.querySelector(s); const r=e=>e?e.getBoundingClientRect():null;
                      const t=q('h1:not([class*=name]):not(.visually-hidden)')||q('h2'); const c=q('[class*=container]');
                      const cs=t?getComputedStyle(t):null; const bs=getComputedStyle(document.body);
                      const fam=[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family+' '+f.weight);
                      return {container:r(c)&&{x:Math.round(r(c).x),w:Math.round(r(c).width)}, title:t&&{top:Math.round(r(t).top),fs:cs.fontSize,lh:cs.lineHeight,fw:cs.fontWeight},
                              body:{fs:bs.fontSize,lh:bs.lineHeight,bg:bs.backgroundColor,color:bs.color}, header:r(q('header'))&&Math.round(r(q('header')).height), fonts:[...new Set(fam)]}}''')
                    metrics[f'{name}@{vn}:{side}'] = m
                    await pg.screenshot(path=f'qa/raw/{name}_{vn}_{side}.png', clip=dict(x=0, y=0, width=v['width'], height=min(h, v['clip'])))
                    await pg.close()
                await ctx.close()
        import os
        fn='qa/raw/metrics_'+(only[0] if only else 'all')+'.json'; old={}
        old.update(metrics); json.dump(old, open(fn,'w'), indent=1, ensure_ascii=False)
        await b.close()
asyncio.run(main())
