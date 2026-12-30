"""Flipa3D — reel pieza especial a medida (adivinanza) v1 (1080x1920, 30 fps).
Uso: python3 flipa_soporte_v1.py salida.mp4 | prev 1,5,9
"""
import json, math, subprocess, sys
from PIL import Image, ImageDraw, ImageOps
import flipa_comedero_v1 as C
import flipa_maceta_v2 as M
from flipa_comedero_v1 import (W, H, FPS, YEL, COR, COR2, NAVY, TURQ, WHITE, font, clamp, ease, fade, elastic, pop,
                               paste_center, draw_cube, background, pill_text, title, stamp, swatches,
                               F_T1, F_T2, F_T3, F_CHIP, F_BIG, F_SM, small_logo)

BASE = C.BASE
VOFF = 0.3
TOTAL = 42.6
GREY = (150, 155, 165)

WRAW = json.load(open(BASE + 'words_pieza_v1.json'))
WORDS = [[w['text'], w['start'] + VOFF, w['end'] + VOFF] for w in WRAW if not (w['text'].startswith('[') and w['text'].endswith(']'))]
C.WORDS = WORDS
C.CH = C.chunks(WORDS)
M.WORDS = WORDS

M.KEYS[:] = [
    (0.00, 860, 1300, 0, 8), (0.45, 860, 1300, 280, 8), (16.6, 860, 1300, 280, 8),
    (17.0, 900, 250, 170, 8), (32.6, 900, 250, 170, 8),
    (32.9, 540, 560, 260, 0), (36.8, 540, 560, 260, 0),
    (37.1, 900, 250, 170, 8), (41.0, 900, 250, 170, 8),
    (41.5, 540, -400, 280, 0), (42.6, 540, -400, 280, 0),
]

def load(n):
    return ImageOps.exif_transpose(Image.open(C.FOT + f' ({n}).jpeg')).convert('RGB')
P_FRASE = load(8)
CW, CHh = 640, 1138
FULL = (0, 0, 900, 1600); FRASE = (212, 350, 718, 1250)

def tall_card(ov, src, box, cx, cy, sc=1.0, rot=0.0):
    if sc <= 0.02: return
    im = src.crop(tuple(int(v) for v in box)).resize((CW, CHh), Image.BILINEAR)
    pad = 16; c = Image.new('RGBA', (CW + pad * 2 + 40, CHh + pad * 2 + 40), (0, 0, 0, 0))
    ImageDraw.Draw(c).rounded_rectangle((26, 32, 26 + CW + pad * 2, 32 + CHh + pad * 2), 50, fill=(30, 35, 64, 70))
    ImageDraw.Draw(c).rounded_rectangle((20, 20, 20 + CW + pad * 2, 20 + CHh + pad * 2), 50, fill=WHITE)
    m = Image.new('L', (CW, CHh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, CW - 1, CHh - 1), 36, fill=255)
    c.paste(im, (20 + pad, 20 + pad), m)
    paste_center(ov, c, cx, cy, sc, rot)

def crossed(ov, t, t0, s, cx, cy, rot):
    if t < t0: return
    sc = pop(t, t0)
    pill_text(ov, s, F_T2, cx, cy, NAVY, WHITE, sc, rot)
    if t >= t0 + 0.35:
        p = clamp((t - t0 - 0.35) / 0.2); d = ImageDraw.Draw(ov); w = 150
        d.line((cx - w, cy + 30, cx - w + 2 * w * p, cy + 30 - 60 * p), fill=COR + (255,), width=18)

from PIL import ImageFilter
_bulb = {}
def bulb(ov, t, t0, t1, cx, cy):
    if t < t0 or t > t1 + 0.3: return
    a = 1 - fade(t, t1, t1 + 0.3); sc = pop(t, t0, 0.5) * a
    if 'im' not in _bulb:
        im = Image.new('RGBA', (700, 760), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        g = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((90, 40, 610, 560), fill=(255, 210, 90, 170))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(60)))
        d.ellipse((170, 110, 530, 470), fill=YEL, outline=NAVY, width=14)
        d.polygon([(255, 430), (445, 430), (420, 540), (280, 540)], fill=YEL, outline=NAVY)
        d.line([(280, 440), (300, 360), (350, 400), (400, 360), (420, 440)], fill=COR, width=12, joint='curve')
        for y in (550, 595, 640):
            d.rounded_rectangle((270, y, 430, y + 36), 14, fill=(160, 165, 180), outline=NAVY, width=8)
        d.rounded_rectangle((310, 680, 390, 715), 12, fill=NAVY)
        _bulb['im'] = im
    rays = Image.new('RGBA', (900, 900), (0, 0, 0, 0)); dr = ImageDraw.Draw(rays)
    for k in range(12):
        ang = k * math.pi / 6 + t * 0.6
        r0, r1 = 300, 380 + 30 * math.sin(t * 6 + k)
        dr.line([(450 + r0 * math.cos(ang), 380 + r0 * math.sin(ang)), (450 + r1 * math.cos(ang), 380 + r1 * math.sin(ang))], fill=YEL + (255,), width=18)
    paste_center(ov, rays, cx, cy + 70, sc)
    paste_center(ov, _bulb['im'], cx, cy + 80, sc, math.sin(t * 3) * 3)

def gear_card(size):
    if ('g', size) in _bulb: return _bulb[('g', size)]
    pad = 16; tot = size + pad * 2
    c = Image.new('RGBA', (tot + 40, tot + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((24, 30, 24 + tot, 30 + tot), 46, fill=(30, 35, 64, 90))
    d.rounded_rectangle((20, 20, 20 + tot, 20 + tot), 46, fill=WHITE)
    d.rounded_rectangle((20 + pad, 20 + pad, 20 + pad + size, 20 + pad + size), 32, fill=(255, 240, 220))
    cx = cy = 20 + pad + size / 2; R = size * 0.30
    for k in range(8):
        ang = k * math.pi / 4
        x, y = cx + R * 1.12 * math.cos(ang), cy + R * 1.12 * math.sin(ang)
        d.regular_polygon((x, y, size * 0.075), 4, rotation=math.degrees(ang) + 45, fill=COR)
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=COR)
    d.ellipse((cx - R * 0.42, cy - R * 0.42, cx + R * 0.42, cy + R * 0.42), fill=(255, 240, 220))
    _bulb[('g', size)] = c
    return c

EX = [(20.75, 22.65, 'soporte_logo', 'un soporte a TU MEDIDA', TURQ, WHITE),
      (22.65, 23.85, 'letraA', 'una figura ÚNICA', YEL, NAVY),
      (23.85, 25.35, 'lampara', 'el regalo que IMAGINASTE', COR, WHITE),
      (25.35, 27.2, 'gear', '…o ese REPUESTO', NAVY, WHITE)]

def graphics(ov, t):
    # 1. adivinanza
    M.mystery(ov, t, 0.3, 16.85, 540, 980)
    if 0.3 <= t < 12.6:
        a = 1 - fade(t, 12.3, 12.6)
        pill_text(ov, 'ADIVINA,', F_T2, 540, 220, WHITE, NAVY, pop(t, 0.35) * a * (1 - fade(t, 2.4, 2.6)), -3)
        pill_text(ov, 'ADIVINANZA…', F_T1, 540, 360, NAVY, YEL, pop(t, 1.2) * a * (1 - fade(t, 2.4, 2.6)), 3)
        clues = [(2.7, 'PISTA 1 · No está en ninguna tienda', TURQ), (4.8, 'PISTA 2 · Nadie la ha fabricado nunca', COR),
                 (6.85, 'PISTA 3 · Solo existe en tu cabeza', NAVY)]
        for k, (t0, txt, bg) in enumerate(clues):
            if t >= t0:
                pill_text(ov, txt, F_CHIP, 540, 230 + k * 135, WHITE, bg, pop(t, t0) * a, (-2, 2, -1)[k])
    if 10.2 <= t < 12.6:
        pill_text(ov, 'ES ÚNICA… ¡COMO TÚ!', F_T3, 400, 1395, NAVY, YEL, pop(t, 10.2) * (1 - fade(t, 12.3, 12.6)), -3)
    title(ov, t, 12.9, [('¡SOY FLIPA!', F_T1, WHITE, COR, -3)], 330, 13.9)
    if 13.95 <= t < 14.9:
        pill_text(ov, '¿LA TIENES?', F_T1, 540, 330, NAVY, YEL, pop(t, 13.95) * (1 - fade(t, 14.65, 14.9)), 3)
    for t0, t1, n in [(14.92, 15.65, '3'), (15.65, 16.3, '2'), (16.3, 16.85, '1')]:
        if t0 <= t < t1:
            pill_text(ov, n, font(240), 540, 380, WHITE, COR, pop(t, t0, 0.35), 0, padx=70)
    # 2. revelación: la idea
    bulb(ov, t, 16.85, 20.4, 540, 900)
    if 16.9 <= t < 20.6:
        a = 1 - fade(t, 20.3, 20.6)
        pill_text(ov, '¡TU PIEZA', F_T1, 470, 300, WHITE, COR, pop(t, 16.9) * a, -3)
        pill_text(ov, 'ESPECIAL!', F_T1, 470, 450, NAVY, YEL, pop(t, 17.3) * a, 3)
        pill_text(ov, 'la que no encuentras en ningún sitio', F_CHIP, 540, 1395, WHITE, NAVY, pop(t, 18.3) * a, -2)
    # 3. ejemplos reales
    for k, (t0, t1, name, lab, bg, fg) in enumerate(EX):
        if t0 <= t < t1:
            o = 1 - fade(t, t1 - 0.15, t1) if k == len(EX) - 1 else 1
            im = gear_card(560) if name == 'gear' else C.card(name, 600)
            paste_center(ov, im, 540, 900 + math.sin(t * 2) * 6, pop(t, t0, 0.4) * o, (-3, 3, -2, 2)[k])
            pill_text(ov, lab, F_T2 if len(lab) < 18 else F_T3, 540, 1395, fg, bg, pop(t, t0 + 0.05, 0.4) * o, (2, -2, 3, -3)[k])
    # 4. cómo se hace
    if 27.2 <= t < 32.7:
        a = 1 - fade(t, 32.4, 32.7)
        for i, (t0, txt, bg, fg) in enumerate([(27.95, 'FOTO', TURQ, WHITE), (28.5, 'DIBUJO', YEL, NAVY), (29.35, 'IDEA', COR, WHITE)]):
            pill_text(ov, txt, F_T2, 200 + i * 330, 440, fg, bg, pop(t, t0) * a, (-4, 3, -3)[i])
        pill_text(ov, 'DISEÑO 3D', F_T1, 540, 620, WHITE, NAVY, pop(t, 29.95) * a, 2)
    C.printer_anim(ov, t, 30.0, 32.6, 540, 1330)
    stamp(ov, t, 31.5, 32.6, '¡REAL!', 540, 860, -8)
    # 5. llamada a la acción
    if 32.8 <= t < 36.95:
        a = 1 - fade(t, 36.65, 36.95)
        pill_text(ov, 'PIDE TU PRESUPUESTO', F_T2, 540, 860, WHITE, COR, pop(t, 32.85) * a, -3)
        pill_text(ov, 'sin compromiso', F_T3, 540, 990, NAVY, YEL, pop(t, 33.9) * a, 2)
        pill_text(ov, 'flipa3d.com', F_T2, 540, 1120, NAVY, WHITE, pop(t, 34.7) * a, -2)
        pill_text(ov, 'WhatsApp +34 625 095 555', F_T3, 540, 1250, WHITE, TURQ, pop(t, 36.0) * a, 2)
    title(ov, t, 37.0, [('DISEÑAMOS', F_T1, NAVY, YEL, -3), ('LO QUE', F_T2, WHITE, NAVY, 2), ('TE FLIPA', F_BIG, WHITE, COR, -2)], 520, 39.8)
    if 39.9 <= t < 41.4:
        a = 1 - fade(t, 41.1, 41.4)
        pill_text(ov, 'Síguenos', F_T2, 300, 960, NAVY, YEL, pop(t, 39.9) * a, -4)
        pill_text(ov, 'Compártelo', F_T2, 780, 1090, WHITE, TURQ, pop(t, 40.4) * a, 4)

def frame(t):
    img = background(t)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    graphics(ov, t)
    M.render_cube(ov, t)
    small_logo(ov, fade(t, 12.8, 13.2) * (1 - fade(t, 41.1, 41.5)))
    if t >= 41.3:
        sc = pop(t, 41.3)
        im = Image.new('RGBA', (900, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        im.alpha_composite(draw_cube(230), (335, 0))
        d.text((450, 380), 'flipa', font=F_BIG, fill=NAVY, anchor='rm')
        d.text((462, 380), '3D', font=F_BIG, fill=COR, anchor='lm')
        d.text((450, 480), 'Diseñamos lo que te flipa', font=F_T3, fill=COR2, anchor='mm')
        paste_center(ov, im, 540, 760, sc)
    C.captions(ov, t)
    img.alpha_composite(ov)
    return img.convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1]
    if out == 'prev':
        for tt in [float(x) for x in sys.argv[2].split(',')]:
            frame(tt).save(BASE + f'pprev_{tt:05.1f}.jpg', quality=85)
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out],
                         stdin=subprocess.PIPE)
    for n in range(int(TOTAL * FPS)):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
