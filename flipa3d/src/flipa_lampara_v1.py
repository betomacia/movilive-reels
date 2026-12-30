"""Flipa3D — reel lámpara litofanía (adivinanza) v1 (1080x1920, 30 fps).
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
TOTAL = 37.6
GREY = (150, 155, 165)

WRAW = json.load(open(BASE + 'words_lampara_v1.json'))
WORDS = [[w['text'], w['start'] + VOFF, w['end'] + VOFF] for w in WRAW if not (w['text'].startswith('[') and w['text'].endswith(']'))]
C.WORDS = WORDS
C.CH = C.chunks(WORDS)
M.WORDS = WORDS

M.KEYS[:] = [
    (0.00, 860, 1300, 0, 8), (0.45, 860, 1300, 280, 8), (17.4, 860, 1300, 280, 8),
    (17.8, 900, 250, 170, 8), (28.3, 900, 250, 170, 8),
    (28.6, 540, 560, 260, 0), (31.6, 540, 560, 260, 0),
    (31.9, 900, 250, 170, 8), (35.8, 900, 250, 170, 8),
    (36.3, 540, -400, 280, 0), (37.6, 540, -400, 280, 0),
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
LAMP = C.PH['lampara']  # 836x843 recortada
LFULL = (0, 0, 836, 843); LPEOPLE = (230, 240, 620, 633)
_glow = None
def glow(ov, cx, cy, a):
    global _glow
    if _glow is None:
        g = Image.new('RGBA', (1100, 1100), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse((150, 150, 950, 950), fill=(255, 200, 110, 200))
        _glow = g.filter(ImageFilter.GaussianBlur(110))
    paste_center(ov, _glow, cx, cy, 1.0, 0, a)

def lamp_card(ov, box, size, cx, cy, sc, rot=0.0):
    if sc <= 0.02: return
    w = box[2] - box[0]; h = box[3] - box[1]
    im = LAMP.crop(tuple(int(v) for v in box)).resize((size, int(size * h / w)), Image.BILINEAR)
    pad = 16; c = Image.new('RGBA', (im.width + pad * 2 + 40, im.height + pad * 2 + 40), (0, 0, 0, 0))
    ImageDraw.Draw(c).rounded_rectangle((26, 32, 26 + im.width + pad * 2, 32 + im.height + pad * 2), 46, fill=(30, 35, 64, 90))
    ImageDraw.Draw(c).rounded_rectangle((20, 20, 20 + im.width + pad * 2, 20 + im.height + pad * 2), 46, fill=WHITE)
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 32, fill=255)
    c.paste(im, (20 + pad, 20 + pad), m)
    paste_center(ov, c, cx, cy, sc, rot)

def darkness(t):
    if t < 14.4: return 0.0
    if t < 17.7: return 0.82 * ease((t - 14.4) / 0.8)
    return 0.82 * (1 - ease((t - 17.7) / 1.4))

def graphics(ov, t):
    # 1. adivinanza
    M.mystery(ov, t, 0.3, 17.75, 540, 980)
    if 0.3 <= t < 12.3:
        a = 1 - fade(t, 12.0, 12.3)
        pill_text(ov, 'ADIVINA,', F_T2, 540, 220, WHITE, NAVY, pop(t, 0.35) * a * (1 - fade(t, 2.3, 2.5)), -3)
        pill_text(ov, 'ADIVINANZA…', F_T1, 540, 360, NAVY, YEL, pop(t, 1.2) * a * (1 - fade(t, 2.3, 2.5)), 3)
        clues = [(2.6, 'PISTA 1 · De día es blanca y no dice nada', TURQ), (5.35, 'PISTA 2 · De noche, tu mejor recuerdo', COR)]
        for k, (t0, txt, bg) in enumerate(clues):
            if t >= t0:
                pill_text(ov, txt, F_CHIP, 540, 250 + k * 140, WHITE, bg, pop(t, t0) * a, (-2, 2)[k])
    if 9.4 <= t < 12.3:
        a = 1 - fade(t, 12.0, 12.3)
        if a > 0.02:
            crossed(ov, t, 10.45, 'TELE', 200, 1395, -4)
            crossed(ov, t, 11.3, 'ÁLBUM', 520, 1395, 4)
    title(ov, t, 12.45, [('¡SOY FLIPA!', F_T1, WHITE, COR, -3)], 330, 13.3)
    if 13.35 <= t < 14.4:
        pill_text(ov, '¿LO TIENES?', F_T1, 540, 330, NAVY, YEL, pop(t, 13.35) * (1 - fade(t, 14.1, 14.4)), 3)
    # 2. apaga la luz
    dk = darkness(t)
    if dk > 0.01:
        ov.alpha_composite(Image.new('RGBA', (W, H), (12, 14, 30, int(255 * dk))))
    if 14.45 <= t < 15.4:
        pill_text(ov, 'APAGA LA LUZ…', F_T1, 540, 360, YEL, None, pop(t, 14.45) * (1 - fade(t, 15.2, 15.4)), -2)
    for t0, t1, n in [(15.5, 16.4, '3'), (16.4, 17.0, '2'), (17.0, 17.7, '1')]:
        if t0 <= t < t1:
            pill_text(ov, n, font(260), 540, 400, NAVY, YEL, pop(t, t0, 0.35), 0, padx=70)
    # 3. revelación
    if 17.75 <= t < 26.4:
        a = 1 - fade(t, 26.1, 26.4)
        fl = min(1.0, (t - 17.75) / 0.25)
        glow(ov, 540, 920, min(1.0, (t - 17.75) / 0.6) * a * (0.85 + 0.15 * math.sin(t * 3)))
        if t < 24.2: box = LFULL
        elif t < 25.6: box = M.lerpbox(LFULL, LPEOPLE, ease((t - 24.2) / 0.9))
        else: box = M.lerpbox(LPEOPLE, LFULL, ease((t - 25.6) / 0.6))
        lamp_card(ov, box, 720, 540, 920 + math.sin(t * 2) * 6, max(0.03, fl) * a, -2)
    if 17.8 <= t < 20.0:
        a = 1 - fade(t, 19.7, 20.0)
        pill_text(ov, '¡UNA LÁMPARA', F_T1, 470, 300, WHITE, COR, pop(t, 17.8) * a, -3)
        pill_text(ov, 'con tu foto dentro!', F_T3, 470, 440, NAVY, YEL, pop(t, 18.8) * a, 3)
    for t0, t1, txt, bg, fg in [(20.1, 20.95, 'tu FAMILIA', TURQ, WHITE), (20.95, 21.9, 'tu MASCOTA', YEL, NAVY), (21.9, 22.7, 'ese VIAJE…', COR, WHITE)]:
        if t0 <= t < t1:
            pill_text(ov, txt, F_T1, 540, 1400, fg, bg, pop(t, t0, 0.35), (-3, 3, -2)[int(t0 * 10) % 3])
    if 22.7 <= t < 24.2:
        a = 1 - fade(t, 23.9, 24.2)
        pill_text(ov, 'IMPRESA', F_T3, 470, 300, NAVY, WHITE, pop(t, 22.7) * a, 3)
        pill_text(ov, 'EN 3D', F_T1, 470, 430, WHITE, COR, pop(t, 23.1) * a, -3)
    if 24.2 <= t < 26.4:
        a = 1 - fade(t, 26.1, 26.4)
        pill_text(ov, 'enciéndela…', F_T3, 470, 300, NAVY, YEL, pop(t, 24.2) * a, -2)
        pill_text(ov, '¡Y APARECE TU RECUERDO!', F_T2, 540, 1400, WHITE, COR, pop(t, 25.1) * a, 2)
    title(ov, t, 26.5, [('UN REGALO', F_T1, WHITE, NAVY, -3), ('QUE NADIE', F_T2, NAVY, YEL, 2), ('OLVIDA', F_BIG, WHITE, COR, -2)], 620, 28.3)
    # 4. llamada a la acción
    if 28.4 <= t < 31.7:
        a = 1 - fade(t, 31.4, 31.7)
        pill_text(ov, '¡PÍDELA YA!', F_T1, 540, 880, WHITE, COR, pop(t, 28.45) * a, -3)
        pill_text(ov, 'flipa3d.com', F_T2, 540, 1040, NAVY, YEL, pop(t, 29.0) * a, 2)
        pill_text(ov, 'WhatsApp +34 625 095 555', F_T3, 540, 1180, WHITE, TURQ, pop(t, 30.3) * a, -2)
    title(ov, t, 31.75, [('DISEÑAMOS', F_T1, NAVY, YEL, -3), ('LO QUE', F_T2, WHITE, NAVY, 2), ('TE FLIPA', F_BIG, WHITE, COR, -2)], 520, 34.6)
    if 34.7 <= t < 36.2:
        a = 1 - fade(t, 35.9, 36.2)
        pill_text(ov, 'Síguenos', F_T2, 300, 960, NAVY, YEL, pop(t, 34.7) * a, -4)
        pill_text(ov, 'Compártelo', F_T2, 780, 1090, WHITE, TURQ, pop(t, 35.2) * a, 4)

def frame(t):
    img = background(t)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    graphics(ov, t)
    M.render_cube(ov, t)
    small_logo(ov, fade(t, 12.4, 12.8) * (1 - fade(t, 35.9, 36.3)) * (1 - darkness(t)))
    if t >= 36.1:
        sc = pop(t, 36.1)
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
            frame(tt).save(BASE + f'lprev2_{tt:05.1f}.jpg', quality=85)
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out],
                         stdin=subprocess.PIPE)
    for n in range(int(TOTAL * FPS)):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
