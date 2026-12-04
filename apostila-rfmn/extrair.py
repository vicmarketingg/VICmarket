"""Extrai o conteúdo da apostila (PDF exportado sem identidade) para blocos estruturados em JSON.
Mantém o texto exatamente como está: títulos, parágrafos, listas, tabelas, negritos e links.
Uso: python3 extrair.py original.pdf conteudo.json"""
import sys, json, html, re
import pymupdf

LINK = 0x1757ac


def span_html(s, links):
    t = html.escape(s['text'].replace('​', ''))
    if not t:
        return ''
    if 'Semib' in s['font']:
        t = f'<b>{t}</b>'
    if s['color'] == LINK:
        r = pymupdf.Rect(s['bbox'])
        for l in links:
            if l.get('uri') and pymupdf.Rect(l['from']).intersects(r):
                return f'<a href="{html.escape(l["uri"])}">{t}</a>'
    return t


def join(parts):
    out = ''
    for p in parts:
        if out and not out.endswith((' ', '(', '[')) and not p.startswith((' ', ')', ',', '.', ';', ':')):
            out += ' '
        out += p
    # junta tags vizinhas iguais (<b>a</b> <b>b</b>)
    out = re.sub(r'</b>(\s*)<b>', r'\1', out)
    out = re.sub(r'(<a href="([^"]+)">)(.*?)</a>(\s*)<a href="\2">', lambda m: m.group(1) + m.group(3) + m.group(4), out)
    return out.strip()


def lines_of(page, links, boxes):
    res = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = [s for s in l['spans'] if s['text'].strip('​')]
            if not sp:
                continue
            x0, y0, x1, y1 = l['bbox']
            if any(pymupdf.Rect(bx).contains(pymupdf.Point((x0 + x1) / 2, (y0 + y1) / 2)) for bx in boxes):
                continue
            if sp[0]['size'] < 7:  # rodapé "Page x of y"
                continue
            res.append(dict(x=x0, y=y0, y1=y1, size=round(sp[0]['size'], 1), font=sp[0]['font'],
                            html=''.join(span_html(s, links) for s in sp), text=''.join(s['text'] for s in sp)))
    res.sort(key=lambda r: (round(r['y']), r['x']))
    return res


def table_grid(page, t):
    """Grade real da tabela a partir dos filetes desenhados (o detector junta/quebra linhas de texto errado)."""
    gray = []
    for d in page.get_drawings():
        fill = d.get('fill') or (1, 1, 1)
        if 0.88 < fill[0] < 0.96 and abs(fill[0] - fill[2]) < 0.06:  # filetes e fundo do cabeçalho (cinza)
            gray += [pymupdf.Rect(it[1]) for it in d['items'] if it[0] == 're']
    # parte dos filetes dentro da área detectada e segue os que se tocam até o fim real da tabela
    seed = pymupdf.Rect(t.bbox)
    area = None
    for r in gray:
        if seed.contains(pymupdf.Point((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)):
            area = pymupdf.Rect(r) if area is None else area | r
            break
    grew = area is not None
    while grew:
        grew = False
        for r in gray:
            if not area.contains(r) and (area + (-2, -2, 2, 2)).intersects(r):
                area |= r; grew = True
    hs, vs = set(), set()
    for r in gray:
        if area is None or not (area + (-1, -1, 1, 1)).contains(r):
            continue
        if r.height < 1.5 and r.width > 5:
            hs.add(round((r.y0 + r.y1) / 2))
        elif r.width < 1.5 and r.height > 5:
            vs.add(round((r.x0 + r.x1) / 2))
    area = area or pymupdf.Rect(t.bbox)
    def uniq(v):
        out = []
        for x in sorted(v):
            if not out or x - out[-1] > 3:
                out.append(x)
        return out
    ys = [area.y0] + [y for y in uniq(hs) if area.y0 + 3 < y < area.y1 - 3] + [area.y1]
    xs = [area.x0] + [x for x in uniq(vs) if area.x0 + 3 < x < area.x1 - 3] + [area.x1]
    return area, xs, ys


def table_rows(page, t, links):
    area, xs, ys = table_grid(page, t)
    cells = [[[] for _ in range(len(xs) - 1)] for _ in range(len(ys) - 1)]
    for b in page.get_text('dict', clip=area)['blocks']:
        for l in b.get('lines', []):
            x0, y0, x1, y1 = l['bbox']; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            ri = next((i for i in range(len(ys) - 1) if ys[i] <= cy < ys[i + 1]), None)
            ci = next((i for i in range(len(xs) - 1) if xs[i] <= x0 + 2 < xs[i + 1]), None)
            if ri is None or ci is None:
                continue
            cells[ri][ci].append(''.join(span_html(s, links) for s in l['spans']))
    return area, [[join(c) for c in row] for row in cells]


def extract(path):
    doc = pymupdf.open(path)
    blocks = []
    for pno, page in enumerate(doc):
        links = page.get_links()
        tabs = page.find_tables().tables
        grids = [table_rows(page, t, links) for t in tabs]
        boxes = [g[0] for g in grids]
        items = [('line', l['y'], l) for l in lines_of(page, links, boxes)]
        items += [('table', g[0].y0, g[1]) for g in grids]
        items.sort(key=lambda i: i[1])
        prev = None
        first = True
        for kind, y, obj in items:
            if kind == 'table':
                rows = obj
                if first and blocks and blocks[-1]['type'] == 'table' and len(blocks[-1]['rows'][0]) == len(rows[0]):
                    blocks[-1]['rows'] += rows[1:] if rows[0] == blocks[-1]['rows'][0] else rows  # continua da página anterior
                else:
                    blocks.append(dict(type='table', rows=rows))
                prev = None; first = False
                continue
            l = obj
            gap = (l['y'] - prev['y']) if prev else 99
            size = l['size']
            if 'Serif' in l['font']:
                lvl = {24.0: 'h1', 16.5: 'h2', 13.5: 'h3'}.get(size, 'h3')
                if blocks and blocks[-1]['type'] == lvl and prev and prev.get('kind') == lvl and gap < size * 1.6:
                    blocks[-1]['html'] = join([blocks[-1]['html'], l['html']])
                else:
                    blocks.append(dict(type=lvl, html=l['html']))
                l['kind'] = lvl; prev = l; first = False; continue
            if 'Mono' in l['font']:
                blocks.append(dict(type='code', text=l['text'])); l['kind'] = 'code'; prev = l; first = False; continue
            if size == 10.5:  # data / autoria do documento original
                prev = l; continue
            m = re.match(r'^(\d+)\.\s', l['text'])
            indented = l['x'] > 50 or bool(m)  # itens 10., 11.… começam mais à esquerda
            last = blocks[-1] if blocks else None
            cont_page = first and last is not None
            if indented:
                ltype = 'ol' if (m or (last and last['type'] == 'ol' and not m and l['x'] > 60 and (cont_page or gap < 20))) else 'ul'
                new_item = bool(m) or (not cont_page and gap >= 20) or (prev is not None and prev.get('kind') not in ('ol', 'ul'))
                if cont_page and last['type'] in ('ol', 'ul'):
                    ltype = last['type']
                    tail = re.sub('<[^>]+>', '', last['items'][-1]).rstrip()
                    new_item = bool(m) or tail.endswith(('.', ':', '?', '!', ')'))
                body = re.sub(r'^(\d+)\.\s*', '', l['html']) if m else l['html']
                if last and last['type'] == ltype and not new_item:
                    last['items'][-1] = join([last['items'][-1], body])
                elif last and last['type'] == ltype and (gap < 26 or cont_page):
                    last['items'].append(body)
                else:
                    blocks.append(dict(type=ltype, items=[body], start=int(m.group(1)) if m else 1))
                l['kind'] = ltype
            else:
                tail = re.sub('<[^>]+>', '', last.get('html', '')).rstrip() if last else ''
                continues = last and last['type'] == 'p' and (
                    (prev is not None and prev.get('kind') == 'p' and gap < 22) or
                    (cont_page and not tail.endswith(('.', ':', '?', '!'))))
                if continues:
                    last['html'] = join([last['html'], l['html']])
                else:
                    blocks.append(dict(type='p', html=l['html']))
                l['kind'] = 'p'
            prev = l; first = False
    return blocks


if __name__ == '__main__':
    b = extract(sys.argv[1])
    json.dump(b, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1)
    from collections import Counter
    print(Counter(x['type'] for x in b))
