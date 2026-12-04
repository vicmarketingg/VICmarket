// Imprime capa.html e miolo.html em PDF A4 (Chromium) com rodapé da Lívia no miolo.
// Uso: NODE_PATH=<pasta com playwright> node imprimir.js pasta_saida
const path = require('path');
const { chromium } = require('playwright');
const dir = process.argv[2];
const footer = `<div style="width:100%; padding:0 20mm; display:flex; justify-content:space-between; font-family:Georgia,serif; font-size:7.5pt; color:#9E7657; letter-spacing:.18em;">
  <span>LÍVIA SERPA · RADIOFREQUÊNCIA MICROAGULHADA</span><span class="pageNumber"></span></div>`;
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  for (const [name, opts] of [['capa', {}], ['miolo', { displayHeaderFooter: true, headerTemplate: '<span></span>', footerTemplate: footer, margin: { top: '22mm', bottom: '22mm', left: '20mm', right: '20mm' } }]]) {
    await page.goto('file://' + path.resolve(dir, name + '.html'), { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    const ok = await page.evaluate(() => [...document.fonts].some((f) => f.status === 'loaded' && /Playfair/.test(f.family)) && [...document.fonts].some((f) => f.status === 'loaded' && /Jost/.test(f.family)));
    if (!ok) throw new Error('fontes não carregaram');
    await page.pdf({ path: path.resolve(dir, name + '.pdf'), format: 'A4', printBackground: true, preferCSSPageSize: true, ...opts });
  }
  await browser.close();
})().catch((e) => { console.error(e.message); process.exit(1); });
