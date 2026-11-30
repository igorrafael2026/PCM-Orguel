"""Gera os PNG dos adesivos (decals) da GS-3246 – jogo com símbolos (seção 120.1).

Fonte dos pictogramas: manual do operador Genie 114313PB (págs. 3–4,
"Símbolos e definições das ilustrações de riscos"), exportados em 600 dpi.
Fonte da lista/nomes oficiais: manual do operador 114312PB, "Inspeção dos
adesivos com símbolos – GS-2046, GS-2646 e GS-3246".

Uso: python3 gerar_adesivos.py <pasta_pictogramas> <pasta_saida>
Os PNG são uma reprodução fiel dos pictogramas oficiais montados no formato
de adesivo; não são a arte de impressão original da Genie.
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont

PICT, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
PX = 4200  # pixels por metro (≈ 107 dpi no tamanho real → nítido de perto no 3D)
F = '/usr/share/fonts/truetype/liberation/'
def font(sz, bold=True, italic=False):
    name = 'LiberationSans-' + ('BoldItalic' if bold and italic else 'Bold' if bold else 'Italic' if italic else 'Regular') + '.ttf'
    return ImageFont.truetype(F + name, sz)
RED, YEL, BLK, WHT, BLU, ORG = (200, 16, 46), (255, 205, 0), (0, 0, 0), (255, 255, 255), (0, 73, 150), (255, 121, 0)

def picto(name):
    return Image.open(os.path.join(PICT, name + '.png')).convert('RGBA')

def paste_fit(img, im, box):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    s = min(w / im.width, h / im.height); im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    img.alpha_composite(im, (x0 + (w - im.width) // 2, y0 + (h - im.height) // 2))

def alert_triangle(d, cx, cy, s, fill=YEL, edge=BLK):
    h = s * math.sqrt(3) / 2
    pts = [(cx, cy - h * .62), (cx - s / 2, cy + h * .38), (cx + s / 2, cy + h * .38)]
    d.polygon(pts, fill=fill, outline=edge, width=max(2, int(s * .07)))
    f = font(int(s * .55)); d.text((cx, cy + h * .02), '!', font=f, fill=edge, anchor='mm')

<<<<<<< HEAD
ISO = (255, 212, 0)  # amarelo dos adesivos Genie (padrão ISO, conforme fotos da máquina)
def base(wm, hm, kind):
    W, H = int(wm * PX), int(hm * PX)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    r = int(min(W, H) * .045); bw = max(3, int(min(W, H) * .012))
    fill = ISO if kind in ('perigo', 'manual') else WHT
    d.rounded_rectangle([0, 0, W - 1, H - 1], r, fill=fill, outline=(60, 60, 60), width=bw)
    return img, d, bw, bw

def iso_triangle(d, box, filled=False, lw=8):
    x0, y0, x1, y1 = box; w = x1 - x0; h = y1 - y0; s = min(w, h / .87)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    pts = [(cx, cy - s * .87 / 2), (cx - s / 2, cy + s * .87 / 2), (cx + s / 2, cy + s * .87 / 2)]
    if filled:
        d.polygon(pts, fill=BLK); d.text((cx, cy + s * .1), '!', font=font(int(s * .62)), fill=ISO, anchor='mm')
    else:
        d.line(pts + [pts[0]], fill=BLK, width=lw, joint='curve')
        inner = [(cx, cy - s * .87 / 2 + lw * 2.2), (cx - s / 2 + lw * 1.9, cy + s * .87 / 2 - lw * 1.1), (cx + s / 2 - lw * 1.9, cy + s * .87 / 2 - lw * 1.1)]
        d.line(inner + [inner[0]], fill=BLK, width=max(2, lw // 3), joint='curve')
    return (cx - s * .26, cy - s * .08, cx + s * .26, cy + s * .37)
=======
def base(wm, hm, kind):
    W, H = int(wm * PX), int(hm * PX)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    r = int(min(W, H) * .06); bw = max(4, int(min(W, H) * .025))
    d.rounded_rectangle([0, 0, W - 1, H - 1], r, fill=WHT, outline=BLK, width=bw)
    top = bw * 2
    if kind == 'perigo':  # faixa vermelha com triângulo de alerta (padrão ANSI Z535 sem palavras)
        bh = int(H * .2); d.rounded_rectangle([bw, bw, W - bw - 1, bh], r, fill=RED); d.rectangle([bw, bh - r, W - bw - 1, bh], fill=RED)
        alert_triangle(d, W / 2, bh / 2 + bw / 2, bh * .8, fill=WHT, edge=RED)
        top = bh + bw
    elif kind == 'manual':  # informação obrigatória: faixa azul
        bh = int(H * .14); d.rounded_rectangle([bw, bw, W - bw - 1, bh], r, fill=BLU); d.rectangle([bw, bh - r, W - bw - 1, bh], fill=BLU)
        top = bh + bw
    return img, d, top, bw
>>>>>>> origin/main

def pn_tag(d, W, H, bw, pn):
    f = font(max(14, int(H * .045)), bold=False); d.text((W - bw * 2.2, H - bw * 1.6), pn, font=f, fill=BLK, anchor='rs')

def std(pn, wm, hm, kind, pictos, lines=()):
    img, d, top, bw = base(wm, hm, kind); W, H = img.size
<<<<<<< HEAD
    pad = int(min(W, H) * .05)
    txt_h = int(H * .17) if lines else 0
    cells = list(pictos)
    if kind == 'manual': cells = ['!'] + cells
    n = len(cells); x0, x1 = bw + pad / 2, W - bw - pad / 2; cw = (x1 - x0) / n
    y0, y1 = bw + pad, H - bw - pad - txt_h - int(H * .05)
    lw = max(3, int(min(cw, y1 - y0) * .035))
    for i, p in enumerate(cells):
        bx = (int(x0 + i * cw + pad / 2), y0, int(x0 + (i + 1) * cw - pad / 2), y1)
        if p == '!': iso_triangle(d, bx, filled=True)
        elif kind == 'perigo' and i == 0:
            inner = iso_triangle(d, bx, lw=lw); paste_fit(img, picto(p), tuple(int(v) for v in inner))
        else: paste_fit(img, picto(p), bx)
    for i in range(1, n):
        x = int(x0 + i * cw); d.line([x, bw * 2, x, H - bw * 2], fill=BLK, width=max(2, lw // 2))
=======
    pad = int(min(W, H) * .07); bottom = H - bw - int(H * .09)
    txt_h = int(H * .17) if lines else 0
    area = [bw + pad, top + pad, W - bw - pad, bottom - txt_h]
    n = len(pictos); cw = (area[2] - area[0]) / n
    for i, p in enumerate(pictos):
        paste_fit(img, picto(p), (int(area[0] + i * cw + (pad / 3 if n > 1 else 0)), area[1], int(area[0] + (i + 1) * cw - (pad / 3 if n > 1 else 0)), area[3]))
    if n > 1:
        for i in range(1, n):
            x = int(area[0] + i * cw); d.line([x, area[1], x, area[3]], fill=BLK, width=max(2, bw // 2))
>>>>>>> origin/main
    if lines:
        for j, t in enumerate(lines):
            sz = int(txt_h * (.8 if len(lines) == 1 else .45))
            while sz > 8 and d.textlength(t, font=font(sz)) > (W - 2 * bw) * .88: sz -= 2
<<<<<<< HEAD
            y = y1 + int(H * .02) + txt_h * ((j + .5) / len(lines))
            d.text((W / 2, y), t, font=font(sz), fill=BLK, anchor='mm')
    f = font(max(12, int(H * .045)), bold=False); d.text((x0 + cw * .5, H - bw * 2.2), pn + (' B' if kind in ('perigo', 'manual') else ''), font=f, fill=BLK, anchor='ms')
    return img
=======
            y = bottom - txt_h + txt_h * ((j + .5) / len(lines))
            d.text((W / 2, y), t, font=font(sz), fill=BLK, anchor='mm')
    pn_tag(d, W, H, bw, pn); return img
>>>>>>> origin/main

def arrows(pn):  # setas de direção (azul/amarelo, iguais ao joystick)
    img, d, top, bw = base(.11, .055, 'info'); W, H = img.size
    m = H / 2
    for col, x0, x1 in ((BLU, W * .08, W * .47), (YEL, W * .92, W * .53)):
        sgn = 1 if x1 > x0 else -1; hl = H * .35
        d.rectangle([min(x0, x1 - sgn * hl), m - H * .12, max(x0, x1 - sgn * hl), m + H * .12], fill=col, outline=BLK, width=3)
        d.polygon([(x1, m), (x1 - sgn * hl, m - H * .3), (x1 - sgn * hl, m + H * .3)], fill=col, outline=BLK, width=3)
    pn_tag(d, W, H, bw, pn); return img

def hook(pn):  # olhal de elevação
    img, d, top, bw = base(.06, .07, 'info'); W, H = img.size
    cx, w = W / 2, max(6, int(W * .07))
    d.line([cx, H * .12, cx, H * .45], fill=BLK, width=w)
    d.ellipse([cx - W * .07, H * .06, cx + W * .07, H * .2], outline=BLK, width=w)
    d.arc([cx - W * .25, H * .3, cx + W * .25, H * .82], 330, 200, fill=BLK, width=w)
    d.polygon([(cx - W * .25, H * .55), (cx - W * .33, H * .45), (cx - W * .14, H * .45)], fill=BLK)
    pn_tag(d, W, H, bw, pn); return img

def led(pn):  # LED do resultado do diagnóstico
    img, d, top, bw = base(.08, .06, 'info'); W, H = img.size
    d.rounded_rectangle([W * .15, H * .18, W * .85, H * .62], int(H * .05), fill=(25, 25, 25))
    d.text((W / 2, H * .4), '88', font=font(int(H * .34)), fill=(255, 40, 40), anchor='mm')
    d.text((W / 2, H * .77), 'LED', font=font(int(H * .14)), fill=BLK, anchor='mm')
    pn_tag(d, W, H, bw, pn); return img

def estop(pn):  # parada de emergência: disco amarelo atrás do botão
    S = int(.065 * PX); img = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.ellipse([0, 0, S - 1, S - 1], fill=YEL, outline=BLK, width=4)
    d.ellipse([S * .3, S * .3, S * .7, S * .7], fill=(60, 60, 60))
    return img

def cosmetic(pn):  # Decorativa – Genie GS-3246 (letras brancas)
    W, H = int(.95 * PX), int(.13 * PX)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.text((W * .02, H * .5), 'Genie', font=font(int(H * .9), italic=True), fill=WHT, anchor='lm')
    d.text((W * .98, H * .55), 'GS™-3246', font=font(int(H * .62)), fill=WHT, anchor='rm')
    return img

def ground_panel(pn):  # Painel de controle de solo (mesma disposição dos itens no 3D: 0,18 × 0,22 m)
    W, H = int(.16 * PX), int(.2 * PX)
    img = Image.new('RGBA', (W, H), (40, 42, 46, 255)); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline=YEL, width=6)
    P = lambda x, y: (W / 2 + x * PX, H / 2 - y * PX)
    cx, cy = P(-.04, .07)  # chave de ignição: plataforma / desligado / solo
    for ang, lab in ((-55, 'PLAT'), (0, 'OFF'), (55, 'SOLO')):
        a = math.radians(ang - 90); x, y = cx + math.cos(a) * .024 * PX, cy + math.sin(a) * .02 * PX + .006 * PX
        d.text((x, y), lab, font=font(int(H * .04)), fill=WHT, anchor='mm')
    d.ellipse([cx - .016 * PX, cy - .016 * PX, cx + .016 * PX, cy + .016 * PX], outline=(150, 150, 150), width=3)
    ex, ey = P(.045, .07); d.ellipse([ex - .031 * PX, ey - .031 * PX, ex + .031 * PX, ey + .031 * PX], fill=YEL)
    tx, ty = P(.045, -.015)
    d.polygon([(tx, ty - H * .16), (tx - W * .06, ty - H * .1), (tx + W * .06, ty - H * .1)], fill=WHT)
    d.polygon([(tx, ty + H * .16), (tx - W * .06, ty + H * .1), (tx + W * .06, ty + H * .1)], fill=WHT)
    hx, hy = P(-.04, -.015); d.text((hx, hy + .028 * PX), 'HORAS', font=font(int(H * .035)), fill=WHT, anchor='mm')
    bx, by = P(0, -.075); d.text((bx, by + H * .07), '7A', font=font(int(H * .05)), fill=WHT, anchor='mm')
    f = font(int(H * .035), bold=False); d.text((W - 10, H - 8), pn, font=f, fill=WHT, anchor='rs')
    return img

<<<<<<< HEAD
def plat_panel(pn):  # 97772 B – sobreposição transparente do topo da caixa Gen 5 (conforme foto)
    W, H = int(.15 * PX), int(.12 * PX)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, W - 1, H - 1], int(H * .08), fill=(18, 19, 22, 255), outline=(200, 200, 200), width=3)
    U = lambda x, y: (x * W, y * H); lw = max(3, int(W * .008)); C = (235, 235, 235)
    def arrows2(x, y):  # setas azul/amarela (frente/trás)
        d.polygon([U(x - .07, y), U(x - .03, y - .03), U(x - .03, y + .03)], fill=(60, 150, 230)); d.line([U(x - .03, y), U(x, y)], fill=(60, 150, 230), width=lw * 2)
        d.polygon([U(x + .07, y), U(x + .03, y - .03), U(x + .03, y + .03)], fill=(250, 210, 0)); d.line([U(x, y), U(x + .03, y)], fill=(250, 210, 0), width=lw * 2)
    def btn(x, y): d.ellipse([*U(x - .035, y - .045), *U(x + .035, y + .045)], fill=(70, 72, 78), outline=(150, 150, 150), width=2)
    # elevação (tesoura) e tração (máquina)
    d.line([U(.12, .15), U(.2, .3), U(.28, .15), U(.36, .3)], fill=C, width=lw); d.rectangle([*U(.1, .1), *U(.38, .14)], outline=C, width=lw)
    btn(.24, .4); arrows2(.24, .52)
    d.rectangle([*U(.62, .14), *U(.8, .28)], outline=C, width=lw); d.ellipse([*U(.64, .28), *U(.69, .34)], outline=C, width=lw); d.ellipse([*U(.74, .28), *U(.79, .34)], outline=C, width=lw)
    btn(.71, .4); arrows2(.71, .52)
    # tartaruga (velocidade) e buzina
    d.arc([*U(.15, .62), *U(.3, .78)], 180, 360, fill=C, width=lw); d.line([U(.15, .7), U(.31, .7)], fill=C, width=lw); d.ellipse([*U(.3, .64), *U(.35, .7)], outline=C, width=lw)
    d.polygon([U(.62, .64), U(.7, .68), U(.7, .76), U(.62, .8)], outline=C, width=lw); d.rectangle([*U(.57, .68), *U(.62, .76)], outline=C, width=lw)
    # display LED e baterias
    d.rounded_rectangle([*U(.38, .6), *U(.55, .78)], 6, fill=(45, 45, 50), outline=(120, 120, 120), width=2)
    d.text(U(.465, .69), '88', font=font(int(H * .1)), fill=(255, 60, 40), anchor='mm')
    for k, x in enumerate((.78, .9)):
        d.rounded_rectangle([*U(x - .05, .6), *U(x + .05, .72)], 5, outline=C, width=lw)
        d.rectangle([*U(x - .045, .76), *U(x + .045, .88)], outline=C, width=lw)
        if k == 0: d.line([U(x, .78), U(x - .015, .83), U(x + .015, .83), U(x, .87)], fill=C, width=lw)
    # STOP com faixa amarela
    d.polygon([U(.0, .82), U(.3, .82), U(.3, 1), U(0, 1)], fill=(250, 210, 0))
    d.text(U(.15, .78), 'STOP', font=font(int(H * .1)), fill=WHT, anchor='mm')
    d.text(U(.95, .97), '97772 B', font=font(int(H * .045), bold=False), fill=C, anchor='rs')
    return img

def force_manual(pn):  # 82497 – força manual (vista na bandeja de baterias)
    img, d, top, bw = base(.11, .11, 'perigo'); W, H = img.size
    d.line([W * .36, bw, W * .36, H - bw], fill=BLK, width=4); d.line([W * .36, H / 2, W - bw, H / 2], fill=BLK, width=4)
    d.line([W * .78, bw, W * .78, H - bw], fill=BLK, width=4)
    inner = iso_triangle(d, (bw * 3, H * .2, W * .34, H * .8)); paste_fit(img, picto('p5_10'), tuple(int(v) for v in inner))
    paste_fit(img, picto('p6_22'), (int(W * .38), int(H * .05), int(W * .76), int(H * .48)))
    paste_fit(img, picto('p6_22'), (int(W * .38), int(H * .52), int(W * .76), int(H * .95)))
    for y, t in ((.25, '400 N'), (.75, '200 N')): d.text((W * .89, H * y), t, font=font(int(H * .07)), fill=BLK, anchor='mm')
    d.text((W * .1, H - bw * 2), pn, font=font(int(H * .04), bold=False), fill=BLK, anchor='ls')
    return img

def org_logo(pn):  # logo ORGUEL (branco com símbolo laranja) – lateral do chassi
    W, H = int(.62 * PX), int(.11 * PX)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    r = H * .48; cx, cy = r + 4, H / 2
    d.pieslice([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=(244, 111, 33))
    d.pieslice([cx - r, cy - r, cx + r, cy + r], 90, 180, fill=(244, 111, 33))
    d.rectangle([cx - r * .1, cy - r * .1, cx + r, cy + r], fill=(0, 0, 0, 0))
    d.rectangle([cx + r * .12, cy - r * .02, cx + r * .45, cy + r], fill=(244, 111, 33))
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf' if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf') else F + 'LiberationSans-Bold.ttf', int(H * .95))
    d.text((cx + r * 1.15, cy + H * .04), 'ORGUEL', font=f, fill=WHT, anchor='lm')
    return img

def org_assist(pn):  # etiqueta amarela de assistência técnica (texto exato da foto)
    W, H = int(.42 * PX), int(.11 * PX)
    img = Image.new('RGBA', (W, H), (255, 228, 60, 255)); d = ImageDraw.Draw(img); NAV = (20, 50, 130)
    d.text((W / 2, H * .17), 'PARA ASSISTÊNCIA TÉCNICA, LIGUE: 0800 200 0001', font=font(int(H * .13)), fill=NAV, anchor='mm')
    d.text((W / 2, H * .37), 'OBRIGATÓRIO INFORMAR O NÚMERO:', font=font(int(H * .13)), fill=NAV, anchor='mm')
    d.text((W * .07, H * .73), 'NP:', font=font(int(H * .14)), fill=NAV, anchor='mm')
    digs = '024.0012.003'; x = W * .13; bw_ = W * .075
    for ch in digs:
        if ch == '.': d.text((x + 2, H * .86), '.', font=font(int(H * .2)), fill=NAV, anchor='mm'); x += W * .012; continue
        d.rectangle([x, H * .52, x + bw_, H * .94], fill=WHT); d.text((x + bw_ / 2, H * .73), ch, font=font(int(H * .3)), fill=NAV, anchor='mm'); x += bw_ + W * .005
    return img

def org_patr(pn):  # etiqueta de patrimônio com código de barras
    W, H = int(.075 * PX), int(.03 * PX)
    img = Image.new('RGBA', (W, H), (230, 236, 242, 255)); d = ImageDraw.Draw(img)
    d.text((W * .5, H * .14), 'ORGUEL', font=font(int(H * .2)), fill=(20, 50, 130), anchor='mm')
    import random; random.seed(24); x = W * .06
    while x < W * .94:
        w = random.choice((1, 2, 3)); d.rectangle([x, H * .3, x + w, H * .72], fill=BLK); x += w + random.choice((1, 2, 3))
    d.text((W * .5, H * .87), 'Patrimônio  024.0012.003', font=font(int(H * .14), bold=False), fill=BLK, anchor='mm')
    return img

def reflet(pn):  # faixa refletiva vermelho/branco (cantos do chassi e da plataforma)
    W, H = int(.3 * PX), int(.05 * PX)
    img = Image.new('RGBA', (W, H), (240, 240, 240, 255)); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W * .5, H], fill=(235, 40, 50))
    for y in range(0, H, 8):
        for x in range(0, W, 8): d.point((x + (y // 8 % 2) * 4, y), fill=(255, 255, 255, 120) if x > W / 2 else (255, 120, 120))
    d.ellipse([W * .56, H * .2, W * .63, H * .8], outline=(200, 40, 50), width=3)
=======
def plat_panel(pn):  # Painel de controle da plataforma (sobre a caixa Gen 5: 0,13 × 0,08 m)
    W, H = int(.13 * PX), int(.08 * PX)
    img = Image.new('RGBA', (W, H), (30, 31, 34, 255)); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline=YEL, width=5)
    xs = [-.035, -.01, .015, .04]  # posição dos 4 botões (m, a partir do centro)
    for x, lab in zip(xs, ['ELEV', 'TRAÇ', 'VEL', 'BUZ']):
        cx = W / 2 + x * PX; cy = H / 2
        d.ellipse([cx - W * .07, cy - W * .07, cx + W * .07, cy + W * .07], outline=YEL, width=4)
        d.text((cx, cy + H * .32), lab, font=font(int(H * .1)), fill=WHT, anchor='mm')
    f = font(int(H * .07), bold=False); d.text((W - 8, H - 6), pn, font=f, fill=WHT, anchor='rs')
>>>>>>> origin/main
    return img

# PN → (nome oficial PT, tipo, gerador/pictos, linhas, largura×altura m)
S = {
<<<<<<< HEAD
 'ORG-LOGO': ('Adesivo Orguel – logotipo', 'orglogo', None, [], None),
 'ORG-ASSIST': ('Adesivo Orguel – assistência técnica 0800 200 0001 (NP 024.0012.003)', 'orgassist', None, [], None),
 'ORG-PATR': ('Etiqueta Orguel – patrimônio 024.0012.003', 'orgpatr', None, [], None),
 'REFLET': ('Faixa refletiva vermelho/branco', 'reflet', None, [], None),
 '82497': ('Perigo - Força manual 400 N / 200 N', 'force', None, [], None),
=======
>>>>>>> origin/main
 '28174': ('Etiqueta - Alimentação para a plataforma, 230 V', 'info', ['p6_20'], ['230 V'], (.09, .08)),
 '40434': ('Etiqueta - Ponto de amarração (talabarte)', 'info', ['p6_13'], [], (.08, .055)),
 '43618': ('Etiqueta - Setas de direção', 'arrows', None, [], None),
 '43658': ('Etiqueta - Alimentação para carregador, 230 V', 'info', ['p6_03'], ['230 V'], (.07, .08)),
 '44981': ('Etiqueta - Ar comprimido para a plataforma, 7,58 bar', 'info', ['p6_21'], ['7,58 bar'], (.09, .08)),
 '52475': ('Etiqueta - Ponto de amarração para transporte', 'info', ['p6_12'], [], (.06, .06)),
 '62058': ('Decorativa - Genie GS-3246', 'cosmetic', None, [], None),
 '72086': ('Etiqueta - Olhal de elevação', 'hook', None, [], None),
 '72143': ('Etiqueta - Parada de emergência', 'estop', None, [], None),
 '82473': ('Perigo - Acesso ao compartimento', 'perigo', ['p5_43'], [], (.08, .085)),
 '82474': ('Perigo - Calço de segurança', 'perigo', ['p5_30'], [], (.08, .09)),
<<<<<<< HEAD
 '82476': ('Perigo - Risco de choques elétricos', 'perigo', ['p5_14', 'p5_20'], [], (.2, .085)),
 '82481': ('Perigo - Segurança da bateria/carregador', 'perigo', ['p5_22', 'p5_21', 'p6_14'], [], (.16, .08)),
 '82482': ('Etiqueta - Descida de emergência', 'info', ['p5_40'], [], (.06, .08)),
 '82487': ('Etiqueta - Leia o manual', 'manual', ['p5_00'], [], (.12, .065)),
=======
 '82476': ('Perigo - Risco de choques elétricos', 'perigo', ['p5_14', 'p5_20'], [], (.12, .09)),
 '82481': ('Perigo - Segurança da bateria/carregador', 'perigo', ['p5_21', 'p5_22', 'p6_14'], [], (.15, .08)),
 '82482': ('Etiqueta - Descida de emergência', 'info', ['p5_40'], [], (.06, .08)),
 '82487': ('Etiqueta - Leia o manual', 'manual', ['p5_00'], [], (.06, .065)),
>>>>>>> origin/main
 '82495': ('Perigo - Segurança de comando de freio e instruções de operação', 'perigo', ['p6_01', 'p6_02'], [], (.12, .08)),
 '82502': ('Etiqueta - LED do resultado do diagnóstico', 'led', None, [], None),
 '82560': ('Perigo - Risco de penetração na pele', 'perigo', ['p5_24', 'p5_44'], [], (.12, .085)),
 '82562': ('Perigo - Risco de esmagamento', 'perigo', ['p5_02', 'p5_31'], [], (.13, .085)),
 '82567': ('Painel de controle de solo', 'gpanel', None, [], None),
 '82705': ('Etiqueta - Carga na roda, GS-3246', 'info', ['p6_10'], ['GS-3246'], (.06, .07)),
 '82733': ('Perigo - Capacidade máxima, 318 kg, GS-3246', 'perigo', ['p6_30'], ['318 kg', '2 pessoas'], (.075, .1)),
 '82736': ('Perigo - Força lateral, 467 N, GS-3246', 'perigo', ['p6_22'], ['467 N'], (.065, .09)),
 '97719': ('Etiqueta - Braço de segurança', 'info', ['p5_30'], [], (.07, .07)),
 '97772': ('Painel de controle da plataforma', 'ppanel', None, [], None),
 '114334': ('Perigo - Risco de choques elétricos, plugue', 'perigo', ['p6_03', 'p6_04'], [], (.1, .08)),
 '114337': ('Perigo - Risco de tombamento, chave limitadora', 'perigo', ['p5_10'], [], (.06, .095)),
 '114338': ('Perigo - Risco de tombamento, alarme de inclinação', 'perigo', ['p5_11'], [], (.06, .095)),
 '114361': ('Etiqueta - Diagrama de transporte', 'info', ['p6_11'], [], (.12, .06)),
 '114370': ('Perigo - Risco de tombamento, baterias', 'perigo', ['p5_12', 'p6_00'], ['bandeja ≥ 152 kg'], (.11, .1)),
 '114372': ('Perigo - Risco de tombamento, bandejas abertas', 'perigo', ['p5_13', 'p5_34'], [], (.11, .09)),
}
<<<<<<< HEAD
GEN = {'force': force_manual, 'orglogo': org_logo, 'orgassist': org_assist, 'orgpatr': org_patr, 'reflet': reflet, 'arrows': arrows, 'hook': hook, 'led': led, 'estop': estop, 'cosmetic': cosmetic, 'gpanel': ground_panel, 'ppanel': plat_panel}
=======
GEN = {'arrows': arrows, 'hook': hook, 'led': led, 'estop': estop, 'cosmetic': cosmetic, 'gpanel': ground_panel, 'ppanel': plat_panel}
>>>>>>> origin/main
meta = {}
for pn, (nome, kind, pics, lines, size) in S.items():
    img = GEN[kind](pn) if kind in GEN else std(pn, size[0], size[1], kind, pics, lines)
    img.save(os.path.join(OUT, pn + '.png'), optimize=True)
    meta[pn] = {'nome': nome, 'tipo': kind, 'w': round(img.width / PX, 4), 'h': round(img.height / PX, 4), 'px': [img.width, img.height]}
json.dump(meta, open(os.path.join(OUT, 'adesivos.json'), 'w'), ensure_ascii=False, indent=1)
print(len(meta), 'adesivos gerados')
