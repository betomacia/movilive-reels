"""Flipa3D — reel maceta con cara v1 (1080x1920, 30 fps).
Reutiliza utilidades del reel del comedero. Voz: words_maceta_v1.json (+VOFF).
Uso: python3 flipa_maceta_v1.py salida.mp4 | prev 1,5,9
"""
import json, math, subprocess, sys
from PIL import Image, ImageDraw, ImageOps
import flipa_comedero_v1 as C
from flipa_comedero_v1 import (W, H, FPS, CREAM, YEL, COR, COR2, NAVY, TURQ, WHITE, font, clamp, ease, fade,
                               elastic, pop, back_out, paste_center, draw_cube, background, pill_text, title,
                               stamp, swatches, F_T1, F_T2, F_T3, F_CHIP, F_BIG, F_SM, small_logo)

BASE = C.BASE
VOFF = 0.3
TOTAL = 31.0
GREEN = (60, 170, 90)
GREY = (150, 155, 165)

WRAW = json.load(open(BASE + 'words_maceta_v1.json'))
WORDS = [[w['text'], w['start'] + VOFF, w['end'] + VOFF] for w in WRAW if not w['text'].startswith('[') and not w['text'].endswith(']')]
C.WORDS = WORDS
C.CH = C.chunks(WORDS)

# ---------- cubo ----------
KEYS = [
    (0.00, 540, 1060, 0, 0), (0.45, 540, 1060, 380, 0), (3.7, 540, 1060, 380, 0),
    (4.1, 900, 250, 170, 8), (21.4, 900, 250, 170, 8),
    (21.8, 540, 560, 260, 0), (24.8, 540, 560, 260, 0),
    (25.2, 900, 250, 170, 8), (28.9, 900, 250, 170, 8),
    (29.4, 540, -400, 280, 0), (31.0, 540, -400, 280, 0),
]
def cube_state(t):
    for i in range(len(KEYS) - 1):
        a, b = KEYS[i], KEYS[i + 1]
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0])
            if (a[1], a[2]) != (b[1], b[2]):
                ue = ease(u)
                x = a[1] + (b[1] - a[1]) * ue
                y = a[2] + (b[2] - a[2]) * ue - math.sin(math.pi * u) * 260
                s = a[3] + (b[3] - a[3]) * ue
                r = a[4] + (b[4] - a[4]) * ue + math.sin(math.pi * u) * 20
                return x, y, s, r, 'air', u
            s = a[3] + (b[3] - a[3]) * (elastic(u * (b[0] - a[0]) / 0.45) if a[3] == 0 else 1)
            return a[1], a[2], s, a[4], 'ground', u
    return KEYS[-1][1], KEYS[-1][2], KEYS[-1][3], 0, 'ground', 1

def talking(t):
    return any(s - 0.02 <= t <= e + 0.02 for _, s, e in WORDS)

def render_cube(ov, t):
    x, y, s, r, mode, u = cube_state(t)
    if s < 5: return
    sx = sy = 1.0
    if mode == 'ground':
        ph = (t * 1.6) % 1.0
        y -= math.sin(ph * math.pi) ** 2 * s * 0.18
        if ph < 0.12 or ph > 0.92:
            sq = 1 - abs(((ph + 0.08) % 1.0) - 0.1) / 0.1
            sx, sy = 1 + 0.12 * sq, 1 - 0.12 * sq
    else:
        sx, sy = 1 - 0.08 * math.sin(math.pi * u), 1 + 0.12 * math.sin(math.pi * u)
    mouth = (0.45 + 0.55 * abs(math.sin(t * 2 * math.pi * 4.2))) if talking(t) else 0.0
    if 5.6 < t < 6.3:  # risita
        mouth = 0.5 + 0.5 * abs(math.sin(t * 2 * math.pi * 6))
    wink = (t % 3.7) < 0.35
    blink = (t % 4.9) > 4.75
    look = math.sin(t * 0.9) * 0.6
    if t < 2.6: look = -1.0 if (t % 1.2) < 0.6 else 1.0  # psst: mira a los lados
    im = draw_cube(int(s), mouth, wink, look, blink and not wink)
    im = im.resize((max(2, int(im.width * sx)), max(2, int(im.height * sy))), Image.BILINEAR)
    if mode == 'ground' and y > 0:
        sh = Image.new('RGBA', (int(s * 1.0), int(s * 0.22)), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse((0, 0, sh.width - 1, sh.height - 1), fill=(30, 35, 64, 50))
        ov.alpha_composite(sh, (int(x - sh.width / 2), int(y + s * 0.55)))
    paste_center(ov, im, x, y, 1.0, r)

# ---------- foto ----------
PHOTO = ImageOps.exif_transpose(Image.open(C.FOT + ' (7).jpeg')).convert('RGB')
CW, CHh = 640, 1138
FULL = (0, 0, 900, 1600); FACE = (250, 470, 690, 1252)
def lerpbox(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(4))
def photo_card(ov, box, cx, cy, sc=1.0, rot=0.0):
    if sc <= 0.02: return
    im = PHOTO.crop(tuple(int(v) for v in box)).resize((CW, CHh), Image.BILINEAR)
    pad = 16; c = Image.new('RGBA', (CW + pad * 2 + 40, CHh + pad * 2 + 40), (0, 0, 0, 0))
    ImageDraw.Draw(c).rounded_rectangle((26, 32, 26 + CW + pad * 2, 32 + CHh + pad * 2), 50, fill=(30, 35, 64, 70))
    ImageDraw.Draw(c).rounded_rectangle((20, 20, 20 + CW + pad * 2, 20 + CHh + pad * 2), 50, fill=WHITE)
    m = Image.new('L', (CW, CHh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, CW - 1, CHh - 1), 36, fill=255)
    c.paste(im, (20 + pad, 20 + pad), m)
    paste_center(ov, c, cx, cy, sc, rot)

# ---------- macetas dibujadas ----------
_pot_cache = {}
def pot(size, col, face='smile', sad=False, plant=True):
    key = (size, col, face, sad, plant)
    if key in _pot_cache: return _pot_cache[key]
    S = 2; k = size * S / 200.0
    im = Image.new('RGBA', (int(220 * k), int(260 * k)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    P = lambda x, y: (x * k, y * k)
    if plant:
        if sad:
            for (x0, x1) in [(80, 40), (110, 120), (140, 185)]:
                d.line([P(x0, 110), P((x0 + x1) / 2, 60), P(x1, 100)], fill=(150, 120, 70), width=int(7 * k), joint='curve')
        else:
            for (cx, cy, rx, ry) in [(70, 60, 34, 22), (110, 40, 30, 26), (150, 62, 34, 22), (90, 85, 30, 18), (135, 88, 30, 18)]:
                d.ellipse((P(cx - rx, cy - ry), P(cx + rx, cy + ry)), fill=GREEN, outline=(40, 120, 60), width=int(3 * k))
    body = col if not sad else GREY
    dark = tuple(max(0, c - 40) for c in body)
    d.rounded_rectangle((P(30, 100), P(190, 250)), int(40 * k), fill=body, outline=dark, width=int(4 * k))
    d.rounded_rectangle((P(22, 92), P(198, 124)), int(14 * k), fill=dark)
    # cara
    ey = 160
    if face == 'glasses':
        for ex in (85, 135):
            d.ellipse((P(ex - 16, ey - 16), P(ex + 16, ey + 16)), outline=NAVY, width=int(5 * k))
            d.ellipse((P(ex - 5, ey - 5), P(ex + 5, ey + 5)), fill=NAVY)
        d.line([P(101, ey), P(119, ey)], fill=NAVY, width=int(5 * k))
    elif face == 'wink':
        d.ellipse((P(80, ey - 7), P(94, ey + 7)), fill=NAVY)
        d.line([P(126, ey + 2), P(144, ey - 2)], fill=NAVY, width=int(6 * k))
    else:
        for ex in (87, 133):
            d.ellipse((P(ex - 7, ey - 7), P(ex + 7, ey + 7)), fill=NAVY)
    if sad:
        d.arc((P(85, 200), P(135, 232)), 200, 340, fill=NAVY, width=int(6 * k))
    else:
        d.arc((P(80, 175), P(140, 215)), 20, 160, fill=NAVY, width=int(6 * k))
        if face != 'glasses':
            d.ellipse((P(60, 180), P(76, 192)), fill=(255, 140, 150, 160)); d.ellipse((P(144, 180), P(160, 192)), fill=(255, 140, 150, 160))
    im = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    _pot_cache[key] = im
    return im

def sad_pot(ov, t, t0, t1, cx, cy):
    if t < t0 or t > t1 + 0.3: return
    a = 1 - fade(t, t1, t1 + 0.3); sc = pop(t, t0) * a
    paste_center(ov, pot(360, GREY, 'smile', sad=True), cx, cy, sc, math.sin(t * 5) * 3)
    if t >= t0 + 0.9:  # tachón
        p = clamp((t - t0 - 0.9) / 0.25)
        d = ImageDraw.Draw(ov); r = 200
        d.line((cx - r, cy - r, cx - r + 2 * r * p, cy - r + 2 * r * p), fill=COR + (int(255 * a),), width=30)
        if p >= 1:
            p2 = clamp((t - t0 - 1.15) / 0.25)
            d.line((cx + r, cy - r, cx + r - 2 * r * p2, cy - r + 2 * r * p2), fill=COR + (int(255 * a),), width=30)

FACES = [('smile', COR), ('glasses', YEL), ('wink', TURQ)]
def faces_row(ov, t, t0, t1, y):
    if t < t0 or t > t1 + 0.3: return
    a = 1 - fade(t, t1, t1 + 0.3)
    for i, (fc, col) in enumerate(FACES):
        sc = pop(t, t0 + i * 0.15) * a
        paste_center(ov, pot(230, col, fc), 200 + i * 340, y + math.sin((t - t0) * 3 + i) * 8, sc)

def sizes_row(ov, t, t0, t1, y):
    if t < t0 or t > t1 + 0.3: return
    a = 1 - fade(t, t1, t1 + 0.3)
    for i, (sz, x) in enumerate([(150, 220), (240, 490), (340, 800)]):
        sc = pop(t, t0 + i * 0.18) * a
        im = pot(sz, YEL, 'glasses')
        paste_center(ov, im, x, y - im.height / 2, sc)
    pill_text(ov, 'S · M · L', F_CHIP, 540, y + 70, NAVY, WHITE, pop(t, t0 + 0.6) * a)

# ---------- gráficos ----------
def graphics(ov, t):
    # gancho
    title(ov, t, 0.3, [('PSST…', F_T1, NAVY, YEL, -4)], 300, 1.0)
    title(ov, t, 0.95, [('¿TU PLANTA', F_T2, WHITE, NAVY, 3), ('ESTÁ ABURRIDA?', F_T2, WHITE, COR, -2)], 330, 2.65)
    title(ov, t, 2.75, [('¡SOY FLIPA!', F_T1, WHITE, COR, -3)], 330, 3.8)
    sad_pot(ov, t, 4.0, 5.9, 540, 1000)
    if 4.3 <= t < 6.0:
        pill_text(ov, '¡NADA DE MACETAS SOSAS!', F_T3, 540, 560, WHITE, COR, pop(t, 4.3) * (1 - fade(t, 5.7, 6.0)), -2)
    # la maceta real
    if 6.2 <= t < 17.2:
        o = 1 - fade(t, 16.9, 17.2)
        if t < 7.3: box = FULL
        elif t < 9.2: box = lerpbox(FULL, FACE, ease((t - 7.3) / 0.9))
        else: box = lerpbox(FACE, FULL, ease((t - 9.2) / 0.7))
        cx, cy, sc = 540, 900, 1.0
        if t >= 9.6:
            u = ease((t - 9.6) / 0.5); sc = 1 - 0.5 * u; cx = 540 - 270 * u; cy = 900 - 280 * u
        photo_card(ov, box, cx, cy, pop(t, 6.2, 0.5) * sc * o, -2 * (t >= 9.6))
    if 6.4 <= t < 7.4:
        pill_text(ov, '¡MIRA ESTA!', F_T2, 540, 1330, NAVY, YEL, pop(t, 6.4) * (1 - fade(t, 7.1, 7.4)), -3)
    stamp(ov, t, 7.8, 9.3, '¡ACTITUD!', 540, 1300, -8)
    # verde + sonrisa
    if 9.7 <= t < 12.9:
        a = 1 - fade(t, 12.6, 12.9)
        pill_text(ov, 'TÚ PONES', F_T3, 800, 420, NAVY, WHITE, pop(t, 9.7) * a, 4)
        pill_text(ov, 'EL VERDE', F_T2, 800, 545, WHITE, GREEN, pop(t, 10.4) * a, -3)
        pill_text(ov, 'NOSOTROS…', F_T3, 540, 860, NAVY, YEL, pop(t, 11.1) * a, 2)
        pill_text(ov, '¡LA SONRISA!', F_T1, 540, 1010, WHITE, COR, pop(t, 11.95) * a, -2)
    # tú decides
    if 12.9 <= t < 17.2:
        a = 1 - fade(t, 16.9, 17.2)
        pill_text(ov, 'TÚ DECIDES', F_T2, 800, 470, WHITE, NAVY, pop(t, 12.95) * a, 3)
        lab = 'el color' if t < 14.6 else ('la cara' if t < 15.9 else '¡el tamaño!')
        pill_text(ov, lab, F_T3, 800, 610, NAVY, YEL, pop(t, 14.05 if t < 14.6 else (14.6 if t < 15.9 else 15.9)) * a, -3)
    swatches(ov, t, 13.0, 14.55, 1000)
    faces_row(ov, t, 14.6, 15.85, 1080)
    sizes_row(ov, t, 15.95, 16.95, 1260)
    # para dónde
    if 17.3 <= t < 21.5:
        a = 1 - fade(t, 21.2, 21.5)
        pill_text(ov, 'Para tu salón', F_T2, 420, 520, WHITE, TURQ, pop(t, 17.45) * a, -3)
        pill_text(ov, 'tu escritorio', F_T2, 640, 680, NAVY, YEL, pop(t, 18.1) * a, 3)
        pill_text(ov, '…o para regalar', F_T2, 540, 860, WHITE, COR, pop(t, 19.1) * a, -2)
        paste_center(ov, pot(300, COR, 'wink'), 540, 1170 + math.sin(t * 3) * 8, pop(t, 19.3) * a)
    if 20.1 <= t < 21.5:
        pill_text(ov, '(a quien nunca riega)', F_CHIP, 540, 1390, NAVY, WHITE, pop(t, 20.1) * (1 - fade(t, 21.2, 21.5)), 2)
    # llamada a la acción
    if 21.5 <= t < 25.0:
        a = 1 - fade(t, 24.7, 25.0)
        pill_text(ov, '¡PÍDELA YA!', F_T1, 540, 880, WHITE, COR, pop(t, 21.55) * a, -3)
        pill_text(ov, 'flipa3d.com', F_T2, 540, 1040, NAVY, YEL, pop(t, 22.0) * a, 2)
        pill_text(ov, 'WhatsApp +34 625 095 555', F_T3, 540, 1180, WHITE, TURQ, pop(t, 23.4) * a, -2)
    title(ov, t, 25.0, [('DISEÑAMOS', F_T1, NAVY, YEL, -3), ('LO QUE', F_T2, WHITE, NAVY, 2), ('TE FLIPA', F_BIG, WHITE, COR, -2)], 520, 27.6)
    if 27.7 <= t < 29.3:
        a = 1 - fade(t, 29.0, 29.3)
        pill_text(ov, 'Síguenos', F_T2, 300, 960, NAVY, YEL, pop(t, 27.7) * a, -4)
        pill_text(ov, 'Compártelo', F_T2, 780, 1090, WHITE, TURQ, pop(t, 28.2) * a, 4)

def frame(t):
    img = background(t)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    graphics(ov, t)
    render_cube(ov, t)
    small_logo(ov, fade(t, 4.0, 4.4) * (1 - fade(t, 29.1, 29.5)))
    if t >= 29.3:
        sc = pop(t, 29.3)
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
            frame(tt).save(BASE + f'mprev_{tt:05.1f}.jpg', quality=85)
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out],
                         stdin=subprocess.PIPE)
    for n in range(int(TOTAL * FPS)):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
