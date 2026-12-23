// Version B: no map. Two portraits, one sentence, the message lands with the right person.
import { W, H, C, g, clamp, mix, out, text, caption, rr } from './engine.js';
import { G, shape, glass, message, swift, spring } from './people.js';
const blob = (x, y, r, c) => { const f = g.createRadialGradient(x, y, 0, x, y, r); f.addColorStop(0, c); f.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = f; g.fillRect(0, 0, W, H); };
export async function draw(t, { T, start, end }) {
  const steps = [['home.', ['Mia', 'Ben'], T.a2 + 1.75], ['in a zone.', ['Mia'], T.a3], ['left last.', ['Ben'], T.a4 + .1]], i = steps.findLastIndex((s) => t >= s[2]), S = i < 0 ? null : steps[i], q = S ? t - S[2] : 0;
  const lit = (n) => { let v = 0, p = 0; for (const s of steps) { if (t < s[2]) break; const to = s[1].includes(n) ? 1 : -1; v = mix(p, to, swift((t - s[2]) / .65)); p = to; } return v; };
  const m = swift((t - T.a1 - .3) / .95), up = swift((t - T.a2 + .3) / .9), inn = out((t - start) / .5);
  g.fillStyle = '#050B18'; g.fillRect(0, 0, W, H); const w = t * .35, lm = Math.max(0, lit('Mia')), lb = Math.max(0, lit('Ben'));
  blob(600 + 60 * Math.sin(w), 420, 820, `rgba(109,59,245,${.20 + .20 * lm})`); blob(1320 + 60 * Math.cos(w), 440, 820, `rgba(11,150,180,${.18 + .20 * lb})`);
  const where = { Mia: [['Home', T.a2 + .5], ['Work', T.a3 - .15]], Ben: [['Home', T.a2 + .5], ['Just left', T.a4 - .15]] };
  for (const [n, x0, dev] of [['Mia', 610, 'Mia\u2019s iPhone'], ['Ben', 1310, 'Ben\u2019s Pixel']]) {
    const l = lit(n), z = (1 + .07 * Math.max(0, l) - .16 * Math.max(0, -l)) * mix(.92, 1, inn), a = inn * (1 - .62 * Math.max(0, -l)), x = x0 + (n === 'Mia' ? 1 : -1) * 20 * up, y = mix(430, 400, up) + Math.sin(t * 1.3 + x0) * 4;
    const bw = mix(236, 350, m) * z, bh = mix(486, 350, m) * z, r = mix(48, 175, m) * z;
    if (l > 0) { g.save(); g.globalAlpha = l * .9; g.shadowColor = G[n][0]; g.shadowBlur = 90; g.fillStyle = G[n][1]; g.beginPath(); g.arc(x, y, bw / 2, 0, 7); g.fill(); g.restore(); const p = (q % 1.6) / 1.6; g.save(); g.globalAlpha = .5 * l * (1 - p); g.strokeStyle = G[n][0]; g.lineWidth = 4; g.beginPath(); g.arc(x, y, bw / 2 + 80 * out(p), 0, 7); g.stroke(); g.restore(); }
    if (m < 1) { g.save(); g.globalAlpha = a * (1 - m); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 60; g.shadowOffsetY = 24; g.fillStyle = '#C9D3E2'; rr(x - bw / 2 - 11, y - bh / 2 - 11, bw + 22, bh + 22, r + 11); g.fill(); g.shadowColor = 'transparent'; g.fillStyle = '#070B14'; rr(x - bw / 2 - 7, y - bh / 2 - 7, bw + 14, bh + 14, r + 7); g.fill(); g.restore(); }
    shape(n, x, y, bw, bh, r, { alpha: a, letter: clamp(m * 2 - 1) });
    if (m < .5) { const c = a * (1 - m * 2); g.save(); g.globalAlpha = c; g.fillStyle = '#070B14'; rr(x - 38, y - bh / 2 + 16, 76, 22, 11); g.fill(); g.restore(); text('21:47', x, y - bh / 2 + 128, { size: 62, weight: 600, align: 'center', alpha: c }); }
    text(dev, x, y + 330, { size: 46, weight: 600, color: C.dim, align: 'center', alpha: inn * clamp(1 - m * 2.4) }); const nm = clamp(m * 2.4 - 1.4) * mix(1, .45, Math.max(0, -l)); text(n, x, y + mix(265, 262, up), { size: 56, weight: 700, align: 'center', alpha: nm });
    const st = where[n].filter((s) => t >= s[1]); if (st.length) { const s = st.at(-1), k = out((t - s[1]) / .35), ha = k * mix(1, .45, Math.max(0, -l)); text(s[0], x, y + 322 + (1 - k) * 22, { size: 42, weight: 550, color: G[n][0], align: 'center', alpha: ha }); }
    if (S && S[1].includes(n)) await message(x + (n === 'Mia' ? 1 : -1) * 0, y - bh / 2 - 62 - (1 - out(q / .5)) * 50, spring((q - .12) / .8), 1.02);
  }
  caption(t, T.a1, T.a2 - .25, 'People, not phones.', { y: 960, size: 96 });
  caption(t, T.a2, T.a2 + 1.6, 'Or a group that follows presence.', { y: 960, size: 84 });
  if (S) { // the sentence stays, its end rolls
    const pre = (j) => j === 2 ? 'Whoever ' : 'Whoever is ', size = 112, font = `750 ${size}px "Inter Variable"`; g.font = font; const len = (j) => g.measureText(pre(j) + steps[j][0]).width, k = swift(q / .5), L = i ? mix(len(i - 1), len(i), k) : len(0), x = W / 2 - L / 2, y = 960, a = i ? 1 : out(q / .35);
    const roll = (j, off, al) => { if (al <= 0) return; g.save(); g.font = font; g.globalAlpha = al * a; const f = g.createLinearGradient(0, y - 90, 0, y + 20); f.addColorStop(0, '#8FE3FF'); f.addColorStop(1, '#1AA0FF'); const p = i === 2 && k < 1 || j === 2 ? pre(j) : pre(0); const X = x + g.measureText(p).width; if (j === i || i === 2) { /* the start changes only for the last one */ } g.fillStyle = f; g.fillText(steps[j][0], X, y + off); g.restore(); };
    text('Whoever', x, y, { size, weight: 750, alpha: a }); g.font = font; const xi = x + g.measureText('Whoever ').width; text('is', xi, y, { size, weight: 750, alpha: a * (i === 2 ? 1 - clamp(k * 2) : 1) });
    if (i) roll(i - 1, -70 * k, 1 - clamp(k * 2)); roll(i, i ? 70 * (1 - k) : 0, i ? clamp(k * 2 - 1) : 1);
  }
}
