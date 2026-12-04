"""Gera a apostila em formato de slides 16:9 na identidade da Dra. Lívia Serpa a partir de conteudo.json.
Cada seção (h3) vira um ou mais slides; o conteúdo é distribuído automaticamente no navegador
(paginar.js) sem cortar texto: tabelas e listas longas continuam no slide seguinte.
Uso: python3 slides.py conteudo.json slides.html [foto_capa.jpg]"""
import sys, json, re, base64
from montar import block_html, FONTS

CSS = """
:root { --navy:#13233A; --navy-deep:#0B1424; --card:#1A2E48; --card-line:rgba(200,165,134,.28); --ink:#E8EDF3; --muted:#AEBBCB;
  --gold:#C8A586; --gold-hi:#E2C6A9; --rose:#B98599; --rose-ink:#D9AFC0;
  --serif:'Playfair Display', Georgia, serif; --sans:'Jost', 'Avenir Next', sans-serif; }
* { box-sizing:border-box; margin:0; padding:0; }
html { -webkit-print-color-adjust:exact; print-color-adjust:exact; }
@page { size:1600px 900px; margin:0; }
body { background:#000; }
.slide { width:1600px; height:900px; position:relative; overflow:hidden; color:var(--ink); font-family:var(--sans); break-after:page;
  background:radial-gradient(60% 70% at 100% 100%, rgba(200,165,134,.13), transparent 60%), radial-gradient(50% 60% at 0% 0%, rgba(46,74,107,.55), transparent 70%), linear-gradient(160deg, #182C47 0%, #11203A 55%, #0B1424 100%); }
.brand { position:absolute; right:110px; top:62px; text-align:right; }
.brand .n { font-family:var(--serif); font-size:30px; letter-spacing:.24em; color:var(--gold-hi); margin-right:-.24em; }
.brand .s { font-size:13px; letter-spacing:.26em; text-transform:uppercase; color:var(--muted); margin-top:4px; margin-right:-.26em; }
.kicker { position:absolute; left:110px; top:70px; font-size:16px; letter-spacing:.24em; text-transform:uppercase; color:var(--gold); max-width:900px; }
.kicker::after { content:''; display:block; width:420px; height:1.5px; margin-top:16px; background:linear-gradient(90deg, rgba(200,165,134,.85), rgba(200,165,134,0)); }
.title { position:absolute; left:110px; right:110px; top:150px; font-family:var(--serif); font-weight:500; font-size:46px; line-height:1.1; color:#fff; }
.title em { color:var(--gold-hi); font-style:italic; }
.title .cont { font-family:var(--sans); font-size:16px; letter-spacing:.22em; text-transform:uppercase; color:var(--muted); margin-left:16px; font-style:normal; vertical-align:middle; }
.content { position:absolute; left:110px; right:110px; top:236px; bottom:96px; font-size:22px; line-height:1.5; overflow:hidden; }
.content > * + * { margin-top:14px; }
.foot { position:absolute; left:110px; right:110px; bottom:40px; display:flex; justify-content:space-between; font-size:12px; letter-spacing:.24em; text-transform:uppercase; color:rgba(174,187,203,.7); }
b, strong { font-weight:600; color:#fff; }
.lead-b b:first-child { color:var(--gold-hi); }
a { color:var(--rose-ink); text-decoration:none; border-bottom:1px solid rgba(217,175,192,.45); }
ul, ol { list-style:none; }
li { position:relative; padding-left:30px; }
li + li { margin-top:9px; }
ul > li::before { content:''; position:absolute; left:6px; top:.62em; width:9px; height:9px; border-radius:50%; background:var(--gold); }
ol { counter-reset:item var(--start); }
ol > li { counter-increment:item; padding-left:42px; }
ol > li::before { content:counter(item, decimal-leading-zero); position:absolute; left:0; top:0; font-family:var(--serif); font-style:italic; color:var(--gold); }
table { width:100%; border-collapse:separate; border-spacing:0; font-size:.82em; line-height:1.38; border:1.5px solid var(--card-line); border-radius:14px; overflow:hidden; }
th { text-align:left; font-weight:500; color:var(--gold-hi); background:rgba(200,165,134,.12); padding:12px 16px; font-size:.8em; letter-spacing:.06em; text-transform:uppercase; vertical-align:bottom; }
td { padding:11px 16px; border-top:1px solid rgba(200,165,134,.16); vertical-align:top; color:var(--ink); }
tbody tr:nth-child(even) td { background:rgba(255,255,255,.025); }
td:first-child { color:#fff; font-weight:500; min-width:150px; }
td.ev { text-align:center; }
.badge { display:inline-block; min-width:30px; padding:2px 9px; border-radius:20px; font-weight:600; font-size:15px; text-align:center; }
.badge.A { background:var(--gold); color:var(--navy-deep); } .badge.B { background:var(--rose); color:#fff; } .badge.C { border:1.5px solid var(--gold); color:var(--gold-hi); }
.formula { padding:22px; text-align:center; border:1.5px solid var(--card-line); border-radius:14px; background:rgba(26,46,72,.8); font-family:var(--serif); font-style:italic; font-size:40px; color:var(--gold-hi); letter-spacing:.05em; }
.callout { padding:18px 26px; border:1.5px solid var(--card-line); border-left:4px solid var(--gold); border-radius:14px; background:rgba(26,46,72,.85); }
.callout.atencao { border-left-color:var(--rose); }
.callout b:first-child { display:block; font-family:var(--serif); font-size:24px; font-weight:500; color:var(--gold-hi); margin-bottom:4px; }
.callout.atencao b:first-child { color:var(--rose-ink); }
.fonte { font-size:.7em; color:var(--muted); }
.refs .content { font-size:16px; line-height:1.38; }
.refs .content li + li { margin-top:5px; }
.refs .refgrupo { font-family:var(--serif); font-size:21px; color:var(--gold-hi); }

/* abertura de módulo */
.opener .num { position:absolute; left:104px; top:150px; font-family:var(--serif); font-weight:400; font-size:190px; line-height:1; color:transparent; -webkit-text-stroke:1.6px var(--gold); }
.opener .mk { position:absolute; left:112px; top:380px; font-size:17px; letter-spacing:.3em; text-transform:uppercase; color:var(--gold); }
.opener h2 { position:absolute; left:110px; width:1050px; top:420px; font-family:var(--serif); font-weight:500; font-size:68px; line-height:1.06; color:#fff; }
.opener .intro { position:absolute; left:112px; width:1000px; bottom:110px; font-size:24px; line-height:1.5; color:#CFD8E3; }
.opener .glow { position:absolute; right:-160px; top:120px; width:760px; height:760px; border-radius:50%; border:1.5px solid rgba(200,165,134,.25);
  box-shadow:inset 0 0 120px rgba(200,165,134,.10); }
.opener .glow::after { content:''; position:absolute; inset:90px; border-radius:50%; border:1px solid rgba(200,165,134,.18); }

/* capa */
.capa .foto { position:absolute; right:0; top:0; width:56%; height:100%; background-size:cover; background-position:50% 18%; }
.capa .foto::after { content:''; position:absolute; inset:0; background:linear-gradient(90deg, #13233A 0%, rgba(19,35,58,.7) 26%, rgba(19,35,58,0) 60%), linear-gradient(0deg, rgba(11,20,36,.55) 0%, rgba(11,20,36,0) 35%); }
.capa .ck { position:absolute; left:110px; top:120px; font-size:17px; letter-spacing:.3em; text-transform:uppercase; color:var(--gold); }
.capa .ck::after { content:''; display:block; width:360px; height:1.5px; margin-top:16px; background:linear-gradient(90deg, rgba(200,165,134,.85), rgba(200,165,134,0)); }
.capa h1 { position:absolute; left:110px; top:250px; width:820px; font-family:var(--serif); font-weight:500; font-size:96px; line-height:1.02; color:#fff; }
.capa h1 em { color:var(--gold-hi); }
.capa .sub { position:absolute; left:112px; top:500px; width:700px; font-size:25px; line-height:1.5; color:#CFD8E3; }
.capa .pill { position:absolute; left:110px; top:620px; padding:12px 26px; border:1.5px solid var(--gold); border-radius:40px; font-size:16px; letter-spacing:.22em; text-transform:uppercase; color:var(--gold-hi); }
.capa .brand { left:110px; right:auto; top:auto; bottom:70px; text-align:left; }
.capa .brand .n { font-size:40px; margin-right:0; }

/* sumário */
.toc { columns:2; column-gap:80px; }
.toc li { break-inside:avoid; padding:12px 0 12px 80px; border-bottom:1px solid rgba(200,165,134,.18); margin:0 !important; }
.toc li::before { content:attr(data-n); position:absolute; left:0; top:8px; font-family:var(--serif); font-style:italic; font-size:36px; color:var(--gold); background:none; width:auto; height:auto; }
.toc .tk { display:block; font-size:13px; letter-spacing:.22em; text-transform:uppercase; color:var(--muted); }
.toc .tt { font-family:var(--serif); font-size:24px; color:#fff; }
"""

PAGINAR = r"""
const BRAND = '<div class="brand"><div class="n">LÍVIA SERPA</div><div class="s">Tecnologias aplicadas à estética</div></div>';
const FOOT = (t) => `<div class="foot"><span>Radiofrequência Microagulhada · Apostila para médicos</span><span>${t}</span></div>`;
function frame(sec, cont) {
  const s = document.createElement('section');
  s.className = 'slide' + (sec.refs ? ' refs' : '');
  s.innerHTML = `<div class="kicker">${sec.kicker}</div>${BRAND}<h3 class="title">${sec.title}${cont ? '<span class="cont">continuação</span>' : ''}</h3><div class="content"></div>${FOOT(sec.foot)}`;
  document.body.appendChild(s);
  return s.querySelector('.content');
}
const over = (c) => c.scrollHeight > c.clientHeight + 1;
function splittable(el) { return el.matches('table, ul, ol'); }
function paginate(sec) {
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
window.__fit = () => { for (const c of document.querySelectorAll('.slide:not(.refs) .content')) { if (c.querySelector('.toc')) continue;
  let size = 22; while (size < 27) { c.style.fontSize = (size + 1) + 'px'; if (over(c)) { c.style.fontSize = size + 'px'; break; } size++; } } };
window.__render = (data) => { for (const sec of data) { if (sec.raw) { const d = document.createElement('div'); d.innerHTML = sec.raw; document.body.appendChild(d.firstElementChild); } else paginate(sec); } };
"""


def build(blocks, foto=None):
    sections, toc = [], []
    mod_label, mod_title, refs = '', '', False
    cur = None

    def start(title, kicker):
        nonlocal cur
        cur = dict(title=title, kicker=kicker, foot=kicker, html='', refs=refs)
        sections.append(cur)

    for b in blocks:
        t = b['type']
        if t == 'h1':
            continue
        if t == 'h2':
            refs = b['html'].startswith('Referências')
            m = re.match(r'^Módulo (\d+)\s+—\s+(.*)$', b['html'])
            num, mod_title = (m.group(1).zfill(2), m.group(2)) if m else ('', b['html'])
            mod_label = f'Módulo {int(num)}' if m else ('Antes de começar' if b['html'] == 'Apresentação' else 'Bibliografia')
            toc.append((num or '·', mod_label, mod_title))
            if m:
                sections.append(dict(raw=f'<section class="slide opener"><div class="glow"></div><div class="num">{num}</div><div class="mk">{mod_label}</div><h2>{mod_title}</h2><div class="intro"></div>'
                                     f'<div class="brand"><div class="n">LÍVIA SERPA</div><div class="s">Tecnologias aplicadas à estética</div></div></section>', opener=True))
                cur = None
            else:
                start(mod_title, mod_label)
            continue
        if t == 'h3':
            mm = re.match(r'^(\d+\.\d+)\s+(.*)$', b['html'])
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
    capa = (f'<section class="slide capa">{img}<div class="ck">Curso para médicos</div><h1>Radiofrequência <em>Microagulhada</em></h1>'
            '<div class="sub">Da física e da biologia do tecido aos protocolos por indicação, com segurança e nível de evidência em cada recomendação.</div>'
            '<div class="pill">8 módulos · apostila do curso</div>'
            '<div class="brand"><div class="n">LÍVIA SERPA</div><div class="s">Tecnologias aplicadas à estética</div></div></section>')
    toc_html = ''.join(f'<li data-n="{n}"><span class="tk">{k}</span><span class="tt">{t}</span></li>' for n, k, t in toc)
    sumario = (f'<section class="slide"><div class="kicker">Conteúdo</div><div class="brand"><div class="n">LÍVIA SERPA</div><div class="s">Tecnologias aplicadas à estética</div></div>'
               f'<h3 class="title">Sumário</h3><div class="content"><ul class="toc">{toc_html}</ul></div></section>')
    data = [dict(raw=capa), dict(raw=sumario)] + [s if not s.get('opener') else dict(raw=s['raw']) for s in sections]
    return (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">{FONTS}<style>{CSS}</style></head><body>'
            f'<script>{PAGINAR}</script><script id="data" type="application/json">{json.dumps(data, ensure_ascii=False)}</script></body></html>')


if __name__ == '__main__':
    blocks = json.load(open(sys.argv[1]))
    open(sys.argv[2], 'w').write(build(blocks, sys.argv[3] if len(sys.argv) > 3 else None))
    print('ok')
