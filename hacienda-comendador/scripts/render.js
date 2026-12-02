// Exporta cada .slide del HTML a JPG. Uso: node render.js <file-uri> <carpeta-salida>
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [uri, out] = process.argv.slice(2);
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  await pg.goto(uri);
  await pg.evaluate(() => document.fonts.ready);
  await pg.waitForTimeout(500);
  const els = await pg.$$('.slide');
  for (let i = 0; i < els.length; i++)
    await els[i].screenshot({ path: path.join(out, String(i + 1).padStart(2, '0') + '.jpg'), type: 'jpeg', quality: 94 });
  await b.close();
})();
