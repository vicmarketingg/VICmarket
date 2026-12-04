// Revisão automática dos slides: texto cortado, sobreposições, elementos fora da área e letras pequenas.
// Uso: NODE_PATH=<pasta com playwright> node revisar.js slides.html
const path = require('path');
const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
  await page.goto('file://' + path.resolve(process.argv[2]), { waitUntil: 'networkidle' });
  await page.evaluate(async () => { for (const f of ['23px Inter', '600 23px Inter', '700 54px Montserrat', '200 54px Montserrat', '500 18px Montserrat', '36px "Playfair Display"']) await document.fonts.load(f); });
  await page.evaluate(() => { window.__render(JSON.parse(document.getElementById('data').textContent)); window.__fit(); });
  const issues = await page.evaluate(() => {
    const out = [];
    const hit = (a, b) => a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom;
    document.querySelectorAll('.slide').forEach((s, i) => {
      const n = i + 1, sr = s.getBoundingClientRect();
      const c = s.querySelector('.content');
      if (c && c.scrollHeight > c.clientHeight + 1) out.push(`${n}: texto cortado no fim`);
      const parts = ['.kicker', '.brand', '.title', '.content', '.foot', '.ob', '.cb', '.num'].map((q) => [q, s.querySelector(q)]).filter(([, e]) => e);
      for (let a = 0; a < parts.length; a++) for (let b = a + 1; b < parts.length; b++) {
        const [qa, ea] = parts[a], [qb, eb] = parts[b];
        let ra = ea.getBoundingClientRect(), rb = eb.getBoundingClientRect();
        if (qa === '.content' || qb === '.content') { // usa a área realmente ocupada pelo texto
          const inner = (qa === '.content' ? ea : eb).lastElementChild;
          if (!inner) continue;
          const r0 = (qa === '.content' ? ea : eb).firstElementChild.getBoundingClientRect(), r1 = inner.getBoundingClientRect();
          const occ = { left: r0.left, right: Math.max(r0.right, r1.right), top: r0.top, bottom: r1.bottom };
          if (qa === '.content') ra = occ; else rb = occ;
        }
        if (hit(ra, rb)) out.push(`${n}: ${qa} encosta em ${qb}`);
      }
      s.querySelectorAll('*').forEach((el) => {
        const r = el.getBoundingClientRect();
        if (r.width && (r.right > sr.right - 40 || r.left < sr.left + 40) && el.closest('.content')) out.push(`${n}: elemento passa da margem (${el.tagName})`);
        if (el.matches('td, th, li, p') && el.scrollWidth > el.clientWidth + 2) out.push(`${n}: texto vazando de ${el.tagName}`);
        const t = [...el.childNodes].some((x) => x.nodeType === 3 && x.textContent.trim());
        if (t && el.closest('.content') && parseFloat(getComputedStyle(el).fontSize) < 15) out.push(`${n}: letra pequena (${getComputedStyle(el).fontSize}) "${el.textContent.trim().slice(0, 30)}"`);
      });
    });
    return [...new Set(out)];
  });
  console.log(issues.length ? issues.join('\n') : 'nenhum problema encontrado');
  await browser.close();
})().catch((e) => { console.error(e.message); process.exit(1); });
