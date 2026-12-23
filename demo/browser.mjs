// Opens the demo home as one of its users. Local dev instance only.
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
export const HERE = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(path.join(HERE, '../work/package.json'));
export const { chromium } = require('playwright');
export const BASE = 'http://127.0.0.1:8125';
const creds = JSON.parse(fs.readFileSync(path.join(HERE, 'credentials.json')));

export async function tokens(user) {
  const j = async (u, b) => (await fetch(BASE + u, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(b) })).json();
  const f = await j('/auth/login_flow', { client_id: BASE + '/', handler: ['homeassistant', null], redirect_uri: BASE + '/' });
  const r = await j('/auth/login_flow/' + f.flow_id, { client_id: BASE + '/', username: user, password: creds[user].password });
  const t = await (await fetch(BASE + '/auth/token', { method: 'POST', body: new URLSearchParams({ grant_type: 'authorization_code', code: r.result, client_id: BASE + '/' }) })).json();
  return { ...t, hassUrl: BASE, clientId: BASE + '/', expires: Date.now() + t.expires_in * 1000 };
}
export const SIZES = {
  phone: { width: 360, height: 700, scale: 3, mobile: true },
  large: { width: 430, height: 760, scale: 3, mobile: true },
  tablet: { width: 820, height: 560, scale: 3 },
  wide: { width: 1180, height: 738, scale: 2.5 },
  desktop: { width: 1440, height: 900, scale: 2 },
};
export async function open(browser, user, size, url, dark = true) {
  const s = SIZES[size];
  const ctx = await browser.newContext({ viewport: { width: s.width, height: s.height }, deviceScaleFactor: s.scale, isMobile: !!s.mobile, hasTouch: !!s.mobile, colorScheme: dark ? 'dark' : 'light', locale: 'en-GB', timezoneId: 'UTC' });
  const t = await tokens(user);
  await ctx.addInitScript(([t]) => {
    localStorage.setItem('hassTokens', JSON.stringify(t));
    localStorage.setItem('dockedSidebar', '"always_hidden"');
    localStorage.setItem('selectedLanguage', '"en"');
  }, [t]);
  const page = await ctx.newPage();
  await page.goto(BASE + url);
  await page.waitForTimeout(5000);
  return page;
}
export async function api(user, service, data) {
  const t = await tokens(user);
  const [d, n] = service.split('.');
  const r = await fetch(`${BASE}/api/services/${d}/${n}`, { method: 'POST', headers: { Authorization: 'Bearer ' + t.access_token, 'Content-Type': 'application/json' }, body: JSON.stringify(data) });
  if (!r.ok) throw new Error(service + ' ' + r.status + ' ' + (await r.text()));
}
export async function where(user, place) { // moves a phone, as the Companion app would
  await fetch(`${BASE}/api/webhook/${creds._webhooks[user]}`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ type: 'update_location', data: { location_name: place, gps_accuracy: 10 } }) });
}
