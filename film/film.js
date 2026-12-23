import { fade, W, H, C, g, clamp, ease, out, mix, mixR, image, frame, background, picture, text, caption, label, tap, rr } from './engine.js';
const V = await (await fetch('/work/voice.json')).json(), T = {}, E = {};
for (const l of V.lines) { T[l.name] = l.start; E[l.name] = l.end; }
const box = await (await fetch('/work/clips/intro.json')).json(), ackAt = (await (await fetch('/work/clips/boxes.json')).json()).ack;
export const LENGTH = V.length;
const S = [], scene = (a, b, draw) => S.push({ a, b, draw });
const P = (t, a, d = .6) => ease((t - a) / d), clipPng = (n) => image(`/work/clips/${n}.png`);
const right = (b, k) => [mix(W + 40, b[0], k), b[1], b[2], b[3]];
const card = (b, { alpha = 1, fill = C.panel, border = C.line, r = 28 } = {}) => { g.save(); g.globalAlpha = alpha; g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 40; g.shadowOffsetY = 14; g.fillStyle = fill; rr(...b, r); g.fill(); g.shadowColor = 'transparent'; g.strokeStyle = border; g.lineWidth = 3; g.stroke(); g.restore(); };

// ---------- 1. The problem ----------
const AUTOS = [['leak_by_hand', 'Water leak alert'], ['copy_door', 'Back door alert'], ['copy_window', 'Window alert'], ['copy_washer', 'Washer done']];
const CX = 88, CW = 416, CG = 26, CC = [0, 0, 1000, 1500], CH = CW * 1.5, CY = 150;
scene(0, T.p2 - .35, async (t) => {
  const im = await clipPng('auto_one_phone'), a = P(t, -.2), b = P(t, 1.3);
  label('Automation \u201CWater leak alert\u201D', 166, 118);
  picture(im, [0, 165, 1000, 195], [160, 150, 1600, 312], { alpha: a });
  picture(im, [0, 765, 1000, 195], [160, mix(560, 510, b), 1600, 312], { alpha: b });
  caption(t, 2.6, T.p2 - .35, 'One automation, one phone.');
});
scene(T.p2 - .35, T.p3 - .3, async (t) => {
  const p = clamp((t - T.p2) / (T.p3 - T.p2 - .5)) ** 1.3, im = await frame('editor', p * 5.9, 'scroll');
  label('Automation \u201CWater leak alert\u201D', 146, 78);
  picture(im, [0, mix(770, 1232, p), 1000, 463], [140, 104, 1640, 760]);
  caption(t, T.p2 - .2, T.p3 - .3, 'A second phone, a speaker, a reminder.');
});
async function copies(t, alpha = 1) {
  for (let i = 0; i < 4; i++) {
    const k = i ? P(t, T.p3 - .35 + i * .4, .7) : 1, x = CX + i * (CW + CG), b = right([x, CY, CW, CH], k);
    if (k <= 0) continue;
    label(AUTOS[i][1], b[0] + 4, CY - 24, { alpha }); picture(await clipPng('auto_' + AUTOS[i][0]), CC, b, { alpha });
    const m = out((t - T.p4 - .9 - i * .3) / .3);
    if (m > 0) { const f = CW / 1000, r = box[AUTOS[i][0]]; g.save(); g.globalAlpha = m * alpha; g.strokeStyle = C.amber; g.lineWidth = 6; g.fillStyle = 'rgba(245,158,11,.22)'; rr(b[0] + 8, b[1] + (r.y * 2 - 4) * f, CW - 16, (r.height * 2 + 8) * f, 10); g.fill(); g.stroke(); g.restore(); }
  }
}
scene(T.p3 - .3, T.p5 - .4, async (t) => {
  await copies(t);
  const q = P(t, T.p4 + 2.3, .5); if (q > 0) picture(await clipPng('auto_leak_by_hand'), [36, 853, 620, 104], [610, mix(812, 790, q), 700, 117], { alpha: q, r: 18, border: C.amber });
  caption(t, T.p3 - .1, T.p4 - .4, 'All of it copied for the next alert.');
  caption(t, T.p4 - .1, T.p5 - .4, 'New phone? Edit each copy.');
});
scene(T.p5 - .4, T.h1 - .5, async (t) => {
  await copies(t, .13);
  [['p5', 'Sent to devices, not to people'], ['p6', 'Nothing on the dashboard'], ['p7', 'Nobody sees who takes care of it']].forEach(([n, s], i) => {
    const k = out((t - T[n]) / .4), y = 360 + i * 185; if (k <= 0) return;
    g.save(); g.globalAlpha = k; g.strokeStyle = C.red; g.lineWidth = 13; g.lineCap = 'round'; g.beginPath(); g.moveTo(262, y - 50); g.lineTo(312, y); g.moveTo(312, y - 50); g.lineTo(262, y); g.stroke(); g.restore();
    text(s, 370 + (1 - k) * 40, y, { size: 84, alpha: k, max: 1450 });
  });
});
// ---------- 2. This is Heads Up: channels ----------
scene(T.h1 - .5, T.h2 - .15, async (t) => {
  const k = out((t - T.h1 + .4) / .6), z = mix(.86, 1, k), logo = await image('/film/on_dark_512.png');
  g.save(); g.globalAlpha = k; g.drawImage(logo, W / 2 - 170 * z, 190 + (1 - k) * 30, 340 * z, 340 * z); g.restore();
  text('Heads Up', W / 2, 720, { size: 170, weight: 800, align: 'center', alpha: k });
  text('Notifications for Home Assistant', W / 2, 830, { size: 60, weight: 500, color: C.ice, align: 'center', alpha: out((t - T.h1 - .1) / .5) });
});
const SW = 560, SH = 350, slot = (i) => [80 + (i % 3) * (SW + 40), 62 + Math.floor(i / 3) * 438, SW, SH], BIG = [330, 60, 1260, 787.5];
const wave = (x, y, r, a, k) => { g.save(); g.globalAlpha = a; g.strokeStyle = C.cyan; g.lineWidth = 13 * k; g.lineCap = 'round'; g.beginPath(); g.arc(x, y, r, -.75, .75); g.stroke(); g.restore(); };
// The six channels are 3D scenes in one style (scene/devices.py); banner, popup and inbox show real recordings on their screens.
const still = (n, s) => image(`/work/seq/dev_${n}/${String(Math.round(clamp(s * 30 + 1, 1, n === 'speech' ? 105 : 75))).padStart(4, '0')}.jpg`);
const bubble = (s, x, y, k, a) => { if (a <= 0) return; g.save(); g.font = `700 ${64 * k}px "Inter Variable"`; const w = g.measureText(s).width + 80 * k; g.globalAlpha = a; g.fillStyle = 'rgba(3,17,36,.86)'; g.strokeStyle = C.cyan; g.lineWidth = 4 * k; rr(x, y, w, 124 * k, 62 * k); g.fill(); g.stroke(); g.restore(); text(s, x + 40 * k, y + 84 * k, { size: 64 * k, alpha: a }); };
const dev = (n) => async (b, t, s) => {
  picture(await still(n, s - .2), [0, 0, 1280, 800], b); const k = b[2] / 1260;
  if (n === 'speech') bubble('\u201CGarage is open\u201D', b[0] + 590 * k, b[1] + 70 * k, k, out((s - 1.1) / .4));
};
const CHANNELS = [['c1', 'Banner', dev('banner')], ['c2', 'Popup', dev('popup')], ['c3', 'Push', dev('push')], ['c4', 'Speech', dev('speech')], ['c5', 'Email', dev('email')], ['c6', 'Inbox', dev('inbox')]];
const gridEnd = T.a1 - .5;
scene(T.h2 - .15, gridEnd, async (t) => {
  const first = T.c1 - .45, lift = P(t, first, .5);
  for (let i = 0; i < 6; i++) { // empty places that fill up
    const b = slot(i), k = out((t - T.h2 - .7 - i * .12) / .4) * .9; if (k <= 0) continue;
    g.save(); g.globalAlpha = k; g.strokeStyle = C.line; g.lineWidth = 3; g.setLineDash([14, 12]); rr(...b, 28); g.stroke(); g.restore();
    text(CHANNELS[i][1], b[0] + SW / 2, b[1] + SH + 52, { size: 44, weight: 650, color: C.ice, align: 'center', alpha: P(t, E.c6 + .6, .5) });
  }
  const m = out((t - T.h2) / .4) * (1 - lift); // the message itself
  if (m > 0) { const b = [560, 330, 800, 250]; card(b, { alpha: m, fill: '#2A2210', border: C.amber }); text('Garage is open', W / 2, 450, { size: 80, align: 'center', alpha: m }); text('Open for 10 minutes.', W / 2, 525, { size: 48, weight: 500, color: '#E3D3AE', align: 'center', alpha: m }); }
  const order = [];
  for (let i = 0; i < 6; i++) {
    const at = T[CHANNELS[i][0]] - .45; if (t < at) continue;
    const next = i < 5 ? T[CHANNELS[i + 1][0]] - .75 : E.c6 + .5, inn = P(t, at, .7), home = P(t, next, .7);
    order.push([home < 1 ? 1 : 0, i, mixR(right(BIG, inn), slot(i), home), t - at]);
  }
  for (const [, i, b, s] of order.sort((a, b) => a[0] - b[0])) await CHANNELS[i][2](b, t, s);
  caption(t, T.h2, first + .1, 'One action, the channels you pick.', { y: 1010 });
  for (let i = 0; i < 6; i++) { const at = T[CHANNELS[i][0]] - .1; caption(t, at, i < 5 ? T[CHANNELS[i + 1][0]] - .55 : E.c6 + .6, CHANNELS[i][1], { y: 1010 }); if (i === 2 || i === 4) text('Illustration', W - 60, 1040, { size: 32, weight: 500, color: C.dim, align: 'right', alpha: fade(t, at, T[CHANNELS[i + 1][0]] - .55) }); }
  caption(t, E.c6 + .9, gridEnd, 'Pick one, or several.', { y: 1010 });
});
// ---------- 3. People and presence ----------
const presence = await import(new URLSearchParams(location.search).get('v') === 'people' ? './presence_people.js' : './presence_map.js');
scene(gridEnd, T.o1 - .45, (t) => presence.draw(t, { T, start: gridEnd, end: T.o1 - .45 }));
// ---------- 4. Policies ----------
const POL = [['o2', 'Remind', 'leak_reminder', 'Leak reminder'], ['o3', 'Escalate', 'leak_nobody_reacts', 'Leak: nobody reacts'], ['o4', 'Quiet at night', 'quiet_at_night', 'Quiet at night'], ['o5', 'Wait until home', 'wait_until_home', 'Wait until home']];
const POLSUB = ['every 10 minutes, up to 3 times', 'after 5 minutes, to more people', '22:00 to 07:00, sent quietly', 'held for people who are away'];
const polCrop = (n) => [62, box['pol ' + n].y * 3 - 38, 1166, 226];
scene(T.o1 - .45, T.e0 - .5, async (t) => {
  const up = P(t, T.o2 - .85, .5);
  text('Policies decide what happens next.', W / 2, mix(560, 0, up), { size: 92, align: 'center', alpha: out((t - T.o1 + .3) / .4) * (1 - up) });
  for (let i = 0; i < 4; i++) {
    const [l, n, f, name] = POL[i], k = P(t, T[l] - .55, .7); if (k <= 0) continue;
    const b = right([760, 46 + i * 222, 1070, 1070 * 226 / 1166], k);
    text(n, 90, b[1] + 92, { size: 68, alpha: k, max: 640 }); text(POLSUB[i], 90, b[1] + 154, { size: 42, weight: 550, color: C.ice, alpha: k, max: 660 }); picture(await clipPng('pol_' + f), polCrop(name), b);
  }
  caption(t, T.o6 - .1, T.e0 - .5, 'Set once, outside your automations.', { y: 1010 });
});
// ---------- 5. In action ----------
scene(T.e0 - .5, T.e1 - .35, async (t) => {
  text('Let\u2019s see it in action.', W / 2, 500, { size: 120, align: 'center', alpha: out((t - T.e0 + .5) / .3) });
  text('A water leak in the basement', W / 2, 640, { size: 68, weight: 550, color: C.ice, align: 'center', alpha: out((t - T.e0 - 1.3) / .4) });
});
const formEnd = T.e2 - 1.0;
scene(T.e1 - .35, formEnd, async (t) => {
  const j = P(t, T.e1 + 1.0, .6), l = P(t, T.e1 + 1.5, .6);
  if (j < 1) { label('Automation \u201CWater leak alert, new\u201D', 146, 230, { alpha: 1 - j }); picture(await clipPng('form_row'), [0, 1462, 1290, 268], [140, 260, 1640, 341], { alpha: 1 - j }); }
  picture(await clipPng('form_leak_channels'), [20, 1757, 1250, 375], right([390, 40, 1140, 342], j)); picture(await clipPng('form_leak_audience'), [20, 1757, 1250, 475], right([390, 420, 1140, 433], l));
  caption(t, T.e1 - .2, formEnd, 'One Heads Up action, for everyone at home.', { y: 1000 });
});
const FULL = [0, 0, 2950, 1845], NEAR = [420, 170, 2110, 1319.7], STAGE = [250, 40, 1420, 888], LEFT = [60, 190, 1000, 625.4], TABF = [0, 0, 2460, 1680], TABN = [60, 330, 1170, 799], TB = [1110, 260, 750, 512];
const wet = T.e2 + .35;
scene(formEnd, T.e5 - .5, async (t) => {
  const s = t - wet, z = ease((t - T.e3 - .3) / 3.2), j = P(t, T.e4 - .5, .9);
  picture(await frame('leak_ben', s, 'wet'), mixR(FULL, NEAR, z), mixR(STAGE, LEFT, j));
  if (j > 0) { const b = right(TB, j); picture(await frame('leak_tab', s, 'wet'), mixR(TABF, TABN, P(t, T.e4 + 1.1, 1.2)), b); label('Kitchen tablet', b[0] + 6, b[1] - 26); label('Ben\u2019s screen', 66, 164, { alpha: j }); }
  caption(t, formEnd + .1, T.e2 - .1, 'Ben\u2019s screen', { y: 1025 });
  caption(t, T.e2, T.e3 - .3, 'Water in the basement.', { y: 1025 });
  caption(t, T.e3 - .1, T.e4 - .5, 'Ben is at home: a popup with the camera picture.', { y: 1025, size: 68 });
  caption(t, T.e4 - .2, T.e5 - .5, 'And a banner on the wall tablet.', { y: 1010 });
});
const later = E.e5 + .5;
scene(T.e5 - .5, later, async (t) => {
  const b = [140, 300, 1640, 1640 * 226 / 1166], c = polCrop('Leak: nobody reacts'), m = out((t - T.e5 - 1.4) / .5);
  label('Policy', 146, 272); picture(await clipPng('pol_leak_nobody_reacts'), c, b);
  g.save(); g.globalAlpha = m; g.fillStyle = C.electric; g.fillRect(b[0] + 354, b[1] + b[3] - 26, 272 * m, 8); g.restore();
  caption(t, T.e5 - .1, T.e5 + 1.5, 'Nobody reacts?'); caption(t, T.e5 + 1.5, later, 'After 5 minutes, it also goes to people who are away.', { size: 68 });
});
scene(later, T.e6 - .5, async (t) => {
  const k = (t - later) / (T.e6 - .5 - later), p = ease(k * 1.15), x = W / 2, y = 400;
  g.save(); g.strokeStyle = C.line; g.lineWidth = 24; g.beginPath(); g.arc(x, y, 210, 0, 7); g.stroke(); g.strokeStyle = C.electric; g.lineCap = 'round'; g.beginPath(); g.arc(x, y, 210, -Math.PI / 2, -Math.PI / 2 + p * Math.PI * 2); g.stroke(); g.restore();
  text('5', x, y + 70, { size: 200, weight: 750, align: 'center' }); text('minutes later', x, 800, { size: 96, align: 'center' });
});
scene(T.e6 - .5, T.e8 - .5, async (t) => {
  const mia = await frame('esc_mia', t - T.e6 - .3, 'popup'), ph = [230, 46, 463, 900], k = P(t, T.e6 + 1.3, .7), s = P(t, T.e7 - .2, .7);
  picture(mia, [0, 0, 1080, 2100], ph, { r: 44, border: '#3A5C92' });
  if (k > 0) { const b = right([800, 210, 1000, 1000 * 210 / 1083], k); label('Push', b[0] + 6, b[1] - 24, { sub: 'iPhone screenshot' }); picture(await image('/images/push-critical.png'), [48, 85, 1083, 210], b, { r: 92 }); }
  if (s > 0) { const b = right([800, 500, 1000, 440], s); await speechRow(b, t); bubble('\u201CWater leak\u201D', b[0] + 500, b[1] + 50, .72, s); }
  caption(t, T.e6 - .2, T.e7 - .3, 'Mia is away. Now she gets it too.', { y: 1030, size: 70 }); caption(t, T.e7 - .1, T.e8 - .5, 'And the kitchen speaker says it.', { y: 1030, size: 70 });
});
async function speechRow(b, t) {
  picture(await still('speech', 1.8 + (t * .7) % 1.6), [150, 40, 1130, 1130 * b[3] / b[2]], b);
}
const tapT = T.e8 + 1.15;
scene(T.e8 - .5, T.e9 - .45, async (t) => {
  const s = t - tapT, z = P(t, T.e8b + .1, 1.0);
  label('Ben\u2019s screen', 66, 164); picture(await frame('ack_ben', s, 'tap'), mixR(NEAR, FULL, P(t, tapT + .25, 1.2)), LEFT); label('Kitchen tablet', TB[0] + 6, TB[1] - 26); picture(await frame('ack_tab', s, 'tap'), mixR(TABF, TABN, z), TB);
  const f = LEFT[2] / NEAR[2]; tap(LEFT[0] + (ackAt.x - NEAR[0]) * f, LEFT[1] + (ackAt.y - NEAR[1]) * f, (s + .12) / .7);
  caption(t, T.e8 - .2, T.e8b - .2, 'Ben taps Acknowledge.', { y: 1010 }); caption(t, T.e8b, T.e9 - .45, 'One tap stops the reminders for everyone.', { y: 1010 });
});
const dry = T.e9 + 2.1;
scene(T.e9 - .45, T.z1 - .7, async (t) => {
  label('Kitchen tablet', 406, 64); picture(await frame('dry_tab', t - dry, 'dry'), mixR([0, 0, 2138, 1680], [60, 215, 1170, 919.3], P(t, T.e9 - .2, 1.6)), [400, 86, 1120, 880]);
  caption(t, T.e9, T.z1 - .7, 'Once it is dry, the message clears.', { y: 1040, size: 70 });
});
// ---------- 6. End card ----------
scene(T.z1 - .7, LENGTH + .1, async (t) => {
  const logo = await image('/film/on_dark_512.png'), k = (i) => out((t - T.z1 + .6 - i * .2) / .4), i0 = out((t - T.z1 - 1.1) / .4);
  g.save(); g.globalAlpha = k(0); g.drawImage(logo, 545, 60, 220, 220); g.restore(); text('Heads Up', 795, 212, { size: 120, weight: 800, alpha: k(0) });
  text('Free and open source', W / 2, 320, { size: 48, weight: 500, color: '#B8C7DC', align: 'center', alpha: k(1) });
  text('Settings > Marketplace > search \u201CHeads Up\u201D > Install', W / 2, 460, { size: 68, align: 'center', alpha: i0, max: 1820 });
  text('Restart if asked, then add it under Devices & services.', W / 2, 575, { size: 60, weight: 600, color: C.ice, align: 'center', alpha: i0 });
  text('On Home Assistant 2026.9 and 2026.10: use HACS', W / 2, 740, { size: 52, weight: 500, color: '#B8C7DC', align: 'center', alpha: i0 });
  text('github.com/Seyphaton/ha-heads-up', W / 2, 900, { size: 64, weight: 650, color: C.cyan, align: 'center', alpha: k(1) });
});
export async function draw(t) {
  background();
  const s = S.find((s) => t >= s.a && t < s.b); await s.draw(t);
  const k = s.a > 0 ? out((t - s.a) / .28) : 1; if (k < 1) { g.save(); g.globalAlpha = 1 - k; g.fillStyle = C.bg; g.fillRect(0, 0, W, H); g.restore(); }
  if (t < T.h1 - .5) text('Heads Up: notifications for Home Assistant', W - 60, 60, { size: 30, weight: 550, color: C.dim, align: 'right' });
}
export const marks = { T, E, cuts: S.map((s) => s.a), wet, tapT, dry };
export async function thumb() {
  background();
  const c = [600, 380, 1750, 1094], w = 1240;
  text('One alert.', 80, 210, { size: 170, weight: 850 }); text('The right people.', 80, 390, { size: 170, weight: 850, color: C.cyan });
  picture(await frame('leak_ben', 6, 'wet'), c, [640, 470, w, w * c[3] / c[2]], { r: 40 });
  const logo = await image('/film/on_dark_512.png'); g.drawImage(logo, 150, 640, 330, 330);
}
