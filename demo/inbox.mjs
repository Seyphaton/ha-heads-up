import { api, where } from './browser.mjs'; import { screen, CLIPS } from './recorder.mjs';
await where('ben', 'home'); for (const id of ['garage', 'garage2', 'water_leak']) await api('mia', 'heads_up.clear_notifications', { id }).catch(() => {});
await api('mia', 'heads_up.notify', { id: 'garage3', title: 'Garage is open', message: 'Open for 10 minutes.', severity: 'warning', icon: 'mdi:garage-open-variant', image: '/local/garage.jpg', timeout: 0, recipients: ['person.ben'], channels: ['inbox'] });
const s = await screen('ben', 'phone', '/my-home/inbox'); await s.page.getByText('Garage is open').first().click(); await s.page.waitForTimeout(2000);
await s.page.screenshot({ path: `${CLIPS}/inbox_open.png` }); await s.close(); await api('mia', 'heads_up.clear_notifications', { id: 'garage3' });
