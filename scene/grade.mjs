// Turns the two renders into security camera pictures: infrared grey, lens distortion, noise, vignette, time stamp.
import fs from 'fs'; import path from 'path'; import { createRequire } from 'module';
const W = path.join(import.meta.dirname, '../work'); const { chromium } = createRequire(W + '/package.json')('playwright');
const b = await chromium.launch(), p = await b.newPage();
for (const [kind, time, name] of [['dry', '08:51:07', 'BASEMENT'], ['wet', '08:53:02', 'BASEMENT'], ['garage', '21:47:30', 'GARAGE']]) {
  const d = await p.evaluate(async ([src, time, name]) => {
    const i = new Image(); i.src = src; await i.decode(); const w = 1600, h = 900, c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: true });
    g.drawImage(i, 0, 0, w, h); const s = g.getImageData(0, 0, w, h), o = g.createImageData(w, h); let r = 7; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647 - .5;
    const k = .13, z = 1 / (1 + k * .75);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const u = (x - w / 2) / (w / 2), v = (y - h / 2) / (w / 2), q = u * u + v * v, f = z * (1 + k * q), sx = Math.min(w - 1, Math.max(0, w / 2 + u * f * w / 2 | 0)), sy = Math.min(h - 1, Math.max(0, h / 2 + v * f * w / 2 | 0)), j = (sy * w + sx) * 4;
      let L = (.35 * s.data[j] + .5 * s.data[j + 1] + .15 * s.data[j + 2]) / 255; L = Math.pow(L, .82) * 1.12; L = L * L * (3 - 2 * L) * .55 + L * .45; L *= 1 - .38 * Math.pow(q, 1.2);
      L = L * 255 + rnd() * 16 + (y % 3 === 0 ? -2 : 0); const e = (y * w + x) * 4; o.data[e] = L; o.data[e + 1] = L * 1.005; o.data[e + 2] = L * .99; o.data[e + 3] = 255;
    }
    g.putImageData(o, 0, 0); g.filter = 'blur(.7px)'; g.drawImage(c, 0, 0); g.filter = 'none';
    g.font = '600 34px "JetBrains Mono", Menlo, monospace'; g.textBaseline = 'top'; const T = (t, x, a) => { g.textAlign = a; g.lineWidth = 6; g.strokeStyle = 'rgba(0,0,0,.75)'; g.strokeText(t, x, 138); g.fillStyle = '#fff'; g.fillText(t, x, 138); };
    T(name, 40, 'left'); T('CAM 1', w - 40, 'right');
    return c.toDataURL('image/jpeg', .9);
  }, ['data:image/png;base64,' + fs.readFileSync(`${W}/base_${kind}.png`).toString('base64'), time, name]);
  fs.writeFileSync(`${W}/basement_${kind}.jpg`, Buffer.from(d.split(',')[1], 'base64'));
}
await b.close();
