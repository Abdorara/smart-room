# python3 lock.py          : writes the protection line (Content-Security-Policy) and the fingerprints of three.js into every page
# python3 lock.py --check  : changes nothing, says which page needs it (run it before every push)
# Run it again after each change of an inline <script> or of the import map: with an old fingerprint the browser refuses the script.
import re,sys,os,glob,json,hashlib,base64
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'../..'); CHECK='--check' in sys.argv
CDN='https://cdn.jsdelivr.net/npm/three@0.170.0/'; PRINTS=json.load(open(os.path.join(HERE,'three-0.170.0.json')))
NEEDS={'examples/jsm/loaders/GLTFLoader.js':['examples/jsm/utils/BufferGeometryUtils.js']}
def page(f):
    t=old=open(f,encoding='utf-8',newline='').read(); d=os.path.dirname(f); front=f.replace('\\','/').endswith('portfolio/index.html')
    code=t+''.join(open(j,encoding='utf-8').read() for j in glob.glob(d+'/*.js') if os.path.getsize(j)<400000)
    for h in re.findall(r'<[a-z][^>]*\son[a-z]+\s*=\s*["\']',t): raise SystemExit(f'{f}: inline handler {h[:60]}, use addEventListener')
    def importmap(m):
        o=json.loads(m[1]); im=o['imports']; use=[]
        for k,u in im.items():
            if not u.startswith(CDN): raise SystemExit(f'{f}: {u} is not the fixed version of three.js')
            if k.endswith('/'): use+=[u[len(CDN):]+x for x in sorted(set(re.findall(re.escape(k)+r'([\w./-]+\.js)',code)))]
            else: use.append(u[len(CDN):])
        for u in list(use): use+=[x for x in NEEDS.get(u,[]) if x not in use]
        o['integrity']={CDN+u:PRINTS[u] for u in use}; return '<script type="importmap">'+json.dumps(o,separators=(',',':'))+'</script>'
    t=re.sub(r'<script type="importmap">(.*?)</script>',importmap,t,flags=re.S)
    inline=[m[1] for m in re.finditer(r'<script(?![^>]*\ssrc=)[^>]*>(.*?)</script>',t,flags=re.S)]
    prints=' '.join("'sha256-"+base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()+"'" for s in inline)
    fonts='fonts.googleapis.com' in code; wasm='meshopt' in code; three=CDN in t
    rule="; ".join(x for x in ["default-src 'self'",
        "script-src 'self'"+(' '+prints if prints else '')+(' '+CDN if three else '')+(" 'wasm-unsafe-eval'" if wasm else ''),
        "style-src 'self' 'unsafe-inline'"+(' https://fonts.googleapis.com' if fonts else ''), "font-src 'self' data:"+(' https://fonts.gstatic.com' if fonts else ''),
        "img-src 'self' data: blob:","connect-src 'self' data: blob:","media-src 'self' blob:","worker-src 'self' blob:","frame-src "+("'self'" if front else "'none'"),"object-src 'none'","base-uri 'none'","form-action 'self'"])
    line=f'<meta http-equiv="Content-Security-Policy" content="{rule}">'
    t=re.sub(r'\n?<meta http-equiv="Content-Security-Policy"[^>]*>','',t); t,n=re.subn(r'(<meta charset="?utf-8"?>)',lambda m:m[1]+'\n'+line,t,count=1,flags=re.I)
    if not n: raise SystemExit(f'{f}: no <meta charset="utf-8">')
    if t!=old and not CHECK: open(f,'w',encoding='utf-8',newline='').write(t)
    return t!=old
files=sorted(glob.glob(ROOT+'/sites/*/index.html'))+[ROOT+'/portfolio/index.html']; todo=[os.path.relpath(f,ROOT) for f in files if page(f)]
print(('needs lock.py: ' if CHECK else 'written: ')+', '.join(todo) if todo else f'all {len(files)} pages are protected'); sys.exit(bool(todo) and CHECK)
