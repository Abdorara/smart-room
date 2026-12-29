import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); g=await b.new_page(viewport=dict(width=900,height=700)); await g.goto('http://127.0.0.1:8123/site/film.html'.replace('film.html','mini.html')); await g.set_content('<style>@font-face{font-family:M;src:url(http://127.0.0.1:8123/site/layl-abyad/fonts/marhey.woff2)}body{margin:0;background:#000;color:#fff;font:700 400px/700px M;text-align:center}</style><div dir=rtl>ريحة</div>'); await g.wait_for_timeout(800); await g.screenshot(path='word.png'); await b.close()
asyncio.run(main())
