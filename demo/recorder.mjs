// One browser per screen, so the frames come at full device pixels. Frames keep their real timestamps.
import fs from 'fs';
import path from 'path';
import { chromium, BASE, SIZES, HERE, tokens } from './browser.mjs';
export const CLIPS = process.env.CLIPS || path.join(HERE, '../work/clips');

export async function screen(user, size, url) {
  const s = SIZES[size];
  const b = await chromium.launch({ args: [`--force-device-scale-factor=${s.scale}`, `--window-size=${s.width},${s.height}`, '--hide-scrollbars'] });
  const ctx = await b.newContext({ viewport: null, colorScheme: 'dark', locale: 'en-GB', timezoneId: 'UTC' });
  const t = await tokens(user);
  await ctx.addInitScript(([t]) => {
    localStorage.setItem('hassTokens', JSON.stringify(t));
    localStorage.setItem('dockedSidebar', '"always_hidden"');
    localStorage.setItem('selectedLanguage', '"en"');
  }, [t]);
  const p = await ctx.newPage();
  await p.goto(BASE + url);
  await p.waitForTimeout(6000);
  const c = await ctx.newCDPSession(p);
  let clip = null;
  c.on('Page.screencastFrame', async (f) => {
    if (clip) {
      const n = clip.frames.length;
      const file = `${String(n).padStart(5, '0')}.jpg`;
      fs.writeFileSync(path.join(clip.dir, file), Buffer.from(f.data, 'base64'));
      clip.frames.push({ file, t: f.metadata.timestamp });
    }
    await c.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {});
  });
  return {
    page: p,
    async start(name) {
      const dir = path.join(CLIPS, name);
      fs.rmSync(dir, { recursive: true, force: true });
      fs.mkdirSync(dir, { recursive: true });
      clip = { dir, frames: [], marks: {}, start: Date.now() / 1000 };
      await c.send('Page.startScreencast', { format: 'jpeg', quality: 95, everyNthFrame: 1 });
    },
    mark(n) { if (clip) clip.marks[n] = Date.now() / 1000; },
    async stop() {
      await c.send('Page.stopScreencast');
      const { dir, ...rest } = clip;
      fs.writeFileSync(path.join(dir, 'clip.json'), JSON.stringify({ ...rest, end: Date.now() / 1000 }, null, 1));
      clip = null;
      return rest.frames.length;
    },
    async center(loc) { const r = await loc.boundingBox(); return { x: (r.x + r.width / 2) * s.scale, y: (r.y + r.height / 2) * s.scale }; },
    close: () => b.close(),
  };
}
