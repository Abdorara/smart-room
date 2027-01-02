# python3 attack.py [root] [sites...] : plays a bad visitor on every site.
#  1 typed : code written into every text box (the length limit removed), then every order button
#  2 stored: everything the site keeps in the browser is replaced, value by value, by code, then the site is opened again
#    (most of these without 3D, because that is quicker)
#  3 link  : code and reserved words behind the # of the address
# "RUN" means the code ran. "BREAK" means the page stopped with an error. Both must be zero.
import asyncio,sys,re,json,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../phone'))
from playwright.async_api import async_playwright; from shot import ARGS,serve; from snap import cdn
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=sys.argv[1] if len(sys.argv)>1 else os.path.join(HERE,'../../sites')
S=sys.argv[2:] or sorted(d for d in os.listdir(ROOT) if os.path.exists(f'{ROOT}/{d}/index.html')); PORT=8790
X='"><img src=x onerror="self.__hit=(self.__hit||0)+1"><b y=\''
LINKS=['constructor','toString','__proto__','%22%3E%3Cimg%20src=x%20onerror=self.__hit=1%3E','javascript:self.__hit=1']
def leaves(o,p=()):
    if isinstance(o,dict):
        for k,v in o.items(): yield from leaves(v,p+(k,))
    elif isinstance(o,list):
        for i,v in enumerate(o): yield from leaves(v,p+(i,))
    yield p
def put(o,p,v):
    if not p: return v
    o=json.loads(json.dumps(o)); t=o
    for k in p[:-1]: t=t[k]
    t[p[-1]]=v; return o
TYPE='''x=>{const o=[];for(const i of document.querySelectorAll('input:not([type]),input[type=text],input[type=email],textarea')){i.removeAttribute('maxlength');i.value=x;i.dispatchEvent(new Event('input',{bubbles:true}));i.dispatchEvent(new Event('change',{bubbles:true}));o.push(i.id||i.name)}return o}'''
CLICK='''()=>{let n=0;for(const b of document.querySelectorAll('button')){if(n++>70)break;try{b.click()}catch{}}}'''
async def main():
    import socketserver; socketserver.BaseServer.handle_error=lambda *a:None; serve(PORT,ROOT); bad=0
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for s in S:
            async def open_(hash='en',store=None,wait=2500,flat=False):
                c=await b.new_context(viewport=dict(width=390,height=844),has_touch=True,is_mobile=True); await c.route(re.compile('^https://'),cdn); g=await c.new_page(); g.err=[]
                g.on('pageerror',lambda e:g.err.append(str(e)[:150]) if 'creating WebGL context' not in str(e) else None); g.on('dialog',lambda d:asyncio.ensure_future(d.dismiss())); g.on('console',lambda m:g.err.append(m.text[:190]) if 'Content Security Policy' in m.text and '__hit' not in m.text and 'inline event handler' not in m.text else None)
                if flat: await g.add_init_script("{const g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...a){return /webgl/.test(t)?null:g.call(this,t,...a)}}")
                if store: await g.add_init_script(f"if(self===top&&!self.__set){{self.__set=1;const o={json.dumps(store)};for(const k in o)localStorage.setItem(k,o[k])}}")
                await g.goto(f'http://127.0.0.1:{PORT}/{s}/index.html#{hash}'); await g.wait_for_timeout(wait); return c,g
            hit=lambda g:g.evaluate("self.__hit||0"); out=[]
            c,g=await open_(wait=5000); boxes=await g.evaluate(TYPE,X); await g.evaluate(CLICK); await g.wait_for_timeout(600); await g.evaluate(TYPE,X); await g.wait_for_timeout(700)
            if await hit(g): out.append('RUN typed')
            if g.err: out.append('BREAK typed '+g.err[0])
            links=await g.evaluate("[...document.querySelectorAll('a[href*=\"wa.me\"]')].map(a=>a.href)"); raw=[l for l in links if re.search('[<>"]',l)]
            if raw: out.append('RAW text in a link')
            keep=await g.evaluate("Object.fromEntries(Object.entries(localStorage).filter(([k])=>k!=='light-weak'))"); await c.close(); n=0
            for k,v in keep.items():
                try: o=json.loads(v); tries=[(q,json.dumps(put(o,q,w))) for q in leaves(o) for w in (X,None,[X],-5)]
                except ValueError: tries=[((),X),((),'constructor')]
                seen=set()
                for q,t in tries:
                    if (q,t) in seen or n>70: continue
                    seen.add((q,t)); n+=1; c,g=await open_(hash='',store={**keep,k:t},wait=700,flat=n%8!=1); await g.evaluate(CLICK) if n%5==0 else None; await g.wait_for_timeout(150)
                    if await hit(g): out.append(f'RUN stored {k}{list(q)}')
                    if g.err: out.append(f'BREAK stored {k}{list(q)} {g.err[0]}')
                    await c.close()
            for h in LINKS:
                c,g=await open_(hash=h,wait=1800)
                if await hit(g): out.append('RUN link '+h)
                if g.err: out.append('BREAK link '+h+' '+g.err[0])
                await c.close()
            bad+=len(out); print(s,'ok' if not out else '',f'boxes {len(boxes)}, kept {list(keep)}, tries {n}',*('\n   '+x for x in dict.fromkeys(out)),flush=True)
        await b.close()
    print('TOTAL',bad); sys.exit(bool(bad))
if __name__=='__main__': asyncio.run(main())
