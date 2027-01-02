import sys,base64; sys.path.insert(0,'/home/claude/w'); from pw import *
import io; from PIL import Image
async def main():
    serve(8104)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); g=await b.new_page(viewport=dict(width=1200,height=1000)); watch(g); await g.route(re.compile('^https://'),route)
        v='{"yaw":-0.46,"el":0.45,"d":9.6,"y":0.02}'; await g.goto('http://127.0.0.1:8104/probe.html?v='+v); await g.wait_for_function('self.ok',timeout=60000)
        for i in 'qamh dar smid jouz khal khmir'.split():
            u=await g.evaluate(f"B.ST.noKnife=1;B.set('{i}');B.tick(.01);B.paint();document.querySelector('#c').toDataURL('image/png')"); im=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))); im.save(f'out/still-{i}.png'); im.resize((1000,833),Image.LANCZOS).save(f'site/tarf/still-{i}.webp',quality=74,method=6)
        await b.close()
asyncio.run(main())
