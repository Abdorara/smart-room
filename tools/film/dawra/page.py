# page.py out.jpg w h dpr mobile lang viewAt list-of-js scale cols
import sys,json,asyncio,io,re,os
from PIL import Image
sys.path.insert(0,'/home/claude/w'); import shot; from shot import *
async def route(r):
    u=r.request.url
    if 'cdn.jsdelivr.net/npm/three@0.170.0' in u:
        f=ROOT+'/node_modules/three/'+u.split('three@0.170.0/')[1]; return await r.fulfill(path=f,content_type='text/javascript')
    print('BLOCK',u[:90]); await r.abort()
async def main():
    out,w,h,dpr,mob,lang=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),sys.argv[5]=='1',sys.argv[6]; J=json.loads(sys.argv[7]); k=float(sys.argv[8]); c=int(sys.argv[9]); still=os.environ.get('STILL','1'); serve()
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS); x=await b.new_context(viewport=dict(width=w,height=h),device_scale_factor=dpr,has_touch=mob,is_mobile=mob); g=await x.new_page(); watch(g); await g.route(re.compile('^https://'),route)
        if still!='0': await g.add_init_script(f'self.still={still};self.clock="2027-01-02T09:00:00Z"')
        await g.goto(f'http://127.0.0.1:{PORT}/site/dawra/index.html#{lang}'); await g.evaluate('dawra.ready'); ims=[]
        if still=='0': await g.wait_for_timeout(2500)
        for j in J:
            r=await g.evaluate('async s=>{const r=await eval(s);return r===undefined?null:String(r)}',j); 
            if r and r!='null': print('->',r[:900])
            if still!='0': await g.evaluate('()=>{dawra.tick(.001);for(let i=0;i<200;i++)dawra.tick(.02);dawra.paint()}')
            else: await g.wait_for_timeout(300)
            ims.append(Image.open(io.BytesIO(await g.screenshot(type='png'))).convert('RGB'))
        ims=[i.resize((int(i.width*k),int(i.height*k)),Image.LANCZOS) for i in ims]; W=max(i.width for i in ims); HH=max(i.height for i in ims); S=Image.new('RGB',(W*c,HH*((len(ims)+c-1)//c)),(30,30,30))
        for i,m in enumerate(ims): S.paste(m,(i%c*W,i//c*HH))
        S.save(out,quality=90); await b.close()
if __name__=="__main__": asyncio.run(main())
