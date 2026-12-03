// Usage: node src/preview.js <outDir> <t1> <t2> ...  — screenshots the film at given times
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const outDir = process.argv[2];
  const times = process.argv.slice(3).map(Number);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('file://' + path.resolve(__dirname, 'film.html'));
  await p.waitForTimeout(300);
  for (const t of times) {
    await p.evaluate(t => window.seek(t), t);
    await p.screenshot({ path: `${outDir}/p_${t.toFixed(2)}.jpg`, type: 'jpeg', quality: 70 });
  }
  console.log(errs.join('\n') || 'no errors');
  await b.close();
})();
