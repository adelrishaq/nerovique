// Usage: node render.cjs <outDir> [fps] [t0] [t1] [stepSec]
// Serves this folder, calls window.renderAt(t) per frame and saves JPEGs.
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = __dirname;
const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.otf': 'font/otf', '.woff2': 'font/woff2', '.wav': 'audio/wav', '.jpg': 'image/jpeg' };
const srv = http.createServer((q, r) => { const p = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(root) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); });
(async () => {
  const [out, fps = 30, t0 = 0, t1 = 21.4, step] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  await new Promise(res => srv.listen(0, res));
  const port = srv.address().port;
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const pg = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  pg.on('console', m => { if (m.type() === 'error') console.log('PAGE ERR', m.text()); });
  pg.on('pageerror', e => console.log('PAGE EXC', e.message));
  await pg.goto(`http://127.0.0.1:${port}/index.html`);
  await pg.waitForFunction('window.READY === true', null, { timeout: 60000 });
  const dt = step ? +step : 1 / +fps;
  let i = 0;
  for (let t = +t0; t < +t1 - 1e-6; t += dt, i++) {
    await pg.evaluate(tt => window.renderAt(tt), t);
    await pg.screenshot({ path: path.join(out, `f_${String(i).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 92 });
    if (i % 60 === 0) console.log('frame', i, t.toFixed(2));
  }
  await b.close(); srv.close();
})();
