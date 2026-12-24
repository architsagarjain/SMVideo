// node tools/g3/shoot.js SCENE OUTDIR SCALE FRAME... | a-b   (frames relative to the cut; names are the frame + 100)
const {chromium} = require(process.env.PW || 'playwright'), http = require('http'), fs = require('fs'), path = require('path');
const [scene, out, sc, ...fr] = process.argv.slice(2), root = path.resolve(__dirname, '../..'), mime = {'.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg'};
(async () => {
  const srv = http.createServer((q, r) => { const p = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(root) || !fs.existsSync(p)) { r.writeHead(404); return r.end(); } r.writeHead(200, {'content-type': mime[path.extname(p)] || 'application/octet-stream'}); fs.createReadStream(p).pipe(r); }).listen(0, '127.0.0.1'); await new Promise((k) => srv.once('listening', k));
  fs.mkdirSync(out, {recursive: true}); const b = await chromium.launch({args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']}), p = await b.newPage({viewport: {width: 1080, height: 1350}}); p.on('console', (m) => m.type() === 'error' && console.log('page:', m.text().slice(0, 400)));
  await p.goto(`http://127.0.0.1:${srv.address().port}/tools/g3/index.html?s=${scene}&sc=${sc}`); await p.waitForFunction('window.READY||window.ERR', null, {timeout: 90000}); const e = await p.evaluate('window.ERR'); if (e) { console.log(e); process.exit(1); }
  for (const a of fr) { const [s, t] = a.includes(':') ? a.split(':').map(Number) : [+a, +a]; for (let f = s; f <= t; f++) { const u = await p.evaluate((f) => { window.draw(f); return document.querySelector('canvas').toDataURL('image/jpeg', 0.95); }, f); fs.writeFileSync(`${out}/${String(f + 100).padStart(3, '0')}.jpg`, Buffer.from(u.split(',')[1], 'base64')); } }
  console.log(scene, JSON.stringify(await p.evaluate('window.INFO||null'))); await b.close(); srv.close();
})();
