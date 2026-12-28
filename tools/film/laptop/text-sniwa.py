import asyncio,base64
from playwright.async_api import async_playwright
f=lambda n:base64.b64encode(open('/home/claude/work/sn/site/sniwa/fonts/'+n,'rb').read()).decode()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1080,'height':1920})
        css=f'<style>@font-face{{font-family:R;src:url(data:font/woff2;base64,{f("rakkas-latin.woff2")})}}@font-face{{font-family:Z;font-weight:800;src:url(data:font/woff2;base64,{f("zain-latin-800.woff2")})}}body{{margin:0;background:transparent;width:1080px;height:1920px;position:relative;color:#fff;text-align:center}}p{{position:absolute;left:0;right:0;top:222px;margin:0;font:400 98px/.96 R}}small{{position:absolute;left:0;right:0;top:418px;font:800 33px/1.2 Z}}b{{position:absolute;left:0;right:0;top:1262px;font:400 84px/1 R;text-shadow:0 0 34px rgb(0 0 0/.95),0 0 70px rgb(0 0 0/.9),0 2px 8px rgb(0 0 0/.7)}}</style>'
        await pg.set_content(css+'<p>Fill the box.<br>It closes itself.</p><small>Website 5 of 100</small>'); await pg.evaluate("Promise.all([document.fonts.load('80px R'),document.fonts.load('800 30px Z')])"); await pg.wait_for_timeout(300); await pg.screenshot(path='text.png',omit_background=True)
        await pg.set_content(css+'<b>Comment SWEETS<br>and try it yourself</b>'); await pg.evaluate("document.fonts.load('80px R')"); await pg.wait_for_timeout(300); await pg.screenshot(path='key.png',omit_background=True)
        await pg.set_viewport_size({'width':120,'height':140}); await pg.set_content('<style>body{margin:0;background:transparent}</style><svg width="120" height="140" viewBox="0 0 24 28"><path d="M3 2v19.2l4.7-4.4 3.1 7.2 3.7-1.6-3.1-7.1h6.5z" fill="#111" stroke="#fff" stroke-width="1.7" stroke-linejoin="round"/></svg>'); await pg.screenshot(path='cur.png',omit_background=True); await b.close()
asyncio.run(main())
