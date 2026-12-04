"""Monta a apostila na identidade visual da Dra. Lívia Serpa a partir de conteudo.json (gerado por extrair.py).
Gera capa.html e miolo.html; imprimir.js transforma em PDF A4 e junta as partes.
Uso: python3 montar.py conteudo.json pasta_saida [foto_capa.jpg]"""
import sys, json, re, html, base64, os

TITULO = 'Radiofrequência Microagulhada'
SUBTITULO = 'Apostila para Médicos'
DATA = 'Dezembro de 2026'

FONTS = '<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,500;0,600;0,700;1,400;1,500&family=Jost:wght@300;400;500;600&display=swap" rel="stylesheet">'

CSS = """
:root { --navy:#172B45; --navy-deep:#0E1A2C; --navy-2:#243E59; --ink:#30343B; --muted:#6B7280;
  --rose:#B98599; --rose-light:#EBDDE3; --rose-ink:#96647A; --gold:#C8A586; --gold-deep:#9E7657; --gold-soft:#E7D3C2;
  --paper:#FFFFFF; --off:#F7F3F1; --line:#E6DDD6;
  --serif:'Playfair Display', Georgia, serif; --sans:'Jost', 'Avenir Next', 'Segoe UI', sans-serif; }
* { box-sizing:border-box; margin:0; padding:0; }
html { -webkit-print-color-adjust:exact; print-color-adjust:exact; }
body { font-family:var(--sans); color:var(--ink); font-size:10.6pt; line-height:1.58; font-weight:400; }
b, strong { font-weight:600; color:var(--navy); }
a { color:var(--rose-ink); text-decoration:none; border-bottom:0.6pt solid rgba(150,100,122,.45); }
em { font-style:italic; }
"""

MIOLO_CSS = CSS + """
@page { size:A4; margin:22mm 20mm 22mm 20mm; }
p { margin:0 0 9pt; orphans:3; widows:3; }
.modulo { break-before:page; padding-top:4mm; margin-bottom:14pt; }
.modulo .kicker { font-size:9pt; letter-spacing:.28em; text-transform:uppercase; color:var(--gold-deep); font-weight:500; display:flex; align-items:center; gap:10pt; }
.modulo .kicker::before { content:''; width:26pt; height:1.2pt; background:linear-gradient(90deg,#8F6B50,#E7CDB4,#B08463); }
.modulo h2 { font-family:var(--serif); font-weight:500; font-size:27pt; line-height:1.12; color:var(--navy); margin:8pt 0 0; letter-spacing:-.01em; }
.modulo .rule { margin-top:12pt; height:1pt; background:linear-gradient(90deg, var(--gold) 0%, rgba(200,165,134,0) 85%); }
.modulo.num-only h2 { font-size:25pt; }
h3 { font-family:var(--serif); font-weight:600; font-size:14pt; line-height:1.25; color:var(--navy); margin:18pt 0 7pt; break-after:avoid; }
h3 .n { color:var(--gold-deep); font-weight:500; margin-right:6pt; font-style:italic; }
ul, ol { margin:0 0 10pt 0; padding-left:0; list-style:none; }
li { position:relative; padding-left:16pt; margin-bottom:5pt; break-inside:avoid; }
ul > li::before { content:''; position:absolute; left:3pt; top:.62em; width:5pt; height:5pt; border-radius:50%; background:var(--gold); }
ol { counter-reset:item var(--start); }
ol > li { counter-increment:item; padding-left:22pt; }
ol > li::before { content:counter(item) '.'; position:absolute; left:0; top:0; font-family:var(--serif); font-weight:600; color:var(--gold-deep); }
.refs ol > li { font-size:9pt; line-height:1.45; margin-bottom:4pt; padding-left:24pt; }
.refs p { font-size:9.4pt; }
.refs .refgrupo { font-family:var(--serif); font-size:11.5pt; font-weight:600; color:var(--navy); margin:12pt 0 6pt; }
table { width:100%; border-collapse:collapse; margin:4pt 0 12pt; font-size:9pt; line-height:1.42; break-inside:auto; }
thead { display:table-header-group; }
tr { break-inside:avoid; }
th { background:var(--navy); color:#fff; text-align:left; font-weight:500; padding:6pt 7pt; font-size:8.6pt; letter-spacing:.02em; vertical-align:bottom; }
th:first-child { border-top-left-radius:4pt; } th:last-child { border-top-right-radius:4pt; }
td { padding:6pt 7pt; border-bottom:.6pt solid var(--line); vertical-align:top; }
tbody tr:nth-child(even) td { background:var(--off); }
td:first-child { color:var(--navy); }
td.ev { text-align:center; }
.badge { display:inline-block; min-width:16pt; padding:1pt 5pt; border-radius:8pt; font-weight:600; font-size:8.4pt; text-align:center; color:#fff; }
.badge.A { background:var(--navy); } .badge.B { background:var(--rose-ink); } .badge.C { background:var(--gold); color:var(--navy-deep); }
.formula { margin:8pt 0 12pt; padding:12pt; text-align:center; background:var(--off); border-radius:6pt; font-family:var(--serif); font-style:italic; font-size:17pt; color:var(--navy); letter-spacing:.04em; }
.callout { break-inside:avoid; margin:10pt 0 12pt; padding:10pt 13pt 10pt 15pt; border-radius:0 6pt 6pt 0; background:#FBF5F2; border-left:2.4pt solid var(--gold); }
.callout.atencao { background:#F5EEF1; border-left-color:var(--rose-ink); }
.callout b:first-child { display:block; font-family:var(--serif); font-size:11pt; color:var(--gold-deep); margin-bottom:2pt; }
.callout.atencao b:first-child { color:var(--rose-ink); }
.lead-b b:first-child { color:var(--gold-deep); }
.fonte { font-size:8.6pt; color:var(--muted); margin-top:-6pt; }
.sumario { break-after:page; }
.sumario h2 { font-family:var(--serif); font-weight:500; font-size:27pt; color:var(--navy); margin-bottom:6pt; }
.sumario .kicker { font-size:9pt; letter-spacing:.28em; text-transform:uppercase; color:var(--gold-deep); }
.sumario ol.toc { margin-top:8pt; counter-reset:none; }
.sumario ol.toc li { padding:6.5pt 0; border-bottom:.6pt solid var(--line); display:grid; grid-template-columns:52pt 1fr; align-items:baseline; margin:0; }
.sumario ol.toc li::before { content:none; }
.sumario ol.toc .tn { font-family:var(--serif); font-style:italic; font-size:18pt; color:var(--gold); }
.sumario ol.toc .tt { font-family:var(--serif); font-size:13pt; color:var(--navy); }
.sumario ol.toc .tk { display:block; font-size:8.4pt; letter-spacing:.2em; text-transform:uppercase; color:var(--muted); margin-bottom:1pt; }
"""

CAPA_CSS = CSS + """
@page { size:A4; margin:0; }
.capa { width:210mm; height:297mm; position:relative; overflow:hidden; color:#fff;
  background:radial-gradient(70% 45% at 100% 0%, rgba(200,165,134,.30), transparent 60%), linear-gradient(165deg, #1B3150 0%, #13233A 55%, #0B1424 100%); }
.foto { position:absolute; right:0; top:0; width:62%; height:100%; background-size:cover; background-position:50% 20%; }
.foto::after { content:''; position:absolute; inset:0; background:linear-gradient(90deg, #13233A 0%, rgba(19,35,58,.75) 28%, rgba(19,35,58,0) 62%),
  linear-gradient(0deg, #0E1A2C 0%, rgba(14,26,44,.0) 40%); }
.moldura { position:absolute; inset:10mm; border:.6pt solid rgba(231,205,180,.35); }
.topo { position:absolute; left:20mm; top:22mm; display:flex; align-items:center; gap:10pt; font-size:8.6pt; letter-spacing:.32em; text-transform:uppercase; color:var(--gold-soft); }
.topo::before { content:''; width:28pt; height:1.2pt; background:linear-gradient(90deg,#8F6B50,#F3E1CF,#B08463); }
.bloco { position:absolute; left:20mm; bottom:46mm; width:118mm; }
.bloco .k { font-size:9pt; letter-spacing:.3em; text-transform:uppercase; color:var(--gold); margin-bottom:14pt; }
.bloco h1 { font-family:var(--serif); font-weight:500; font-size:44pt; line-height:1.02; letter-spacing:-.015em; }
.bloco h1 em { color:#E2C6A9; }
.bloco .sub { margin-top:14pt; font-family:var(--serif); font-style:italic; font-size:17pt; color:#E7D3C2; }
.bloco .desc { margin-top:16pt; font-size:10.5pt; line-height:1.55; color:#CFD8E3; max-width:100mm; font-weight:300; }
.assin { position:absolute; left:20mm; bottom:20mm; right:20mm; display:flex; justify-content:space-between; align-items:flex-end; }
.assin .nome { font-family:var(--serif); font-size:16pt; letter-spacing:.2em; color:#E2C6A9; }
.assin .cargo { font-size:7.8pt; letter-spacing:.26em; text-transform:uppercase; color:#AFBDCD; margin-top:4pt; }
.assin .data { font-size:8pt; letter-spacing:.22em; text-transform:uppercase; color:#AFBDCD; }
"""

CALLOUTS = {'Pérola clínica': '', 'Atenção': 'atencao', 'Consequência para o intervalo': '', 'Expectativa realista': '',
            'Isotretinoína não precisa ser motivo para adiar': '', 'Leitura clínica': '', 'Raciocínio': '', 'Notificação': 'atencao',
            'Dado de segurança dos estudos': ''}


def lead(h):
    m = re.match(r'<b>([^<]+?)[.:]?</b>', h)
    return m.group(1).strip().rstrip('.:') if m else None


def inline(h):
    return h


def block_html(b, refs):
    t = b['type']
    if t == 'h3':
        m = re.match(r'^(\d+\.\d+)\s+(.*)$', b['html'])
        return f'<h3><span class="n">{m.group(1)}</span>{m.group(2)}</h3>' if m else f'<h3>{b["html"]}</h3>'
    if t == 'p':
        h = b['html']
        if refs and not h.startswith('<b>') and len(re.sub('<[^>]+>', '', h)) < 60:
            return f'<p class="refgrupo">{h}</p>'
        if re.match(r'^Fontes?( da tabela)?:', h):
            return f'<p class="fonte">{h}</p>'
        ld = lead(h)
        if ld in CALLOUTS:
            return f'<div class="callout {CALLOUTS[ld]}"><p>{h}</p></div>'
        return f'<p class="{"lead-b" if ld else ""}">{h}</p>'
    if t == 'ul':
        return '<ul>' + ''.join(f'<li>{i}</li>' for i in b['items']) + '</ul>'
    if t == 'ol':
        return f'<ol style="--start:{b["start"] - 1}">' + ''.join(f'<li>{i}</li>' for i in b['items']) + '</ol>'
    if t == 'code':
        f = b['text'].replace('^{2}', '²').replace('\\cdot', '·')
        f = re.sub(r'\s+', ' ', f)
        return f'<div class="formula">{html.escape(f)}</div>'
    if t == 'table':
        head, *rows = b['rows']
        ev_col = next((i for i, c in enumerate(head) if re.sub('<[^>]+>', '', c).strip() in ('Evidência', 'Etiqueta')), None)
        def cell(c, i):
            plain = re.sub('<[^>]+>', '', c).strip()
            if i == ev_col and plain in ('A', 'B', 'C'):
                return f'<td class="ev"><span class="badge {plain}">{plain}</span></td>'
            return f'<td>{c}</td>'
        th = ''.join(f'<th>{c}</th>' for c in head)
        tr = ''.join('<tr>' + ''.join(cell(c, i) for i, c in enumerate(r)) + '</tr>' for r in rows)
        return f'<table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>'
    return ''


def miolo(blocks):
    out, toc, refs = [], [], False
    for b in blocks:
        if b['type'] == 'h1':
            continue
        if b['type'] == 'h2':
            refs = b['html'].startswith('Referências')
            m = re.match(r'^Módulo (\d+)\s+—\s+(.*)$', b['html'])
            if m:
                k, title = f'Módulo {m.group(1)}', m.group(2)
                toc.append((m.group(1).zfill(2), k, title))
            else:
                k, title = ('Antes de começar' if b['html'] == 'Apresentação' else 'Bibliografia'), b['html']
                toc.append(('·', k, title))
            if refs:
                out.append('<section class="refs">')
            out.append(f'<div class="modulo"><div class="kicker">{k}</div><h2>{title}</h2><div class="rule"></div></div>')
            continue
        out.append(block_html(b, refs))
    if refs:
        out.append('</section>')
    tocs = ''.join(f'<li><span class="tn">{n}</span><span><span class="tk">{k}</span><span class="tt">{t}</span></span></li>' for n, k, t in toc)
    sumario = f'<section class="sumario"><div class="kicker">Conteúdo</div><h2>Sumário</h2><ol class="toc">{tocs}</ol></section>'
    # a apresentação não precisa abrir página nova logo após o sumário
    body = sumario + ''.join(out)
    return f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">{FONTS}<style>{MIOLO_CSS}</style></head><body>{body}</body></html>'


def capa(foto):
    img = ''
    if foto:
        data = base64.b64encode(open(foto, 'rb').read()).decode()
        img = f'<div class="foto" style="background-image:url(data:image/jpeg;base64,{data})"></div>'
    return f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">{FONTS}<style>{CAPA_CSS}</style></head><body>
<section class="capa">{img}<div class="moldura"></div>
<div class="topo">Curso para médicos</div>
<div class="bloco"><div class="k">Apostila do curso</div><h1>Radiofrequência <em>Microagulhada</em></h1>
<div class="sub">{SUBTITULO}</div>
<div class="desc">Da física e da biologia do tecido aos protocolos por indicação, com segurança e nível de evidência em cada recomendação.</div></div>
<div class="assin"><div><div class="nome">LÍVIA SERPA</div><div class="cargo">Tecnologias aplicadas à estética</div></div><div class="data">{DATA}</div></div>
</section></body></html>'''


if __name__ == '__main__':
    blocks = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    foto = sys.argv[3] if len(sys.argv) > 3 else None
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'miolo.html'), 'w').write(miolo(blocks))
    open(os.path.join(out, 'capa.html'), 'w').write(capa(foto))
    print('ok')
