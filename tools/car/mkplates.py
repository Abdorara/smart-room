import json, os, re
D = 'site/lamaa'; X = json.load(open('extra.json')); o = '// where the car, its windows and its lamps are on each picture. z: which part lies in each small square (1 outside, 2 glass, 3 wheels, 4 lamps)\nconst un = s => s.replace(/(.)\\((\\d+)\\)/g, (m, c, n) => c.repeat(+n));\nexport const PLATES = {\n'
rle = lambda s: re.sub(r'(.)\1{4,}', lambda m: f'{m[1]}({len(m[0])})', s)
for n in ('desk', 'phone', 'rear'):
    f = f'{D}/{n}-meta.json'
    if not os.path.exists(f): continue
    m = json.load(open(f)); z = rle(m.pop('z')); e = X.get(n, {}); body = ', '.join(f'{k}:{json.dumps(v)}' for k, v in m.items() if n != 'rear' or k in ('pw', 'ph', 'win')); body += ''.join(f', {k}:{v}' for k, v in e.items()); body += '' if n == 'rear' else f", z:un('{z}')"; o += f'  {n}:{{ {body} }},\n'
open(f'{D}/plates.js', 'w').write(o+'};\n')
