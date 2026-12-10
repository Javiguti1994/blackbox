// Servidor local que imita Vercel (estáticos de public/ + funciones de api/) para probar.
const http = require('http'), fs = require('fs'), path = require('path');
const root = require('path').join(__dirname, '..');
http.createServer(async (req, res) => {
  const u = new URL(req.url, 'http://x');
  const m = /^\/api\/([a-z]+)$/.exec(u.pathname);
  if (m && fs.existsSync(path.join(root, 'api', m[1] + '.js'))) {
    req.query = Object.fromEntries(u.searchParams);
    return require(path.join(root, 'api', m[1] + '.js'))(req, res);
  }
  const f = path.join(root, 'public', u.pathname === '/' ? 'index.html' : u.pathname);
  if (f.startsWith(path.join(root, 'public')) && fs.existsSync(f) && fs.statSync(f).isFile()) {
    res.setHeader('Content-Type', f.endsWith('.html') ? 'text/html; charset=utf-8' : 'application/octet-stream');
    return fs.createReadStream(f).pipe(res);
  }
  res.statusCode = 404; res.end('404');
}).listen(process.env.PORT || 3000, () => console.log('listo'));
