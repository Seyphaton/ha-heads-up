// Canvas helpers. Everything is a function of time, so any frame can be drawn on its own.
export const W = 1920, H = 1080;
export const C = { bg: '#031124', panel: '#0A1D3C', line: '#1D3A66', blue: '#0052CC', electric: '#008BFF', cyan: '#00B4FF', ice: '#B9EFFF', white: '#FFFFFF', dim: '#8FA6C4', red: '#EF4444', amber: '#F59E0B' };
export const cv = document.getElementById('c'); cv.width = W; cv.height = H;
export const g = cv.getContext('2d');
g.imageSmoothingQuality = 'high';
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const ease = (x) => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2; };
export const out = (x) => 1 - (1 - clamp(x)) ** 3;
export const mix = (a, b, x) => a + (b - a) * x;
export const mixR = (a, b, x) => a.map((v, i) => mix(v, b[i], x));
export const fade = (t, a, b, d = .25) => Math.min(out((t - a) / d), out((b - t) / d)); // in at a, out by b

const cache = new Map();
export function image(src) {
  if (!cache.has(src)) {
    cache.set(src, (async () => { const i = new Image(); i.src = src; await i.decode(); return i; })());
    if (cache.size > 60) cache.delete(cache.keys().next().value);
  }
  return cache.get(src);
}
const clips = {};
export async function clip(name) { return clips[name] ??= await (await fetch(`/work/clips/${name}/clip.json`)).json(); }
// The frame that was on screen at `sec` seconds after `mark` (or after the start of the clip).
export async function frame(name, sec, mark) {
  const c = await clip(name);
  const at = (mark ? c.marks[mark] : c.frames[0].t) + sec;
  let lo = 0, hi = c.frames.length - 1;
  while (lo < hi) { const m = (lo + hi + 1) >> 1; if (c.frames[m].t <= at) lo = m; else hi = m - 1; }
  return image(`/work/clips/${name}/${c.frames[lo].file}`);
}
export function rr(x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r); }
export function background() {
  g.globalAlpha = 1; g.fillStyle = C.bg; g.fillRect(0, 0, W, H);
  const r = g.createRadialGradient(W / 2, 420, 100, W / 2, 420, 1200);
  r.addColorStop(0, 'rgba(0,82,204,.22)'); r.addColorStop(1, 'rgba(3,17,36,0)');
  g.fillStyle = r; g.fillRect(0, 0, W, H);
}
// Shows the crop [x,y,w,h] of a source picture in the box [x,y,w,h].
export function picture(img, crop, box, { alpha = 1, r = 28, border = C.line } = {}) {
  if (alpha <= 0) return;
  g.save(); g.globalAlpha = alpha;
  g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = 50; g.shadowOffsetY = 18; g.fillStyle = '#111'; rr(...box, r); g.fill(); g.shadowColor = 'transparent';
  g.save(); rr(...box, r); g.clip(); g.drawImage(img, ...crop, ...box); g.restore();
  g.strokeStyle = border; g.lineWidth = 3; rr(...box, r); g.stroke(); g.restore();
}
export function text(s, x, y, { size = 72, weight = 700, color = C.white, align = 'left', alpha = 1, font = 'Inter Variable', max } = {}) {
  if (alpha <= 0) return 0;
  g.save(); g.globalAlpha = alpha; g.fillStyle = color; g.textAlign = align; g.textBaseline = 'alphabetic';
  g.font = `${weight} ${size}px "${font}"`;
  if (max && g.measureText(s).width > max) throw new Error(`too wide: ${s} ${g.measureText(s).width}`);
  g.fillText(s, x, y); const w = g.measureText(s).width; g.restore(); return w;
}
export function caption(t, a, b, s, { size = 76, y = 985 } = {}) {
  const k = Math.min(out((t - a) / .22), t > b - .12 ? clamp((b - t) / .12) : 1);
  if (t < a || t >= b) return;
  text(s, W / 2, y + (1 - k) * 16, { size, align: 'center', alpha: k, max: 1800 });
}
export function label(s, x, y, { alpha = 1, sub } = {}) {
  if (alpha <= 0) return;
  g.save(); g.globalAlpha = alpha; g.font = '650 36px "Inter Variable"'; const w1 = g.measureText(s).width;
  g.font = '500 36px "Inter Variable"'; const w2 = sub ? g.measureText(sub).width + 22 : 0; g.restore();
  text(s, x, y, { size: 36, weight: 650, color: C.ice, alpha });
  if (sub) text(sub, x + w1 + 22, y, { size: 36, weight: 500, color: C.dim, alpha });
  return w1 + w2;
}
export function tap(x, y, k) { // k 0..1
  if (k <= 0 || k >= 1) return;
  g.save(); g.globalAlpha = 1 - k; g.strokeStyle = '#fff'; g.lineWidth = 7; g.beginPath(); g.arc(x, y, 24 + 66 * out(k), 0, 7); g.stroke();
  g.globalAlpha = .5 * (1 - k); g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y, 26, 0, 7); g.fill(); g.restore();
}
