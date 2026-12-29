import sys,asyncio; sys.path.insert(0,'/home/claude/work'); from t import *
async def main():
    serve(8220)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); g=await b.new_page(viewport=dict(width=780,height=1680)); await g.goto('http://127.0.0.1:8220/film/page2.html'); await g.evaluate("Promise.all(['800 100px Changa','900 80px Anybody'].map(f=>document.fonts.load(f,'حديدة 06')))"); await g.wait_for_timeout(400)
        await g.evaluate("document.body.style.background='#f1eee6'"); await g.screenshot(path='film/pg/all.png'); await g.evaluate("document.body.style.background='transparent'")
        for i in range(1,6): await g.evaluate("i=>document.querySelectorAll('.l').forEach(e=>e.style.visibility=e.id==='e'+i?'visible':'hidden')",i); await g.screenshot(path=f'film/pg/e{i}.png',omit_background=True)
        await b.close()
asyncio.run(main())
