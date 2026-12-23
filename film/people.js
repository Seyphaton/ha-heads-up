// Shared by both versions of the presence scene: portraits, message card, glass.
import { W, H, C, g, cv, clamp, mix, out, text, rr, image } from './engine.js';
export const G = { Mia: ['#A78BFA', '#6D3BF5'], Ben: ['#2DD4BF', '#0B7FA8'] };
export const spring = (x) => x <= 0 ? 0 : x >= 1.6 ? 1 : 1 - Math.exp(-6.5 * x) * Math.cos(7.5 * x); // small overshoot
export const swift = (x) => { x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10); };
export function shape(n, x, y, w, h, r, { alpha = 1, letter = 1, ring = 0 } = {}) { // a portrait; also the phone it grows out of
  if (alpha <= 0) return; g.save(); g.globalAlpha = alpha; g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = Math.min(w, h) * .25; g.shadowOffsetY = h * .07;
  const f = g.createLinearGradient(x - w / 2, y - h / 2, x + w / 2, y + h / 2); f.addColorStop(0, G[n][0]); f.addColorStop(1, G[n][1]); g.fillStyle = f; rr(x - w / 2, y - h / 2, w, h, r); g.fill(); g.shadowColor = 'transparent';
  const s = g.createLinearGradient(0, y - h / 2, 0, y + h * .1); s.addColorStop(0, 'rgba(255,255,255,.28)'); s.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = s; g.fill();
  if (ring) { g.strokeStyle = '#fff'; g.lineWidth = ring; g.stroke(); } g.restore();
  if (letter > 0) text(n[0], x, y + Math.min(w, h) * .18, { size: Math.min(w, h) * .5, weight: 650, align: 'center', alpha: alpha * letter });
}
export function glass(x, y, w, h, r, alpha = 1, tint = 'rgba(16,30,58,.62)') {
  if (alpha <= 0) return; g.save(); g.globalAlpha = alpha; g.shadowColor = 'rgba(0,0,0,.45)'; g.shadowBlur = 50; g.shadowOffsetY = 16; g.fillStyle = '#0B1830'; rr(x, y, w, h, r); g.fill(); g.restore();
  g.save(); g.globalAlpha = alpha; rr(x, y, w, h, r); g.clip(); g.filter = 'blur(26px) saturate(1.5)'; g.drawImage(cv, x - 60, y - 60, w + 120, h + 120, x - 60, y - 60, w + 120, h + 120); g.filter = 'none'; g.fillStyle = tint; g.fillRect(x, y, w, h); g.restore();
  g.save(); g.globalAlpha = alpha; const l = g.createLinearGradient(0, y, 0, y + h); l.addColorStop(0, 'rgba(255,255,255,.38)'); l.addColorStop(1, 'rgba(255,255,255,.08)'); g.strokeStyle = l; g.lineWidth = 2; rr(x + 1, y + 1, w - 2, h - 2, r); g.stroke(); g.restore();
}
export async function message(x, y, k, s = 1) { // the notification, x/y = top center
  if (k <= 0) return; const a = clamp(k * 1.6), z = s * mix(.7, 1, k), w = 430 * z, h = 112 * z, X = x - w / 2, logo = await image('/film/on_dark_512.png');
  glass(X, y, w, h, 34 * z, a, 'rgba(30,44,74,.72)'); g.save(); g.globalAlpha = a; g.drawImage(logo, X + 18 * z, y + 20 * z, 72 * z, 72 * z); g.restore();
  text('Garage is open', X + 106 * z, y + 50 * z, { size: 33 * z, weight: 650, alpha: a }); text('Open for 10 minutes.', X + 106 * z, y + 88 * z, { size: 27 * z, weight: 450, color: '#C3D0E4', alpha: a });
}
