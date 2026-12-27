import asyncio
from playwright.async_api import async_playwright
import base64
f=base64.b64encode(open('/home/claude/h/site/fonts/unbounded.woff2','rb').read()).decode()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1080,'height':1920})
        await pg.set_content(f'<style>@font-face{{font-family:U;src:url(data:font/woff2;base64,{f});font-weight:200 900}}body{{margin:0;background:transparent;width:1080px;height:1920px;position:relative}}p{{position:absolute;left:0;right:0;top:228px;margin:0;text-align:center;font:800 62px/1.12 U;color:#fff;letter-spacing:-.045em}}small{{position:absolute;left:0;right:0;top:384px;text-align:center;font:600 30px/1.2 U;color:#fff;letter-spacing:-.03em}}</style><p>Open the roof before<br>you book the visit.</p><small>Website 2 of 100</small>'); await pg.evaluate("document.fonts.load('800 62px U')"); await pg.wait_for_timeout(300); await pg.screenshot(path='text.png',omit_background=True)
        await pg.set_viewport_size({'width':120,'height':140}); await pg.set_content('<style>body{margin:0;background:transparent}</style><svg width="120" height="140" viewBox="0 0 24 28"><path d="M3 2v19.2l4.7-4.4 3.1 7.2 3.7-1.6-3.1-7.1h6.5z" fill="#111" stroke="#fff" stroke-width="1.7" stroke-linejoin="round"/></svg>'); await pg.screenshot(path='cur.png',omit_background=True); await b.close()
asyncio.run(main())
