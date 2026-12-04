// Distribui o conteúdo em slides 16:9 (1600×900) e imprime em PDF.
// Uso: NODE_PATH=<pasta com playwright> node imprimir_slides.js slides.html saida.pdf
const path = require('path');
const { chromium } = require('playwright');
(async () => {
  const [src, out] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
  const warns = [];
  page.on('console', (m) => { if (m.type() === 'warning' || m.type() === 'error') warns.push(m.text()); });
  await page.goto('file://' + path.resolve(src), { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  // carrega as fontes antes de medir (sem elas a distribuição nos slides sairia errada)
  await page.evaluate(async () => { for (const f of ['23px Inter', '600 23px Inter', '700 54px Montserrat', '200 54px Montserrat', '500 18px Montserrat', '36px "Playfair Display"', 'italic 36px "Playfair Display"']) await document.fonts.load(f); });
  const ok = await page.evaluate(() => ['Playfair', 'Inter', 'Montserrat'].every((f) => [...document.fonts].some((x) => x.status === 'loaded' && x.family.includes(f))));
  if (!ok) throw new Error('fontes não carregaram');
  await page.evaluate(() => window.__render(JSON.parse(document.getElementById('data').textContent)));
  await page.evaluate(() => window.__fit());
  // numera os slides no rodapé
  const n = await page.evaluate(() => { const s = [...document.querySelectorAll('.slide')]; s.forEach((el, i) => { const f = el.querySelector('.foot span:last-child'); if (f) f.textContent = `${f.textContent} · ${i + 1}`; }); return s.length; });
  await page.pdf({ path: out, width: '1600px', height: '900px', printBackground: true, preferCSSPageSize: true });
  console.log(`${n} slides`, warns.length ? 'avisos: ' + warns.join(' | ') : '');
  await browser.close();
})().catch((e) => { console.error(e.message); process.exit(1); });
