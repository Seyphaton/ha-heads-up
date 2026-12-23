// Version A: a night map from above. Buildings lean away from the middle of the picture, like on a 3D map.
import { W, H, C, g, clamp, mix, out, text, caption, rr } from './engine.js';
import { shape, glass, message, swift, spring } from './people.js';
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, R = (a, b) => a + rnd() * (b - a);
const XS = [-2350, -2080, -1830, -1560, -1300, -1080, -860, -560, -300, 190, 420, 640, 900, 1150, 1420, 1690, 1950, 2230], YS = [-1500, -1260, -1010, -780, -540, -310, -60, 240, 500, 740, 990, 1230, 1480];
const AVX = [-300, 1150, -1560], AVY = [-60, 740], HOME = [-700, 34], WORK = [530, -190];
const riverX = (y) => 20 + 70 * Math.sin(y / 330 + .5) - y * .08, inPark = (x, y) => x > 190 && x < 420 && y > 240 && y < 500;
const B = [];
for (let i = 0; i < XS.length - 1; i++) for (let j = 0; j < YS.length - 1; j++) {
  const x0 = XS[i] + 26, x1 = XS[i + 1] - 26, y0 = YS[j] + 26, y1 = YS[j + 1] - 26, nx = Math.max(2, Math.round((x1 - x0) / 84)), ny = 2, city = Math.exp(-(((x0 + x1) / 2 - 620) ** 2 + ((y0 + y1) / 2 + 200) ** 2) / 5e5);
  for (let a = 0; a < nx; a++) for (let b = 0; b < ny; b++) {
    const w = (x1 - x0) / nx, h = (y1 - y0) / ny, cx = x0 + (a + .5) * w, cy = y0 + (b + .5) * h, bw = w * R(.62, .86), bh = h * R(.58, .84);
    if (inPark(cx, cy) || Math.abs(cx - riverX(cy)) < 128 || Math.hypot(cx - HOME[0], cy - HOME[1]) < 72 || Math.hypot(cx - WORK[0], cy - WORK[1]) < 92 || rnd() < .06) continue;
    B.push({ cx, cy, w: bw, h: bh, z: R(12, 30) + city * R(30, 120), t: rnd() });
  }
}
B.push({ cx: HOME[0], cy: HOME[1], w: 96, h: 74, z: 34, hot: 'home' }, { cx: WORK[0], cy: WORK[1], w: 118, h: 104, z: 130, hot: 'work' });
const trees = Array.from({ length: 40 }, () => [R(218, 392), R(268, 474), R(7, 14)]);
const round = (p, r = 46) => { const o = [p[0]]; for (let i = 1; i < p.length - 1; i++) { const [a, b, c] = [p[i - 1], p[i], p[i + 1]], u = (q) => { const d = Math.hypot(q[0] - b[0], q[1] - b[1]); return [b[0] + (q[0] - b[0]) / d * r, b[1] + (q[1] - b[1]) / d * r]; }, s = u(a), e = u(c); for (let k = 0; k <= 10; k++) { const t = k / 10; o.push([(1 - t) ** 2 * s[0] + 2 * t * (1 - t) * b[0] + t * t * e[0], (1 - t) ** 2 * s[1] + 2 * t * (1 - t) * b[1] + t * t * e[1]]); } } o.push(p.at(-1)); return o; };
const walk = (p, u) => { const L = p.slice(1).map((q, i) => Math.hypot(q[0] - p[i][0], q[1] - p[i][1])); let s = u * L.reduce((a, b) => a + b, 0); const done = [p[0]]; for (let i = 0; i < L.length; i++) { if (s <= L[i]) { const f = s / L[i], q = [mix(p[i][0], p[i + 1][0], f), mix(p[i][1], p[i + 1][1], f)]; return [q, [...done, q]]; } s -= L[i]; done.push(p[i + 1]); } return [p.at(-1), done]; };
const M0 = [-770, 212], B0 = [-630, 212], RM = round([M0, [-770, 240], [-300, 240], [-300, -60], [530, -60], [530, -88]]), RB = round([B0, [-630, 240], [-165, 240]], 24);
export async function draw(t, { T, start, end }) {
  const m0 = 52.85 - 50.1 + T.a2, m1 = m0 + 1.65, b0 = T.a4 - .55, b1 = b0 + 1.35, k = swift((t - T.a2 + .5) / 2.0), drift = (t - start) / (end - start);
  const z = Math.exp(mix(Math.log(2.75), Math.log(1.06), k)) * (1 + .03 * drift), cam = [mix(-700, -85, k), mix(130, 62, k)], rot = mix(-.10, .045, k) + .02 * drift, ca = Math.cos(rot), sa = Math.sin(rot), OY = 440;
  const P = (x, y, h = 0) => { const dx = (x - cam[0]) * z, dy = (y - cam[1]) * z, q = 1 / (1 - h * z * .0006); return [W / 2 + (dx * ca - dy * sa) * q, OY + (dx * sa + dy * ca) * q]; };
  const path = (pts, close) => { g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(...P(...p)) : g.moveTo(...P(...p))); if (close) g.closePath(); };
  g.fillStyle = '#0B1B3A'; g.fillRect(0, 0, W, H); g.lineCap = g.lineJoin = 'round';
  path([[190, 240], [420, 240], [420, 500], [190, 500]], 1); g.fillStyle = '#14504A'; g.fill();
  const rv = []; for (let y = -1700; y <= 1700; y += 40) rv.push([riverX(y), y]); path(rv); g.strokeStyle = '#0B3C80'; g.lineWidth = 185 * z; g.stroke(); g.strokeStyle = '#0D4796'; g.lineWidth = 160 * z; g.stroke();
  for (const [w, c, av] of [[30, '#26447A', 0], [44, '#3A64A8', 1]]) { g.strokeStyle = c; g.lineWidth = w * z; for (const x of XS) if (AVX.includes(x) == av) { path([[x, -1700], [x, 1700]]); g.stroke(); } for (const y of YS) if (AVY.includes(y) == av) { path([[-2600, y], [2600, y]]); g.stroke(); } }
  for (const [x, y, r] of trees) { const p = P(x, y, 10); g.fillStyle = '#2A8570'; g.beginPath(); g.arc(...p, r * z, 0, 7); g.fill(); }
  const um = swift((t - m0) / (m1 - m0)), ub = swift((t - b0) / (b1 - b0)), [mp, mt] = walk(RM, um), [bp, bt] = walk(RB, ub);
  const homeOn = 1 - swift((ub - .5) / .4), workOn = swift((t - m1 + .15) / .5), zin = spring((t - T.a2 - .5) / .8);
  const zone = (c, r, on) => { const p = P(...c), q = r * z * Math.max(0, zin); if (q <= 1) return; g.save(); const f = g.createRadialGradient(...p, q * .2, ...p, q); f.addColorStop(0, `rgba(0,150,255,${.10 + .20 * on})`); f.addColorStop(1, `rgba(0,150,255,${.05 + .30 * on})`); g.fillStyle = f; g.beginPath(); g.arc(...p, q, 0, 7); g.fill(); g.strokeStyle = `rgba(90,200,255,${.3 + .7 * on})`; g.lineWidth = 3.5; g.stroke(); const w = (t * .6) % 1; g.strokeStyle = `rgba(90,200,255,${.45 * on * (1 - w)})`; g.beginPath(); g.arc(...p, q * (1 + w * .25), 0, 7); g.stroke(); g.restore(); };
  zone([-700, 130], 205, homeOn); zone([530, -130], 190, workOn);
  const trail = (pts, u, c) => { if (u <= 0) return; g.save(); path(pts); g.globalAlpha = .9; g.strokeStyle = c; g.shadowColor = c; g.shadowBlur = 24; g.lineWidth = 11 * z; g.stroke(); g.restore(); };
  trail(mt, um, '#8B6CFF'); trail(bt, ub, '#22C3C0');
  // buildings, the far ones first
  const mid = cam; const list = B.map((b) => [Math.hypot(b.cx - mid[0], b.cy - mid[1]), b]).filter(([d]) => d * z < 1350).sort((a, b) => b[0] - a[0]);
  for (const [, b] of list) {
    const c = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, q]) => [b.cx + a * b.w / 2, b.cy + q * b.h / 2]), lo = c.map((p) => P(...p)), hi = c.map((p) => P(...p, b.z)), on = b.hot === 'home' ? homeOn : b.hot === 'work' ? workOn : 0;
    const far = [0, 1, 2, 3].map((i) => [i, Math.hypot((lo[i][0] + lo[(i + 1) % 4][0]) / 2 - W / 2, (lo[i][1] + lo[(i + 1) % 4][1]) / 2 - OY)]).sort((a, b) => b[1] - a[1]);
    for (const [i] of far) { const j = (i + 1) % 4; g.beginPath(); g.moveTo(...lo[i]); g.lineTo(...lo[j]); g.lineTo(...hi[j]); g.lineTo(...hi[i]); g.closePath(); g.fillStyle = b.hot ? (i % 2 ? '#2A62A8' : '#3673BE') : i % 2 ? '#182E56' : '#20396A'; g.fill(); }
    g.beginPath(); hi.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.closePath(); g.save(); if (b.hot) { g.shadowColor = `rgba(120,200,255,${on})`; g.shadowBlur = 46; g.fillStyle = `rgb(${mix(66, 196, on) | 0},${mix(108, 226, on) | 0},${mix(176, 255, on) | 0})`; } else { const v = b.t * 9 | 0; g.fillStyle = `rgb(${46 + v},${76 + v},${128 + v})`; } g.fill(); g.restore(); g.strokeStyle = 'rgba(255,255,255,.05)'; g.lineWidth = 1; g.stroke();
  }
  const v = g.createRadialGradient(W / 2, 430, 640, W / 2, 430, 1300); v.addColorStop(0, 'rgba(3,17,36,0)'); v.addColorStop(1, 'rgba(3,17,36,.8)'); g.fillStyle = v; g.fillRect(0, 0, W, H);
  const lo = g.createLinearGradient(0, 640, 0, H); lo.addColorStop(0, 'rgba(3,17,36,0)'); lo.addColorStop(.62, 'rgba(3,17,36,.93)'); g.fillStyle = lo; g.fillRect(0, 640, W, 440);
  const tag = (s, c, h, a) => { const p = P(...c, h); text(s, p[0], p[1], { size: 34, weight: 650, color: '#DCEBFF', align: 'center', alpha: a }); };
  // pins: a phone first, then the person
  const flip = clamp((t - T.a1 - .35) / .7), pins = [['Mia', mp, 'Mia\u2019s iPhone'], ['Ben', bp, 'Ben\u2019s Pixel']], r = mix(92, 48, k), top = {};
  for (const [n, at, ph] of pins) {
    const sx = n === 'Mia' ? mix(-60, -14, k) * (1 - um) : mix(60, 14, k) * (1 - ub), p = P(...at), x = p[0] + sx, y = p[1] - r * 1.45, f = Math.abs(Math.cos(Math.PI * swift(flip))) || .001, person = flip > .5; top[n] = [x, y - r];
    g.save(); g.fillStyle = 'rgba(0,0,0,.4)'; g.beginPath(); g.ellipse(p[0] + sx, p[1] + 3, r * .42, r * .15, 0, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(x - r * .36, y + r * .86); g.lineTo(x, y + r * 1.42); g.lineTo(x + r * .36, y + r * .86); g.fill(); g.restore();
    g.save(); g.translate(x, 0); g.scale(f, 1); g.translate(-x, 0);
    if (person) shape(n, x, y, r * 2, r * 2, r, { ring: r * .1 });
    else { g.save(); g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 30; g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y, r * 1.05, 0, 7); g.fill(); g.restore(); g.fillStyle = '#16233D'; rr(x - r * .36, y - r * .66, r * .72, r * 1.32, r * .16); g.fill(); g.fillStyle = '#7F93B5'; rr(x - r * .29, y - r * .57, r * .58, r * 1.14, r * .09); g.fill(); }
    g.restore();
    const a = 1 - k * 1.6; text(person ? n : ph, x, y - r - 30, { size: 46, weight: 650, align: 'center', alpha: clamp(a) * clamp(Math.abs(flip - .5) * 4) });
  }
  tag('Home', [-700, 130 + 245], 0, homeOn * k * clamp((t - T.a2 - 1) / .4) * .9 + .1 * k); tag('Work', [530, -130 + 232], 0, k * (.45 + .55 * workOn));
  // one bar: who gets the message now
  const steps = [['At home', ['Mia', 'Ben'], T.a2 + 1.35], ['In zone Work', ['Mia'], m1 - .1], ['Last to leave', ['Ben'], b1 - .25], [0, 0, 1e9]], i = steps.findIndex((s, q) => t >= s[2] && t < steps[q + 1][2]);
  const width = (s) => { g.font = '650 58px "Inter Variable"'; return g.measureText(s[0]).width + 150 + s[1].length * 82; };
  if (i >= 0) {
    const s = steps[i], q = t - s[2], e = spring(q / .75), w = i ? mix(width(steps[i - 1]), width(s), e) : width(s) * mix(.7, 1, e), a = i ? 1 : out(q / .3), h = 124, x = W / 2 - w / 2, y = 806 + (i ? 0 : (1 - out(q / .4)) * 50);
    glass(x, y, w, h, h / 2, a); const c = clamp((q - (i ? .12 : 0)) / .28); text(s[0], x + 54, y + 82, { size: 58, weight: 650, alpha: a * c });
    s[1].forEach((n, j) => { const z2 = spring((q - .2 - j * .1) / .7) * (i === 0 && n === 'Mia' ? 1 - swift((t - m0 - .45) / .35) : 1); if (z2 > 0) shape(n, x + w - 74 - (s[1].length - 1 - j) * 82, y + h / 2, 84 * z2, 84 * z2, 42 * z2, { ring: 4 }); });
    const kk = spring((q - .3) / .7), gone = i < 2 ? 1 - swift((t - (i ? b0 + .2 : m0 - .1)) / .3) : 1, ns = s[1], cx = ns.reduce((v, n) => v + top[n][0], 0) / ns.length, cy = Math.min(...ns.map((n) => top[n][1]));
    await message(clamp(cx, 260, W - 260), cy - 122, kk * gone, .92);
  }
  caption(t, T.a1, T.a2 - .2, 'People, not phones.', { y: 1010 }); caption(t, T.a2, end, 'Or a group that follows presence.', { y: 1030, size: 62 });
}
