# python3 perf.py [root] site ... : what a phone has to do for each picture of the page
import asyncio,sys,json; sys.path.insert(0,sys.path[0])
from shot import ARGS,serve
from playwright.async_api import async_playwright
import snap,re
ROOT=sys.argv[1]; SITES=sys.argv[2:]; TAG=ROOT.rstrip('/').split('/')[-1]
JS='''(()=>{const S=self.__p={f:[],cur:null,glmem:0,tex:0,maxpx:0};const px=(a)=>{const n=a.length;if(n>=9)return (a[3]||0)*(a[4]||0);const s=a[n-1];return s&&(s.width||s.videoWidth||0)*(s.height||0)||0};
const GC=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,o){const g=GC.call(this,t,o);if(!g||g.__w||!/webgl/.test(t))return g;g.__w=1;S.gl=g;S.cv=this;S.o=o;let fb=null;const tri=(m,c)=>m===4?c/3:0;const w=(n,f)=>{const q=g[n];if(!q)return;g[n]=function(...a){f(a);return q.apply(g,a)}};
w('bindFramebuffer',a=>{fb=a[1]});const d=(m,c,i=1)=>{const k=S.cur;if(!k)return;k.d++;k.t+=tri(m,c)*i;if(fb)k.off++;};w('drawElements',a=>d(a[0],a[1]));w('drawArrays',a=>d(a[0],a[2]));w('drawElementsInstanced',a=>d(a[0],a[1],a[4]));w('drawArraysInstanced',a=>d(a[0],a[2],a[3]));
w('texImage2D',a=>{S.tex+=px(a);if(S.cur)S.cur.up+=px(a)});w('texSubImage2D',a=>{const n=a.length;const s=a[n-1];const v=n>=9?(a[4]||0)*(a[5]||0):(s&&s.width*s.height||0);S.tex+=S.init?0:v;if(S.cur)S.cur.up+=v});w('bufferData',a=>{if(S.cur)S.cur.b+=(a[1]&&a[1].byteLength)||0});w('bufferSubData',a=>{if(S.cur)S.cur.b+=(a[2]&&a[2].byteLength)||0});return g};
const R=requestAnimationFrame.bind(self);self.requestAnimationFrame=cb=>R(t=>{const k=S.cur={d:0,t:0,off:0,up:0,b:0,js:0,gpu:0};const a=performance.now();try{cb(t)}finally{k.js=performance.now()-a;S.cur=null;if(k.d&&S.gl){const b=performance.now(),q=new Uint8Array(4);S.gl.bindFramebuffer(S.gl.FRAMEBUFFER,null);S.gl.readPixels(0,0,1,1,6408,5121,q);k.gpu=performance.now()-b}S.f.push(k)}});
self.__lt=[];try{new PerformanceObserver(l=>l.getEntries().forEach(e=>__lt.push(e.duration))).observe({entryTypes:['longtask']})}catch{}})()'''
SUM='''()=>{const f=__p.f.splice(0),g=f.filter(k=>k.d),med=(a,k)=>{a=a.map(x=>x[k]).sort((x,y)=>x-y);return a.length?a[a.length>>1]:0},mx=(a,k)=>Math.max(0,...a.map(x=>x[k]));const c=__p.cv;return {raf:f.length,drawn:g.length,draws:med(g,'d'),shadow:med(g,'off'),ktri:Math.round(med(g,'t')/1e3),up:Math.round(med(g,'up')/1e3),upmax:Math.round(mx(g,'up')/1e3),kb:Math.round(med(g,'b')/1e3),js:+med(g,'js').toFixed(1),jsmax:+mx(f,'js').toFixed(0),gpu:Math.round(med(g,'gpu')),mpx:c?+(c.width*c.height/1e6).toFixed(2):0,texM:+(__p.tex/1e6).toFixed(1)}}'''
async def main():
    port=8800+hash(ROOT)%100; serve(port,ROOT)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for s in SITES:
            c=await b.new_context(viewport=dict(width=390,height=844),device_scale_factor=3,has_touch=True,is_mobile=True); await c.route(re.compile('^https://'),snap.cdn);  g=await c.new_page(); g.on('pageerror',lambda e:print('  ERR',str(e)[:160])); await g.add_init_script(JS)
            await g.goto(f'http://127.0.0.1:{port}/{s}/index.html#en'); await g.wait_for_timeout(9000); await g.evaluate('__p.f.length=0;__p.init=1'); await g.wait_for_timeout(4000); idle=await g.evaluate(SUM); await g.screenshot(path=f'shot-{TAG}-{s}.png')
            cd=await c.new_cdp_session(g); H=await g.evaluate('document.documentElement.scrollHeight'); 
            await cd.send('Performance.enable'); M=lambda r:{m['name']:m['value'] for m in r['metrics']}; m0=M(await cd.send('Performance.getMetrics')); await g.evaluate('__p.f.length=0')
            for i in range(3):
                await cd.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[dict(x=195,y=640)]))
                for k in range(14): await cd.send('Input.dispatchTouchEvent',dict(type='touchMove',touchPoints=[dict(x=195,y=640-k*32)])); await g.wait_for_timeout(25)
                await cd.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[])); await g.wait_for_timeout(500)
            m1=M(await cd.send('Performance.getMetrics')); cpu={k:round((m1[n]-m0[n])*1000) for k,n in (('style','RecalcStyleDuration'),('layout','LayoutDuration'),('script','ScriptDuration'))}; cpu['y']=await g.evaluate('Math.round(scrollY)')
            sc=await g.evaluate(SUM); await g.evaluate('scrollTo(0,document.documentElement.scrollHeight*.93)'); await g.wait_for_timeout(2500); await g.evaluate('__p.f.length=0'); await g.wait_for_timeout(2500); end=await g.evaluate(SUM)
            print(f"{s:10} H{H:6} canvas {idle['mpx']}Mpx tex {idle['texM']}M"); [print('   ',n,{k:v for k,v in q.items() if k not in('mpx','texM')}) for n,q in (('idle  ',idle),('scroll',{**sc,**cpu}),('bottom',end))]; await c.close()
        await b.close()
asyncio.run(main())
