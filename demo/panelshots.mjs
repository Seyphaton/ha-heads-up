// Narrow captures of panel pages, so the text is readable. node panelshots.mjs policies log
import { screen, CLIPS } from './recorder.mjs';
const jobs = { policies: ['/heads-up/policies', 'large'], log: ['/heads-up/messages', 'large'] };
await Promise.all(process.argv.slice(2).map(async (n) => {
  const [url, size] = jobs[n]; const s = await screen('panel', size, url);
  if (n === 'policies') await s.page.getByText('Leak reminder').first().scrollIntoViewIfNeeded();
  await s.page.waitForTimeout(500); await s.page.screenshot({ path: `${CLIPS}/${n}_narrow.png` });
  if (n === 'log') {
    await s.page.getByText('Water leak').first().click({ timeout: 8000 }).catch(async (e) => { await s.page.screenshot({ path: `${CLIPS}/fail.png` }); throw e; }); await s.page.waitForTimeout(1500);
    const rows = s.page.locator(':not(option)').getByText(/^(Speech|Speak)\b.*(sent|Kitchen)?/).filter({ visible: true }); console.log(await rows.allInnerTexts(), (await s.page.locator('dialog, [role=dialog]').allInnerTexts()).join().slice(-700)); await rows.last().scrollIntoViewIfNeeded(); await s.page.waitForTimeout(400);
    console.log(JSON.stringify(await rows.last().boundingBox())); await s.page.screenshot({ path: `${CLIPS}/log_speech.png` });
  }
  await s.close();
}));
