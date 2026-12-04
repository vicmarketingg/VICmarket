"""Aplica a identidade visual da Dra. Lívia Serpa em PDFs de aula cujas páginas são imagens.

- Fundo marrom-escuro  -> azul-marinho (mantém o brilho/degradê original)
- Dourado / cobre      -> rose gold
- Marca "LUNYA / Tecnologia que transforma" -> "LÍVIA SERPA" (imagem e texto pesquisável)
Ilustrações, fotos, texto branco e tamanho das letras são preservados.

Uso: python3 recolorir.py entrada.pdf saida.pdf
"""
import sys, io
import numpy as np
import pymupdf
from PIL import Image, ImageDraw, ImageFont, ImageFilter

NAVY_DARK = np.array([10, 19, 34]) / 255      # #0A1322
NAVY_LIGHT = np.array([40, 64, 94]) / 255     # #28405E
FONT_DIR = __file__.rsplit('/', 1)[0] + '/fontes/'


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def rgb_to_hsv(a):
    mx = a.max(-1); mn = a.min(-1); d = mx - mn
    s = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    h = np.zeros_like(mx)
    dd = np.maximum(d, 1e-6)
    h = np.where(mx == r, ((g - b) / dd) % 6, h)
    h = np.where(mx == g, (b - r) / dd + 2, h)
    h = np.where(mx == b, (r - g) / dd + 4, h)
    h = np.where(d == 0, 0, h) * 60
    return h, s, mx


def hsv_to_rgb(h, s, v):
    c = v * s; hp = (h / 60) % 6; x = c * (1 - np.abs(hp % 2 - 1)); m = v - c
    z = np.zeros_like(h)
    conds = [(hp < 1), (hp < 2), (hp < 3), (hp < 4), (hp < 5), (hp >= 5)]
    vals = [(c, x, z), (x, c, z), (z, c, x), (z, x, c), (x, z, c), (c, z, x)]
    r = np.select(conds, [v_[0] for v_ in vals]); g = np.select(conds, [v_[1] for v_ in vals]); b = np.select(conds, [v_[2] for v_ in vals])
    return np.stack([r + m, g + m, b + m], -1)


def blur(mask, r):
    im = Image.fromarray((np.clip(mask, 0, 1) * 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.BoxBlur(r))).astype(np.float32) / 255


def recolor(img):
    a = np.asarray(img.convert('RGB')).astype(np.float32) / 255
    h, s, v = rgb_to_hsv(a)
    # Ilustrações = áreas grandes de cor viva (pele, gordura, laser). Ficam como estão.
    vivid = smoothstep(0.30, 0.45, v) * smoothstep(0.35, 0.5, s)
    illus = smoothstep(0.66, 0.78, blur(vivid, 90))  # janela larga: letras grossas de título não passam deste limiar
    illus = np.maximum(illus, smoothstep(0.04, 0.16, blur(illus, 70)))  # inclui as sombras internas da ilustração
    keep = 1 - illus
    # o tom do pixel só conta quando há cor suficiente; abaixo disso todo escuro é fundo (evita chuvisco da compressão)
    warm_hue = 1 - smoothstep(55, 75, np.where(h > 300, 0, h))
    warm = np.maximum(warm_hue, 1 - smoothstep(0.03, 0.09, v * s))
    warm = blur(warm, 2)
    # 1) fundo: pixels escuros e quentes viram azul-marinho com o mesmo brilho relativo
    w_dark = (1 - smoothstep(0.17, 0.30, v)) * warm * keep
    t = np.clip(blur(v, 2) / 0.20, 0, 1)[..., None] ** 0.85
    navy = NAVY_DARK + (NAVY_LIGHT - NAVY_DARK) * t
    # 2) dourado/cobre (texto, linhas, ícones) vira rose gold: menos saturado, levemente rosado
    gold = smoothstep(18, 24, h) * (1 - smoothstep(46, 52, h)) * smoothstep(0.25, 0.35, s) * smoothstep(0.20, 0.32, v) * keep
    rg = hsv_to_rgb(np.full_like(h, 24.0), s * 0.52, np.minimum(1, v * 1.04))
    out = a * (1 - gold[..., None]) + rg * gold[..., None]
    out = out * (1 - w_dark[..., None]) + navy * w_dark[..., None]
    return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8))


def erase_rect(img, box):
    """Apaga uma área preenchendo cada linha com a interpolação entre as bordas (mantém o degradê do fundo)."""
    a = np.asarray(img).astype(np.float32)
    x0, y0, x1, y1 = box
    left = a[y0:y1, x0 - 6:x0 - 2].mean(1); right = a[y0:y1, x1 + 2:x1 + 6].mean(1)
    k = np.linspace(0, 1, x1 - x0)[None, :, None]
    a[y0:y1, x0:x1] = left[:, None] * (1 - k) + right[:, None] * k
    return Image.fromarray(a.astype(np.uint8))


def brand(img, right_x, top_y, scale):
    d = ImageDraw.Draw(img)
    name = ImageFont.truetype(FONT_DIR + 'PlayfairDisplay.ttf', int(23 * scale))
    sub = ImageFont.truetype(FONT_DIR + 'Jost.ttf', int(10.2 * scale))
    def spaced(text, font, y, fill, track):
        widths = [d.textlength(ch, font=font) for ch in text]
        total = sum(widths) + track * (len(text) - 1)
        x = right_x - total
        for ch, wch in zip(text, widths):
            d.text((x, y), ch, font=font, fill=fill); x += wch + track
    spaced('LÍVIA SERPA', name, top_y - 4 * scale, (200, 165, 134), 4.2 * scale)
    spaced('TECNOLOGIAS APLICADAS À ESTÉTICA', sub, top_y + 29 * scale, (200, 206, 216), 1.6 * scale)
    return img


def process(src, dst):
    doc = pymupdf.open(src)
    for pno, page in enumerate(doc):
        imgs = page.get_images(full=True)
        assert len(imgs) == 1, f'página {pno+1}: esperava 1 imagem'
        xref = imgs[0][0]
        pix = pymupdf.Pixmap(doc, xref)
        img = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
        sc = pix.width / page.rect.width
        hits = [w for w in page.get_text('words') if w[4].upper() in ('LUNYA', 'TECNOLOGIA', 'QUE', 'TRANSFORMA') and w[0] > page.rect.width * 0.6 and w[1] < page.rect.height * 0.35]
        img = recolor(img)
        if hits:
            x0 = min(w[0] for w in hits); y0 = min(w[1] for w in hits); x1 = max(w[2] for w in hits); y1 = max(w[3] for w in hits)
            img = erase_rect(img, (int((x0 - 12) * sc), int((y0 - 6) * sc), int((x1 + 8) * sc), int((y1 + 6) * sc)))
            img = brand(img, int(x1 * sc), int(y0 * sc), sc)
            for w in hits:  # remove a marca antiga da camada de texto (sem mexer na imagem)
                page.add_redact_annot(pymupdf.Rect(w[:4]))
            page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=0)
            page.insert_text((x1 - 140, y0 + 18), 'LÍVIA SERPA', fontsize=14, render_mode=3)
        buf = io.BytesIO(); img.save(buf, 'JPEG', quality=84, optimize=True)
        page.replace_image(xref, stream=buf.getvalue())
        print(f'página {pno+1} ok' + (' (marca trocada)' if hits else ''))
    doc.set_metadata({**doc.metadata, 'author': 'Dra. Lívia Serpa'})
    doc.save(dst, garbage=4, deflate=True)


if __name__ == '__main__':
    process(sys.argv[1], sys.argv[2])
