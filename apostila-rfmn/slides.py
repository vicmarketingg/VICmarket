"""Gera a apostila em formato de slides 16:9 na identidade da Dra. Lívia Serpa a partir de conteudo.json.
Cada seção (h3) vira um ou mais slides; o conteúdo é distribuído automaticamente no navegador
(paginar.js) sem cortar texto: tabelas e listas longas continuam no slide seguinte.
Uso: python3 slides.py conteudo.json slides.html [foto_capa.jpg]"""
import sys, json, re, base64
from montar import block_html
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@200;500;600;700&family=Inter:wght@400;500;600&family=Playfair+Display:ital,wght@0,400;1,400&display=swap" rel="stylesheet">'

CSS = """
/* Mesmo padrão visual do PDF do curso de Laser de CO2 (versão Lívia Serpa) */
:root { --bg1:#16273B; --bg2:#122134; --bg3:#0E192B; --card:#1C3049; --card-head:#22385A; --line:rgba(224,187,162,.30); --grid:rgba(160,180,205,.16);
  --cream:#F6F2E9; --text:#DCE2EA; --muted:#9FAEC0; --rg:#E0BBA2; --rg2:#C9A98C; --rg-dim:rgba(224,187,162,.55);
  --title:'Montserrat', 'Segoe UI', sans-serif; --sans:'Inter', 'Segoe UI', sans-serif; --serif:'Playfair Display', Georgia, serif; }
* { box-sizing:border-box; margin:0; padding:0; }
html { -webkit-print-color-adjust:exact; print-color-adjust:exact; }
@page { size:1600px 900px; margin:0; }
body { background:#000; }
.slide { width:1600px; height:900px; position:relative; overflow:hidden; color:var(--text); font-family:var(--sans); break-after:page;
  background:linear-gradient(170deg, #182A40 0%, var(--bg2) 50%, var(--bg3) 100%); }  /* sem transparência: alguns visualizadores de PDF pintam degradê transparente de rosa */
.brand { position:absolute; right:108px; top:76px; text-align:right; }
.brand .n { font-family:var(--serif); font-size:36px; letter-spacing:.2em; color:var(--rg2); margin-right:-.2em; line-height:1; }
.brand .s { font-family:var(--title); font-size:14px; font-weight:500; letter-spacing:.16em; text-transform:uppercase; color:#C8CED8; margin-top:12px; margin-right:-.16em; }
.kicker { position:absolute; left:108px; top:86px; font-family:var(--title); font-size:18px; font-weight:500; letter-spacing:.14em; text-transform:uppercase; color:var(--rg); max-width:880px; }
.kicker::after { content:''; display:block; width:450px; height:1.5px; margin-top:16px; background:linear-gradient(90deg, #A88F7E, #162739); }
.title { position:absolute; left:108px; right:108px; top:172px; font-family:var(--title); font-weight:700; font-size:54px; line-height:1.12; text-transform:uppercase; color:var(--cream); letter-spacing:.005em; }
.title .hl { color:var(--rg); }
.title .cont { font-family:var(--title); font-weight:500; font-size:16px; letter-spacing:.18em; color:var(--muted); margin-left:18px; vertical-align:middle; }
.content { position:absolute; left:108px; right:108px; top:270px; bottom:90px; font-size:23px; line-height:1.5; overflow:hidden; }
.content > * + * { margin-top:16px; }
.foot { position:absolute; left:108px; right:108px; bottom:36px; display:flex; justify-content:space-between; font-family:var(--title); font-size:12px; font-weight:500; letter-spacing:.16em; text-transform:uppercase; color:rgba(159,174,192,.55); }
b, strong { font-weight:600; color:var(--cream); }
.lead-b b:first-child { color:var(--rg); }
a { color:var(--rg); text-decoration:none; border-bottom:1px solid var(--rg-dim); }
ul, ol { list-style:none; }
li { position:relative; padding-left:30px; }
li + li { margin-top:10px; }
ul > li::before { content:''; position:absolute; left:4px; top:.6em; width:8px; height:8px; border-radius:50%; background:var(--rg); }
ol { counter-reset:item var(--start); }
ol > li { counter-increment:item; padding-left:46px; }
ol > li::before { content:counter(item, decimal-leading-zero); position:absolute; left:0; top:0; font-family:var(--title); font-weight:600; color:var(--rg); }
table { width:100%; border-collapse:separate; border-spacing:0; font-size:.84em; line-height:1.4; background:var(--card); border:1.5px solid var(--line); border-radius:16px; overflow:hidden; }
th { text-align:left; font-weight:500; color:var(--rg); background:var(--card-head); padding:14px 18px; vertical-align:bottom; border-right:1px solid var(--grid); }
td { padding:12px 18px; border-top:1px solid var(--grid); border-right:1px solid var(--grid); vertical-align:top; color:var(--text); }
th:last-child, td:last-child { border-right:0; }
td:first-child { color:var(--cream); min-width:150px; }
td.ev { text-align:center; }
.badge { display:inline-block; min-width:32px; padding:2px 10px; border-radius:20px; font-weight:600; font-size:.9em; text-align:center; font-family:var(--title); }
.badge.A { background:var(--rg); color:#122134; } .badge.B { border:1.5px solid var(--rg); color:var(--rg); } .badge.C { border:1.5px solid var(--muted); color:var(--muted); }
.formula { padding:22px; text-align:center; background:var(--card); border:1.5px solid var(--line); border-radius:16px; font-family:var(--serif); font-style:italic; font-size:42px; color:var(--rg); letter-spacing:.05em; }
.callout { position:relative; padding:22px 28px 22px 112px; min-height:100px; display:flex; flex-direction:column; justify-content:center; background:var(--card); border:1.5px solid var(--line); border-radius:16px; }
.callout::before { content:''; position:absolute; left:26px; top:50%; width:58px; height:58px; margin-top:-29px; border-radius:50%; border:1.5px solid var(--rg);
  background:no-repeat center / 26px url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23E0BBA2' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M9 18h6M10 21h4M12 3a6 6 0 0 0-3.6 10.8c.6.5 1 1.2 1 2V16h5.2v-.2c0-.8.4-1.5 1-2A6 6 0 0 0 12 3z'/%3E%3C/svg%3E"); }
.callout.atencao::before { background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23E0BBA2' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M12 4 2.8 19.5h18.4z'/%3E%3Cpath d='M12 10v4.5M12 17.2h.01'/%3E%3C/svg%3E"); }
.callout b:first-child { color:var(--rg); }
.fonte { font-size:.7em; color:var(--muted); }
.refs .content { font-size:16px; line-height:1.4; }
.refs .content li + li { margin-top:5px; }
.refs .refgrupo { font-family:var(--title); font-weight:600; font-size:17px; letter-spacing:.12em; text-transform:uppercase; color:var(--rg); }

/* abertura de módulo */
.opener .num { position:absolute; left:100px; top:150px; font-family:var(--title); font-weight:200; font-size:200px; line-height:1; color:var(--rg); letter-spacing:-.02em; }
.opener .ob { position:absolute; left:108px; top:400px; width:1300px; }
.opener .mk { font-family:var(--title); font-size:18px; font-weight:500; letter-spacing:.14em; text-transform:uppercase; color:var(--rg); }
.opener h2 { margin-top:18px; font-family:var(--title); font-weight:700; font-size:76px; line-height:1.06; text-transform:uppercase; color:var(--cream); }
.opener h2 .hl { color:var(--rg); }
.opener .intro { margin-top:34px; width:1080px; font-size:26px; line-height:1.5; color:var(--text); }

/* capa */
.capa .foto { position:absolute; right:0; top:0; width:52%; height:100%; background-size:cover; background-position:50% 18%; }
.capa .foto { -webkit-mask-image:linear-gradient(90deg, transparent 0%, #000 45%); }
.capa .ck { position:absolute; left:108px; top:150px; font-family:var(--title); font-size:20px; font-weight:500; letter-spacing:.14em; text-transform:uppercase; color:var(--rg); }
.capa .ck::after { content:''; display:block; width:500px; height:1.5px; margin-top:18px; background:linear-gradient(90deg, rgba(224,187,162,.7), rgba(224,187,162,0)); }
.capa h1.curto { font-size:132px; }
.capa .cb { position:absolute; left:108px; top:300px; width:1100px; }
.capa h1 { font-family:var(--title); font-weight:700; font-size:92px; line-height:1.04; text-transform:uppercase; color:var(--cream); }
.capa h1 .hl { color:var(--rg); }
.capa .sub { margin-top:34px; width:820px; font-size:30px; line-height:1.45; color:var(--text); }
.capa .pill { position:absolute; left:108px; top:700px; padding:14px 26px; border:1.5px solid var(--rg); border-radius:40px; font-family:var(--title); font-size:19px; font-weight:500; letter-spacing:.12em; text-transform:uppercase; color:var(--rg); }
.capa .brand { top:150px; }

/* sumário */
.toc { columns:2; column-gap:80px; }
.toc li { break-inside:avoid; padding:14px 0 14px 86px; border-bottom:1px solid var(--grid); margin:0 !important; }
.toc li::before { content:attr(data-n); position:absolute; left:0; top:10px; font-family:var(--title); font-weight:200; font-size:40px; color:var(--rg); background:none; width:auto; height:auto; border-radius:0; }
.toc .tk { display:block; font-family:var(--title); font-size:13px; font-weight:500; letter-spacing:.14em; text-transform:uppercase; color:var(--muted); }
.toc .tt { font-size:23px; color:var(--cream); font-weight:500; }
"""

PAGINAR = r"""
const BRAND = '<div class="brand"><div class="n">LÍVIA SERPA</div><div class="s">Tecnologias aplicadas à estética</div></div>';
const FOOT = (t) => `<div class="foot"><span>${window.__TITULO || ''}</span><span>${t}</span></div>`;
function frame(sec, cont) {
  const s = document.createElement('section');
  s.className = 'slide' + (sec.refs ? ' refs' : '');
  s.innerHTML = `<div class="kicker">${sec.kicker}</div>${BRAND}<h3 class="title">${sec.title}${cont ? '<span class="cont">continuação</span>' : ''}</h3><div class="content"></div>${FOOT(sec.foot)}`;
  document.body.appendChild(s);
  const t = s.querySelector('.title'), c = s.querySelector('.content');
  c.style.top = (t.offsetTop + t.offsetHeight + 34) + 'px';  // título de 2 linhas empurra o texto para baixo
  return c;
}
const over = (c) => c.scrollHeight > c.clientHeight + 1;
function splittable(el) { return el.matches('table, ul, ol'); }
function paginate(sec) {
  // primeiro tenta caber a seção inteira num slide, reduzindo a letra até 19px
  { const c = frame(sec, false); c.innerHTML = sec.html;
    for (let size = 23; size >= 19; size--) { c.style.fontSize = size + 'px'; if (!over(c)) { c.dataset.fixed = '1'; return; } }
    c.closest('.slide').remove(); }
  let box = frame(sec, false);
  const tmp = document.createElement('div'); tmp.innerHTML = sec.html;
  const queue = [...tmp.children];
  while (queue.length) {
    const el = queue.shift();
    box.appendChild(el);
    if (!over(box)) continue;
    box.removeChild(el);
    if (splittable(el)) {
      const isTable = el.matches('table');
      const items = isTable ? [...el.tBodies[0].rows] : [...el.children];
      const part = el.cloneNode(true);
      const partItems = isTable ? [...part.tBodies[0].rows] : [...part.children];
      partItems.forEach((n) => n.remove());
      const holder = isTable ? part.tBodies[0] : part;
      box.appendChild(part);
      let k = 0;
      while (k < items.length) { const it = holder.appendChild(items[k].cloneNode(true)); if (over(box)) { holder.removeChild(it); break; } k++; }
      if (k === 0) { box.removeChild(part); }
      if (k > 0 && k < items.length) {
        const rest = el.cloneNode(true);
        const restItems = isTable ? [...rest.tBodies[0].rows] : [...rest.children];
        restItems.slice(0, k).forEach((n) => n.remove());
        if (!isTable && el.matches('ol')) rest.style.setProperty('--start', String(parseInt(getComputedStyle(el).getPropertyValue('--start') || '0') + k));
        queue.unshift(rest); box = frame(sec, true); continue;
      }
      if (k === items.length) continue;
    }
    if (!box.children.length) { box.appendChild(el); console.warn('não coube num slide vazio: ' + el.textContent.slice(0, 60)); continue; }
    box = frame(sec, true); queue.unshift(el);
  }
}
// slides com pouco texto: aumenta a letra até preencher (no máximo 27px)
window.__fit = () => { for (const c of document.querySelectorAll('.slide:not(.refs) .content')) { if (c.querySelector('.toc') || c.dataset.fixed) continue;
  let size = 23; while (size < 28) { c.style.fontSize = (size + 1) + 'px'; if (over(c)) { c.style.fontSize = size + 'px'; break; } size++; } } };
window.__render = (data) => { for (const sec of data) { if (sec.raw) { const d = document.createElement('div'); d.innerHTML = sec.raw; document.body.appendChild(d.firstElementChild); } else paginate(sec); } };
"""


def two_tone(t):
    """Primeira parte do título em branco, final em rose gold (como no PDF do laser)."""
    if '<' in t:
        return t
    if ':' in t:
        a, b = t.split(':', 1)
        return f'{a}:<span class="hl">{b}</span>'
    w = t.split()
    k = max(1, (len(w) + 1) // 2)
    return ' '.join(w[:k]) + (f' <span class="hl">{" ".join(w[k:])}</span>' if w[k:] else '')


def build(blocks, foto=None, desc=None):
    h1 = next((b['html'] for b in blocks if b['type'] == 'h1'), '')
    titulo = re.split(r'\s+—\s+', h1)[0]  # "Linear Z (HIFU) — Apostila para Médicos" -> "Linear Z (HIFU)"
    sections, toc = [], []
    mod_label, mod_title, refs = '', '', False
    cur = None

    def start(title, kicker):
        nonlocal cur
        cur = dict(title=two_tone(title), kicker=kicker, foot=kicker, html='', refs=refs)
        sections.append(cur)

    for b in blocks:
        t = b['type']
        if t == 'h1':
            continue
        if t == 'h2':
            refs = b['html'].startswith('Referências')
            m = re.match(r'^Módulo (\d+[A-Z]?)\s+—\s+(.*)$', b['html'])
            num, mod_title = (m.group(1).zfill(2 + (not m.group(1)[-1].isdigit())), m.group(2)) if m else ('', b['html'])
            mod_label = f'Módulo {m.group(1)}' if m else ('Antes de começar' if b['html'] == 'Apresentação' else 'Bibliografia')
            toc.append((num or '·', mod_label, mod_title))
            if m:
                sections.append(dict(raw=f'<section class="slide opener"><div class="num">{num}</div><div class="ob"><div class="mk">{mod_label}</div><h2>{two_tone(mod_title)}</h2><div class="intro"></div></div>'
                                     f'<div class="brand"><div class="n">LÍVIA SERPA</div><div class="s">Tecnologias aplicadas à estética</div></div></section>', opener=True))
                cur = None
            else:
                start(mod_title, mod_label)
            continue
        if t == 'h3':
            mm = re.match(r'^(\d+[A-Z]?\.\d+)\s+(.*)$', b['html'])
            start(mm.group(2) if mm else b['html'], f'{mm.group(1)} · {mod_title}' if mm else mod_title)
            continue
        # primeiro parágrafo depois do título do módulo vira a introdução do slide de abertura
        if cur is None and sections and sections[-1].get('opener') and t == 'p' and '<div class="intro"></div>' in sections[-1]['raw']:
            sections[-1]['raw'] = sections[-1]['raw'].replace('<div class="intro"></div>', f'<div class="intro">{b["html"]}</div>')
            continue
        if cur is None:
            start(mod_title, mod_label)
        cur['html'] += block_html(b, refs)

    img = ''
    if foto:
        img = f'<div class="foto" style="background-image:url(data:image/jpeg;base64,{base64.b64encode(open(foto, "rb").read()).decode()})"></div>'
    capa = (f'<section class="slide capa">{img}<div class="cb"><h1 class="{'curto' if len(titulo) < 20 else ''}">{two_tone(titulo)}</h1>'
            + (f'<div class="sub">{desc}</div>' if desc else '') + '</div>'
            + '<div class="brand"><div class="n">LÍVIA SERPA</div><div class="s">Tecnologias aplicadas à estética</div></div></section>')
    toc_html = ''.join(f'<li data-n="{n}"><span class="tk">{k}</span><span class="tt">{t}</span></li>' for n, k, t in toc)
    sumario = (f'<section class="slide"><div class="kicker">Conteúdo</div><div class="brand"><div class="n">LÍVIA SERPA</div><div class="s">Tecnologias aplicadas à estética</div></div>'
               f'<h3 class="title">Sumário <span class="hl">do curso</span></h3><div class="content"><ul class="toc">{toc_html}</ul></div></section>')
    data = [dict(raw=capa), dict(raw=sumario)] + [s if not s.get('opener') else dict(raw=s['raw']) for s in sections]
    return (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">{FONTS}<style>{CSS}</style></head><body>'
            f'<script>window.__TITULO = {json.dumps(titulo)};{PAGINAR}</script><script id="data" type="application/json">{json.dumps(data, ensure_ascii=False)}</script></body></html>')


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('conteudo'); ap.add_argument('saida'); ap.add_argument('--foto'); ap.add_argument('--desc')
    a = ap.parse_args()
    open(a.saida, 'w').write(build(json.load(open(a.conteudo)), a.foto, a.desc))
    print('ok')
