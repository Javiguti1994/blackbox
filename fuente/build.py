"""Ensambla BLACKBOX: incrusta tipografías e imágenes en un único index.html."""
import base64, json, os
H = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(H, 'node_modules', '@fontsource')
F = [('BBX Serif', 'bodoni-moda/files/bodoni-moda-latin-400-normal.woff2', 400, 'normal'),
     ('BBX Serif', 'bodoni-moda/files/bodoni-moda-latin-400-italic.woff2', 400, 'italic'),
     ('BBX Sans', 'hanken-grotesk/files/hanken-grotesk-latin-400-normal.woff2', 400, 'normal'),
     ('BBX Sans', 'hanken-grotesk/files/hanken-grotesk-latin-500-normal.woff2', 500, 'normal'),
     ('BBX Sans', 'hanken-grotesk/files/hanken-grotesk-latin-600-normal.woff2', 600, 'normal'),
     ('BBX Mono', 'ibm-plex-mono/files/ibm-plex-mono-latin-400-normal.woff2', 400, 'normal'),
     ('BBX Mono', 'ibm-plex-mono/files/ibm-plex-mono-latin-500-normal.woff2', 500, 'normal'),
     ('BBX Hand', 'caveat/files/caveat-latin-500-normal.woff2', 500, 'normal')]
css = ''.join("@font-face{font-family:'%s';src:url(data:font/woff2;base64,%s) format('woff2');font-weight:%d;font-style:%s;font-display:block}\n"
              % (n, base64.b64encode(open(os.path.join(B, p), 'rb').read()).decode(), w, s) for n, p, w, s in F)
A = {}
ad = os.path.join(H, 'assets')
for f in sorted(os.listdir(ad)):
    if f.endswith('.webp'):
        A[f[:-5]] = 'data:image/webp;base64,' + base64.b64encode(open(os.path.join(ad, f), 'rb').read()).decode()
assets = 'window.ASSETS = ' + json.dumps(A, indent=0) + ';'
src = open(os.path.join(H, 'src.html')).read()
src = src.replace('/*__FONTS__*/', '/* Tipografías incrustadas (OFL): Bodoni Moda, Hanken Grotesk, IBM Plex Mono */\n' + css, 1).replace('/*__ASSETS__*/', assets, 1)
os.makedirs(os.path.join(H, 'dist'), exist_ok=True)
open(os.path.join(H, 'dist', 'index.html'), 'w').write(src)
print('dist/index.html', len(src) // 1024, 'KB')
