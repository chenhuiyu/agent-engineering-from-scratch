const puppeteer = require('/home/hatch/workspace/.scratch/mmd-cli/node_modules/puppeteer');
const path = require('path');

(async () => {
  const dir = '/home/hatch/workspace/agent-engineering-from-scratch/v0.4/lessons/06-agent-loop/video';
  const browser = await puppeteer.launch({
    headless: true, timeout: 90000,
    args: ['--no-sandbox', '--disable-setuid-sandbox', '--disable-dev-shm-usage', '--disable-gpu'],
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 1920, height: 1080, deviceScaleFactor: 1 });
  for (let i = 1; i <= 24; i++) {
    const n = String(i).padStart(2, '0');
    const file = `file://${dir}/slides/slide-${n}.html`;
    await page.goto(file, { waitUntil: 'networkidle0', timeout: 30000 });
    await new Promise(r => setTimeout(r, 300));
    await page.screenshot({ path: `${dir}/slide-${n}.png` });
    console.log('shot', n);
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
