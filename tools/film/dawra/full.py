# full.py out w h dpr mob lang scale : whole page in one picture, panels one below the other
import sys,asyncio,io,re; sys.path.insert(0,'/home/claude/w'); from shot import *; import page
async def main():
    out,w,h,dpr,mob,lang,k=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),sys.argv[5]=='1',sys.argv[6],float(sys.argv[7]); serve(8132); ims=[]
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); x=await b.new_context(viewport=dict(width=w,height=h),device_scale_factor=dpr,has_touch=mob,is_mobile=mob); g=await x.new_page(); watch(g); await g.route(re.compile('^https://'),page.route)
        await g.add_init_script('self.still=1;self.clock="2027-01-02T09:00:00Z"'); await g.goto(f'http://127.0.0.1:8132/site/dawra/index.html#{lang}'); await g.evaluate('dawra.ready')
        print(lang,w,await g.evaluate('()=>{const W=innerWidth,o=[];document.querySelectorAll("main *,header *").forEach(e=>{const r=e.getBoundingClientRect();if(r.width&&(r.right>W+1||r.left<-1)&&!e.closest("#stage")&&!e.closest(".vh"))o.push(e.tagName+"."+e.className+"#"+e.id+" "+Math.round(r.left)+".."+Math.round(r.right))});return [document.documentElement.scrollWidth,document.querySelector("#p1").offsetHeight,document.querySelector("#p2").offsetHeight,document.querySelector("#p3").offsetHeight,document.querySelector("#p4").offsetHeight,document.querySelector("#stage").offsetHeight,...o.slice(0,8)].join(" | ")}'))
        await g.evaluate('dawra.put();dawra.put("rih");document.querySelector("#jobs button").click();document.querySelectorAll("#jobs button")[2].click()')
        H=await g.evaluate('document.querySelector("#bikes").offsetTop'); E=await g.evaluate('document.documentElement.scrollHeight'); y=H-60
        while y<E-1:
            await g.evaluate(f'scrollTo(0,{y})'); await g.wait_for_timeout(120); ims.append(Image.open(io.BytesIO(await g.screenshot())).convert('RGB')); y+=h-70
        await b.close()
    ims=[i.resize((int(i.width*k),int(i.height*k)),Image.LANCZOS) for i in ims]; S=Image.new('RGB',(sum(i.width+8 for i in ims),ims[0].height),(120,120,120)); X=0
    for i in ims: S.paste(i,(X,0)); X+=i.width+8
    S.save(out,quality=88)
if __name__=='__main__': asyncio.run(main())
