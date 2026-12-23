// Records every live shot of the film from one real run. Takes about 7 minutes (5 of them are the policy's wait).
// node record.mjs [stills|leak|door]  (no argument: all)
import fs from 'fs';
import path from 'path';
import { api, where } from './browser.mjs';
import { screen, CLIPS } from './recorder.mjs';
const what = process.argv.slice(2);
const want = (n) => !what.length || what.includes(n);
const set = (e, v) => api('mia', 'demo_home.set', { entity_id: 'binary_sensor.' + e, value: v });
const pause = (s) => new Promise((r) => setTimeout(r, s * 1000));
const still = async (s, name) => { fs.mkdirSync(CLIPS, { recursive: true }); await s.page.screenshot({ path: path.join(CLIPS, name + '.png') }); };
const boxes = {};
const note = async (s, key, loc) => { boxes[key] = await s.center(loc); };

await set('basement_leak', 'off'); await set('back_door', 'off'); await pause(2);

if (want('stills')) {
  await api('mia', 'automation.turn_on', { entity_id: 'automation.water_leak_alert' });
  const ed = await screen('panel', 'desktop', '/config/automation/edit/leak_by_hand');
  await ed.page.mouse.move(700, 600);
  await ed.start('editor');
  await pause(.3); ed.mark('scroll');
  for (let i = 0; i < 330; i++) { await ed.page.mouse.wheel(0, 5); await pause(.012); }
  await pause(.5); console.log('editor', await ed.stop()); await ed.close();
  await api('mia', 'automation.turn_off', { entity_id: 'automation.water_leak_alert' });
  const pol = await screen('panel', 'desktop', '/heads-up/policies'); await still(pol, 'policies'); await pol.close();
}
if (want('leak')) {
  await set('basement_leak', 'off'); await where('ben', 'home'); await where('mia', 'not_home');
  const [tab, ben, mia] = await Promise.all([screen('tablet', 'tablet', '/my-home/home'), screen('ben', 'wide', '/my-home/home'), screen('mia', 'phone', '/my-home/home')]);
  const ack = (s) => s.page.getByRole('button', { name: 'Acknowledge' }).last();
  await tab.start('leak_tab'); await ben.start('leak_ben'); await pause(2);
  tab.mark('wet'); ben.mark('wet');
  await set('basement_leak', 'on');
  await api('mia', 'heads_up.notify', { id: 'water_leak', title: 'Water leak', message: 'Sensor in the basement reports water.', severity: 'critical', icon: 'mdi:water-alert', tag: 'water', image: '/local/basement_wet.jpg', channels: ['banner', 'push', 'popup'], audience: 'binary_sensor.heads_up_audience_at_home', timeout: 0, condition: { entity_id: 'binary_sensor.basement_leak', state: 'on' } });
  await pause(8); await tab.stop(); await ben.stop();
  await pause(268); await mia.start('esc_mia');
  await ack(mia).waitFor({ timeout: 90000 }); mia.mark('popup');
  await pause(6); await mia.stop(); await pause(12);
  await note(ben, 'ack', ack(ben));
  await tab.start('ack_tab'); await ben.start('ack_ben'); await pause(3);
  tab.mark('tap'); ben.mark('tap');
  await ack(ben).click();
  await pause(6); await tab.stop(); await ben.stop();
  const log = await screen('panel', 'large', '/heads-up/messages'); await log.page.getByText('Water leak').first().click(); await pause(1.5);
  const row = log.page.locator('dialog, [role=dialog], .dialog').getByText(/^(Speech|Speak)/).filter({ visible: true }).last();
  try { await row.scrollIntoViewIfNeeded({ timeout: 5000 }); } catch (e) { console.log('speech row not found'); await log.page.mouse.move(200, 500); await log.page.mouse.wheel(0, 3000); }
  await pause(.6); await still(log, 'log_speech'); await log.close();
  await tab.start('dry_tab'); await ben.start('dry_ben'); await pause(2); tab.mark('dry'); ben.mark('dry'); await set('basement_leak', 'off'); await pause(6); await tab.stop(); await ben.stop();
  await Promise.all([tab, ben, mia].map((s) => s.close()));
  fs.writeFileSync(path.join(CLIPS, 'boxes.json'), JSON.stringify(boxes));
}
if (want('door')) {
  await set('back_door', 'off'); await where('mia', 'home'); await where('ben', 'home'); await pause(3);
  await where('mia', 'not_home'); await pause(4); await where('ben', 'not_home'); await pause(3);
  const [ben, mia] = await Promise.all([screen('ben', 'large', '/my-home/home'), screen('mia', 'large', '/my-home/home')]);
  await ben.start('door_ben'); await mia.start('door_mia'); await pause(1.5); ben.mark('open'); mia.mark('open');
  await set('back_door', 'on');
  await api('mia', 'heads_up.notify', { id: 'back_door', title: 'Back door is open', message: 'Nobody is home.', severity: 'warning', icon: 'mdi:door-open', channels: ['push', 'popup'], audience: 'binary_sensor.heads_up_audience_last_to_leave', timeout: 0, condition: { entity_id: 'binary_sensor.back_door', state: 'on' } });
  await pause(6); await ben.stop(); await mia.stop();
  const log = await screen('panel', 'large', '/heads-up/messages'); await log.page.getByText('Back door is open').first().scrollIntoViewIfNeeded(); await still(log, 'log_door_narrow'); await log.close();
  await set('back_door', 'off'); await ben.close(); await mia.close();
}
console.log('done');
