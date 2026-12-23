// The action form of the two Heads Up automations, one still per field, with the position of the field.
import fs from 'fs';
import { screen, CLIPS } from './recorder.mjs';
const boxes = {};
await Promise.all([['leak_heads_up', ['Channels', 'Audience', 'Condition']], ['door_heads_up', ['Audience']]].map(async ([id, fields]) => {
  const s = await screen('panel', 'large', '/config/automation/edit/' + id), p = s.page;
  if (id.startsWith('leak')) { const r = await p.getByText('Then do').boundingBox(); boxes.then = [r.x, r.y]; await p.screenshot({ path: `${CLIPS}/form_row.png` }); }
  await p.getByText(/Heads Up: Notify/).last().click(); await p.waitForTimeout(2500);
  for (const f of fields) {
    const l = p.getByText(f, { exact: true }).filter({ visible: true }).last();
    await l.evaluate((e) => e.scrollIntoView({ block: 'center' })); await p.waitForTimeout(900);
    const r = await l.boundingBox(); const n = `form_${id.split('_')[0]}_${f.toLowerCase()}`; boxes[n] = [r.x, r.y];
    await p.screenshot({ path: `${CLIPS}/${n}.png` });
  }
  await s.close();
}));
fs.writeFileSync(`${CLIPS}/form.json`, JSON.stringify(boxes)); console.log(boxes);
