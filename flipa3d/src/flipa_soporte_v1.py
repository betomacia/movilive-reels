"""Flipa3D — reel soporte para móvil (formato adivinanza) v1 (1080x1920, 30 fps).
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
TOTAL = 40.4
GREY = (150, 155, 165)

WRAW = json.load(open(BASE + 'words_soporte_v1.json'))
WORDS = [[w['text'], w['start'] + VOFF, w['end'] + VOFF] for w in WRAW if not (w['text'].startswith('[') and w['text'].endswith(']'))]
C.WORDS = WORDS
C.CH = C.chunks(WORDS)
M.WORDS = WORDS

M.KEYS[:] = [
    (0.00, 860, 1300, 0, 8), (0.45, 860, 1300, 280, 8), (16.0, 860, 1300, 280, 8),
    (16.4, 900, 250, 170, 8), (30.6, 900, 250, 170, 8),
    (31.0, 540, 560, 260, 0), (34.1, 540, 560, 260, 0),
    (34.5, 900, 250, 170, 8), (38.3, 900, 250, 170, 8),
    (38.8, 540, -400, 280, 0), (40.4, 540, -400, 280, 0),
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

def graphics(ov, t):
    # 1. la adivinanza
    M.mystery(ov, t, 0.3, 16.45, 540, 980)
    if 0.3 <= t < 12.3:
        a = 1 - fade(t, 12.0, 12.3)
        pill_text(ov, 'ADIVINA,', F_T2, 540, 220, WHITE, NAVY, pop(t, 0.35) * a * (1 - fade(t, 2.4, 2.6)), -3)
        pill_text(ov, 'ADIVINANZA…', F_T1, 540, 360, NAVY, YEL, pop(t, 1.25) * a * (1 - fade(t, 2.4, 2.6)), 3)
        clues = [(2.7, 'PISTA 1 · En tu mesa, cada día', TURQ), (5.05, 'PISTA 2 · Sostiene lo que más miras', COR),
                 (6.95, 'PISTA 3 · Un mensaje que nadie olvida', NAVY)]
        for k, (t0, s, bg) in enumerate(clues):
            if t >= t0:
                pill_text(ov, s, F_CHIP, 540, 230 + k * 135, WHITE, bg, pop(t, t0) * a, (-2, 2, -1)[k])
    if 9.6 <= t < 12.3:
        a = 1 - fade(t, 12.0, 12.3)
        if a > 0.02:
            crossed(ov, t, 10.6, 'TAZA', 250, 1395, -4)
            crossed(ov, t, 11.55, 'BOLI', 560, 1395, 4)
    # 2. Flipa y cuenta atrás
    title(ov, t, 12.45, [('¡SOY FLIPA!', F_T1, WHITE, COR, -3)], 330, 13.3)
    if 13.35 <= t < 14.25:
        pill_text(ov, '¿LO TIENES?', F_T1, 540, 330, NAVY, YEL, pop(t, 13.35) * (1 - fade(t, 14.0, 14.25)), 3)
    for t0, n in [(14.26, '3'), (15.1, '2'), (15.7, '1')]:
        t1 = {'3': 15.05, '2': 15.65, '1': 16.35}[n]
        if t0 <= t < t1:
            pill_text(ov, n, font(240), 540, 380, WHITE, COR, pop(t, t0, 0.35), 0, padx=70)
    # 3. revelación
    if 16.45 <= t < 21.3:
        a = 1 - fade(t, 21.0, 21.3)
        fl = min(1.0, (t - 16.45) / 0.25)
        paste_center(ov, C.card('soporte_logo', 680), 540, 930 + math.sin(t * 2) * 6, max(0.03, fl) * a, -2)
    if 16.5 <= t < 18.3:
        a = 1 - fade(t, 18.0, 18.3)
        pill_text(ov, '¡UN SOPORTE', F_T1, 470, 320, WHITE, COR, pop(t, 16.5) * a, -3)
        pill_text(ov, 'PARA EL MÓVIL!', F_T2, 470, 460, NAVY, YEL, pop(t, 16.9) * a, 3)
    if 18.3 <= t < 21.3:
        a = 1 - fade(t, 21.0, 21.3)
        pill_text(ov, 'con el LOGO', F_T2, 470, 320, WHITE, NAVY, pop(t, 18.35) * a, -3)
        pill_text(ov, 'de tu empresa', F_T3, 470, 450, NAVY, YEL, pop(t, 18.7) * a, 2)
        if 19.6 <= t < 20.4:
            pill_text(ov, 'con TU NOMBRE', F_T2, 540, 1390, WHITE, TURQ, pop(t, 19.6) * (1 - fade(t, 20.25, 20.4)), 3)
        if t >= 20.4:
            pill_text(ov, '…o el de tu AMIGO', F_T2, 540, 1390, NAVY, YEL, pop(t, 20.4) * a, -3)
    # 4. frase
    if 21.3 <= t < 27.3:
        o = 1 - fade(t, 27.0, 27.3)
        if t < 22.2: box = FULL
        elif t < 24.4: box = M.lerpbox(FULL, FRASE, ease((t - 22.2) / 0.8))
        else: box = M.lerpbox(FRASE, FULL, ease((t - 24.4) / 0.6))
        cx, cy, sc = 540, 900, 1.0
        if t >= 24.6:
            u = ease((t - 24.6) / 0.5); sc = 1 - 0.5 * u; cx = 540 - 270 * u; cy = 900 - 280 * u
        tall_card(ov, P_FRASE, box, cx, cy, pop(t, 21.3, 0.5) * sc * o, -2 * (t >= 24.6))
    if 21.4 <= t < 23.3:
        a = 1 - fade(t, 23.0, 23.3)
        pill_text(ov, 'una frase de AMOR', F_T3, 540, 1300, WHITE, COR, pop(t, 21.45) * a, -3)
        pill_text(ov, 'de AMISTAD…', F_T3, 540, 1420, NAVY, YEL, pop(t, 22.45) * a, 2)
    if 23.3 <= t < 24.6:
        pill_text(ov, '¡O LO QUE TE FLIPE!', F_T1, 540, 1340, WHITE, COR, pop(t, 23.3) * (1 - fade(t, 24.3, 24.6)), -4)
    # 5. 3D y colores
    if 24.6 <= t < 27.3:
        a = 1 - fade(t, 27.0, 27.3)
        pill_text(ov, 'IMPRESO', F_T3, 800, 420, NAVY, WHITE, pop(t, 24.6) * a, 4)
        pill_text(ov, 'EN 3D', F_T2, 800, 545, WHITE, COR, pop(t, 25.0) * a, -3)
        pill_text(ov, 'en tus colores', F_CHIP, 800, 670, NAVY, YEL, pop(t, 26.0) * a, 2)
    swatches(ov, t, 25.75, 27.1, 1000)
    # 6. para quién
    if 27.3 <= t < 30.7:
        a = 1 - fade(t, 30.4, 30.7)
        paste_center(ov, C.card('soporte_logo', 420), 540, 1060, pop(t, 27.3) * a, 3)
        pill_text(ov, 'Para tu escritorio', F_T3, 400, 360, WHITE, TURQ, pop(t, 27.5) * a, -3)
        pill_text(ov, 'para regalar', F_T3, 680, 490, NAVY, YEL, pop(t, 28.3) * a, 3)
        pill_text(ov, '…o para tus CLIENTES', F_T3, 540, 620, WHITE, COR, pop(t, 29.35) * a, -2)
    # 7. llamada a la acción
    if 30.7 <= t < 34.2:
        a = 1 - fade(t, 33.9, 34.2)
        pill_text(ov, '¡PÍDELO YA!', F_T1, 540, 880, WHITE, COR, pop(t, 30.7) * a, -3)
        pill_text(ov, 'flipa3d.com', F_T2, 540, 1040, NAVY, YEL, pop(t, 31.3) * a, 2)
        pill_text(ov, 'WhatsApp +34 625 095 555', F_T3, 540, 1180, WHITE, TURQ, pop(t, 32.75) * a, -2)
    title(ov, t, 34.25, [('DISEÑAMOS', F_T1, NAVY, YEL, -3), ('LO QUE', F_T2, WHITE, NAVY, 2), ('TE FLIPA', F_BIG, WHITE, COR, -2)], 520, 37.0)
    if 37.1 <= t < 38.7:
        a = 1 - fade(t, 38.4, 38.7)
        pill_text(ov, 'Síguenos', F_T2, 300, 960, NAVY, YEL, pop(t, 37.1) * a, -4)
        pill_text(ov, 'Compártelo', F_T2, 780, 1090, WHITE, TURQ, pop(t, 37.6) * a, 4)

def frame(t):
    img = background(t)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    graphics(ov, t)
    M.render_cube(ov, t)
    small_logo(ov, fade(t, 12.4, 12.8) * (1 - fade(t, 38.5, 38.9)))
    if t >= 38.7:
        sc = pop(t, 38.7)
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
            frame(tt).save(BASE + f'sprev_{tt:05.1f}.jpg', quality=85)
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out],
                         stdin=subprocess.PIPE)
    for n in range(int(TOTAL * FPS)):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
