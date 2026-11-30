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

def pn_tag(d, W, H, bw, pn):
    f = font(max(14, int(H * .045)), bold=False); d.text((W - bw * 2.2, H - bw * 1.6), pn, font=f, fill=BLK, anchor='rs')

def std(pn, wm, hm, kind, pictos, lines=()):
    img, d, top, bw = base(wm, hm, kind); W, H = img.size
    pad = int(min(W, H) * .07); bottom = H - bw - int(H * .09)
    txt_h = int(H * .17) if lines else 0
    area = [bw + pad, top + pad, W - bw - pad, bottom - txt_h]
    n = len(pictos); cw = (area[2] - area[0]) / n
    for i, p in enumerate(pictos):
        paste_fit(img, picto(p), (int(area[0] + i * cw + (pad / 3 if n > 1 else 0)), area[1], int(area[0] + (i + 1) * cw - (pad / 3 if n > 1 else 0)), area[3]))
    if n > 1:
        for i in range(1, n):
            x = int(area[0] + i * cw); d.line([x, area[1], x, area[3]], fill=BLK, width=max(2, bw // 2))
    if lines:
        for j, t in enumerate(lines):
            sz = int(txt_h * (.8 if len(lines) == 1 else .45))
            while sz > 8 and d.textlength(t, font=font(sz)) > (W - 2 * bw) * .88: sz -= 2
            y = bottom - txt_h + txt_h * ((j + .5) / len(lines))
            d.text((W / 2, y), t, font=font(sz), fill=BLK, anchor='mm')
    pn_tag(d, W, H, bw, pn); return img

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
    return img

# PN → (nome oficial PT, tipo, gerador/pictos, linhas, largura×altura m)
S = {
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
 '82476': ('Perigo - Risco de choques elétricos', 'perigo', ['p5_14', 'p5_20'], [], (.12, .09)),
 '82481': ('Perigo - Segurança da bateria/carregador', 'perigo', ['p5_21', 'p5_22', 'p6_14'], [], (.15, .08)),
 '82482': ('Etiqueta - Descida de emergência', 'info', ['p5_40'], [], (.06, .08)),
 '82487': ('Etiqueta - Leia o manual', 'manual', ['p5_00'], [], (.06, .065)),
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
GEN = {'arrows': arrows, 'hook': hook, 'led': led, 'estop': estop, 'cosmetic': cosmetic, 'gpanel': ground_panel, 'ppanel': plat_panel}
meta = {}
for pn, (nome, kind, pics, lines, size) in S.items():
    img = GEN[kind](pn) if kind in GEN else std(pn, size[0], size[1], kind, pics, lines)
    img.save(os.path.join(OUT, pn + '.png'), optimize=True)
    meta[pn] = {'nome': nome, 'tipo': kind, 'w': round(img.width / PX, 4), 'h': round(img.height / PX, 4), 'px': [img.width, img.height]}
json.dump(meta, open(os.path.join(OUT, 'adesivos.json'), 'w'), ensure_ascii=False, indent=1)
print(len(meta), 'adesivos gerados')
