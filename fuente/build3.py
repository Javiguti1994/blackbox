"""Construye BLACKBOX:
   out/BLACKBOX.html               copia local completa (informes incluidos) para revisar
   out/deploy/public/index.html    página publicada (sin informes)
   out/deploy/lib/informes.json    informes que entrega el servidor tras autorizar"""
import base64, json, os, re, subprocess, tempfile
H = '/home/claude'
B = H + '/fonts/node_modules/@fontsource/'
F = [('BBX Serif','bodoni-moda/files/bodoni-moda-latin-400-normal.woff2',400,'normal'),
     ('BBX Serif','bodoni-moda/files/bodoni-moda-latin-400-italic.woff2',400,'italic'),
     ('BBX Sans','hanken-grotesk/files/hanken-grotesk-latin-400-normal.woff2',400,'normal'),
     ('BBX Sans','hanken-grotesk/files/hanken-grotesk-latin-500-normal.woff2',500,'normal'),
     ('BBX Sans','hanken-grotesk/files/hanken-grotesk-latin-600-normal.woff2',600,'normal'),
     ('BBX Mono','ibm-plex-mono/files/ibm-plex-mono-latin-400-normal.woff2',400,'normal'),
     ('BBX Mono','ibm-plex-mono/files/ibm-plex-mono-latin-500-normal.woff2',500,'normal'),
     ('BBX Hand','caveat/files/caveat-latin-500-normal.woff2',500,'normal')]
css = '/* Tipografías incrustadas (OFL): Bodoni Moda, Hanken Grotesk, IBM Plex Mono, Caveat */\n' + ''.join(
    "@font-face{font-family:'%s';src:url(data:font/woff2;base64,%s) format('woff2');font-weight:%d;font-style:%s;font-display:block}\n"
    % (n, base64.b64encode(open(B + p, 'rb').read()).decode(), w, s) for n, p, w, s in F)
A = {f[:-5]: 'data:image/webp;base64,' + base64.b64encode(open(H + '/assets/' + f, 'rb').read()).decode()
     for f in sorted(os.listdir(H + '/assets')) if f.endswith('.webp')}
src = open(H + '/src2.html').read().replace('/*__FONTS__*/', css, 1)
m = re.search(r'<script>/\*__INFORMES_START__\*/(.*?)/\*__INFORMES_END__\*/</script>\n', src, re.S)
inf_js = m.group(1)
# evaluar INFORMES con node
with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False) as t:
    t.write(inf_js + '\nprocess.stdout.write(JSON.stringify(INFORMES));'); tp = t.name
INF = json.loads(subprocess.check_output(['node', tp]).decode())
def resolve(o):
    if isinstance(o, dict): return {k: resolve(v) for k, v in o.items()}
    if isinstance(o, list): return [resolve(v) for v in o]
    if isinstance(o, str) and o.startswith('asset:'): return A[o[6:]]
    return o
os.makedirs(H + '/out/deploy/public', exist_ok=True); os.makedirs(H + '/out/deploy/lib', exist_ok=True)
json.dump(resolve(INF), open(H + '/out/deploy/lib/informes.json', 'w'), ensure_ascii=False)
assets_js = lambda d: 'window.ASSETS = ' + json.dumps(d, indent=0) + ';'
# copia local completa
open(H + '/out/BLACKBOX.html', 'w').write(src.replace('/*__ASSETS__*/', assets_js(A), 1))
# versión publicada: sin bloque INFORMES ni sus imágenes exclusivas
pub = src.replace(m.group(0), '', 1)
only_inf = {a for a in re.findall(r"asset:([a-z_]+)", inf_js) if ('asset:' + a) not in pub}
pub = pub.replace('/*__ASSETS__*/', assets_js({k: v for k, v in A.items() if k not in only_inf}), 1)
open(H + '/out/deploy/public/index.html', 'w').write(pub)
print('local', os.path.getsize(H + '/out/BLACKBOX.html') // 1024, 'KB | publicada', os.path.getsize(H + '/out/deploy/public/index.html') // 1024,
      'KB | informes', os.path.getsize(H + '/out/deploy/lib/informes.json') // 1024, 'KB | fuera de la página:', sorted(only_inf))
