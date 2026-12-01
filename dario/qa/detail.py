import asyncio, os, urllib.parse
from playwright.async_api import async_playwright
U='http://127.0.0.1:8765/darioamodei/_preview/test-essay/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w,h in ((1440,1000),(390,844)):
            ctx = await b.new_context(viewport=dict(width=w,height=h), color_scheme='light')
            pg = await ctx.new_page(); await pg.goto(U, wait_until='load'); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'qa/test-essay_full_{w}.png', full_page=True)
            if w==1440:
                r = pg.locator('#fnref\\:1 .ref'); await r.scroll_into_view_if_needed(); await r.hover(); await pg.wait_for_timeout(300)
                bb = await r.bounding_box()
                await pg.screenshot(path='qa/test-essay_tooltip_1440.png', clip=dict(x=380,y=max(bb['y']-250,0),width=680,height=500))
                await pg.evaluate("document.documentElement.setAttribute('data-color-mode','dark')"); await pg.goto(U+'#footnotes'); await pg.wait_for_timeout(300)
                await pg.evaluate("document.documentElement.setAttribute('data-color-mode','dark')"); await pg.wait_for_timeout(300)
                await pg.screenshot(path='qa/test-essay_footnotes_dark_1440.png')
            await ctx.close()
        await b.close()
asyncio.run(main())
