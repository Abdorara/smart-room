import sys; from shot import *
async def main():
    pg = sys.argv[1]; serve(8390)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=ARGS); c = await b.new_context(viewport=dict(width=1080, height=1920)); g = await c.new_page(); await g.goto(f'http://127.0.0.1:8390/film/{pg}.html'); await g.evaluate('document.fonts.ready'); os.makedirs('T', exist_ok=True)
        for i in await g.evaluate('[...document.querySelectorAll(".t")].map(e=>e.id)'): await g.evaluate('i=>document.querySelectorAll(".t").forEach(e=>e.classList.toggle("on",e.id===i))', i); await g.wait_for_timeout(120); await g.screenshot(path=f'T/{pg}-{i}.png', omit_background=True)
        await b.close()
asyncio.run(main())
