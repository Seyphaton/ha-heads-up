// Captures for the first half of the film: the automations by hand, one message on every channel, the policies, the form.
import fs from 'fs';
import { api, where } from './browser.mjs';
import { screen, CLIPS } from './recorder.mjs';
const pause = (s) => new Promise((r) => setTimeout(r, s * 1000)), png = (s, n) => s.page.screenshot({ path: `${CLIPS}/${n}.png` });
const set = (e, v) => api('mia', 'demo_home.set', { entity_id: e, value: v });
const what = process.argv.slice(2), want = (n) => !what.length || what.includes(n);
const boxes = {};
async function autos() {
  await api('mia', 'automation.turn_on', { entity_id: 'all' });
  await Promise.all(['one_phone', 'copy_door', 'copy_window', 'copy_washer', 'leak_by_hand'].map(async (id) => {
    const s = await screen('panel', 'desktop', '/config/automation/edit/' + id);
    boxes[id] = await s.page.getByText("Notify Mia's iPhone").first().boundingBox().catch(() => null);
    await png(s, 'auto_' + id);
    if (id === 'leak_by_hand') { await s.page.mouse.move(700, 600); await s.start('editor'); await pause(.3); s.mark('scroll'); for (let i = 0; i < 330; i++) { await s.page.mouse.wheel(0, 5); await pause(.012); } await pause(.5); await s.stop(); }
    await s.close();
  }));
  await api('mia', 'automation.turn_off', { entity_id: 'all' });
}
async function channels() {
  for (const id of ['garage', 'garage2', 'water_leak']) await api('mia', 'heads_up.clear_notifications', { id }).catch(() => {});
  await set('binary_sensor.basement_leak', 'off'); await where('ben', 'home'); await where('mia', 'home'); await set('cover.garage_door', 'open'); await pause(1);
  const m = { id: 'garage', title: 'Garage is open', message: 'Open for 10 minutes.', severity: 'warning', icon: 'mdi:garage-open-variant', image: '/local/garage.jpg', timeout: 0,
    actions: [{ key: 'close', label: 'Close garage' }], recipients: ['person.ben'] };
  const [ben, box] = await Promise.all([screen('ben', 'wide', '/my-home/home'), screen('ben', 'large', '/my-home/inbox')]);
  await ben.start('in_banner'); await pause(1); ben.mark('show'); await api('mia', 'heads_up.notify', { ...m, channels: ['banner', 'inbox'] }); await pause(5); await ben.stop();
  await png(box, 'in_inbox');
  await ben.start('in_popup'); await pause(1); ben.mark('show'); await api('mia', 'heads_up.notify', { ...m, id: 'garage2', channels: ['popup'] }); await pause(5); await ben.stop();
  for (const id of ['garage', 'garage2']) await api('mia', 'heads_up.clear_notifications', { id }); await set('cover.garage_door', 'closed'); await ben.close(); await box.close();
}
async function panels() {
  const s = await screen('panel', 'large', '/heads-up/policies');
  for (const n of ['Leak: nobody reacts', 'Quiet at night', 'Wait until home', 'Leak reminder']) {
    const l = s.page.getByText(n, { exact: true }).filter({ visible: true }).first(); await l.evaluate((e) => e.scrollIntoView({ block: 'center' })); await pause(.7);
    boxes['pol ' + n] = await l.boundingBox(); await png(s, 'pol_' + n.toLowerCase().replace(/[^a-z]+/g, '_'));
  }
  await s.close();
}
await Promise.all([want('autos') && autos(), want('channels') && channels(), want('panels') && panels()].filter(Boolean));
if (!what.length) fs.writeFileSync(`${CLIPS}/intro.json`, JSON.stringify(boxes, null, 1)); console.log(boxes);
