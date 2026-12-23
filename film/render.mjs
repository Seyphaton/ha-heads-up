// node render.mjs frames 1.2 3.4 ...  -> work/frames/*.png      node render.mjs video <from> <to> <file> [fps]
import http from 'http'; import fs from 'fs'; import path from 'path'; import { spawn } from 'child_process'; import { fileURLToPath } from 'url'; import { createRequire } from 'module';
const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const { chromium } = createRequire(path.join(ROOT, 'work/package.json'))('playwright');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.json': 'application/json', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  const f = path.join(ROOT, u);
  if (!/^\/(film|work|images)\//.test(u) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});
await new Promise((r) => srv.listen(0, '127.0.0.1', r));
const b = await chromium.launch(), page = await b.newPage();
page.on('pageerror', (e) => console.error('page', e.message)); page.on('requestfailed', (r) => console.error('failed', r.url())); page.on('response', (r) => r.status() >= 400 && !r.url().includes('favicon') && console.error(r.status(), r.url()));
await page.goto(`http://127.0.0.1:${srv.address().port}/film/index.html?v=${process.env.PRESENCE || 'map'}`); await page.waitForFunction('window.ready', null, { timeout: 15000 });
const [mode, ...a] = process.argv.slice(2);
if (mode === 'frames') {
  fs.mkdirSync(`${ROOT}/work/frames`, { recursive: true });
  for (const t of a) fs.writeFileSync(`${ROOT}/work/frames/${(+t < 0 ? 'thumb' : Number(t).toFixed(2).padStart(5, '0'))}.png`, Buffer.from(await page.evaluate((t) => shot(t), +t), 'base64'));
} else {
  const [from, to, file, fps = 30] = a;
  const ff = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', fps, '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709', file], { stdio: ['pipe', 'inherit', 'inherit'] });
  const n = Math.round((to - from) * fps);
  for (let i = 0; i < n; i++) { const s = await page.evaluate((t) => shot(t, .97), +from + i / fps); if (!ff.stdin.write(Buffer.from(s, 'base64'))) await new Promise((r) => ff.stdin.once('drain', r)); }
  ff.stdin.end(); await new Promise((r) => ff.on('close', r));
}
await b.close(); srv.close();
