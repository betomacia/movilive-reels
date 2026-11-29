"""Reel 3 — Consejo #2: ¿Movistar, Vodafone u Orange? Las tres.
Mapa de España con antenas por compañía, punto de directo que viaja, cortes rápidos.
Reutiliza las primitivas de dibujo del reel 2 v4. Render SIN audio.
Uso: python3 reel3_v1.py salida.mp4 | python3 reel3_v1.py prev 1,5,9 | python3 reel3_v1.py portada ruta.jpg
"""
import json, math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from matplotlib.path import Path as MPath
import reel2_v4 as R
from reel2_v4 import (W, H, FPS, RED, WHITE, GRAY, GREEN, OP, SAFE_CX, font, ease, fade, pop,
                      text_c, text_scaled, chip, bars, cross, check, tower, bubble, mix, IMG, logo, LOGO_SMALL, LOGO_POS,
                      f_t1, f_t2, f_lab, f_mid, f_sm, f_chip)

TOTAL = 33.0
# fondo de circuitos del reel 1 (portada y cierre, misma estética)
_wp = Image.open('/mnt/user-data/uploads/470c569d-image.png').convert('RGB')
_bg = Image.new('RGB', (W, H), (7, 11, 22)); _side = 300
_L = _wp.crop((0, 0, 260, 1024)).resize((_side, H)); _R = _wp.crop((1276, 0, 1536, 1024)).resize((_side, H))
_g = Image.linear_gradient('L').rotate(90).resize((_side, H)).point(lambda v: int(v * 0.55))
_bg.paste(_L, (0, 0), _g.transpose(Image.FLIP_LEFT_RIGHT)); _bg.paste(_R, (W - _side, 0), _g)
IMG['circuit'] = np.asarray(_bg, np.float32)
BLUE, VRED, ORNG = OP[0][1], OP[1][1], OP[2][1]

# ---------- mapa de España (contorno simplificado, lon/lat) ----------
SPAIN = [(-9.3, 43.0), (-8.9, 43.4), (-8.0, 43.7), (-7.0, 43.55), (-5.8, 43.6), (-4.5, 43.4), (-3.5, 43.45), (-2.5, 43.35),
         (-1.8, 43.38), (-1.4, 43.05), (-0.7, 42.8), (0.7, 42.85), (1.5, 42.45), (3.2, 42.35), (3.1, 41.9), (2.2, 41.4),
         (1.0, 41.05), (0.9, 40.7), (0.0, 40.0), (-0.3, 39.5), (0.2, 38.8), (-0.5, 38.3), (-0.8, 37.6), (-1.7, 37.2),
         (-2.2, 36.75), (-3.5, 36.7), (-4.5, 36.6), (-5.3, 36.05), (-6.0, 36.2), (-6.4, 36.8), (-7.4, 37.2), (-7.5, 37.6),
         (-7.0, 38.1), (-7.3, 38.5), (-7.0, 39.0), (-7.5, 39.6), (-6.9, 40.2), (-6.85, 41.0), (-6.2, 41.6), (-6.6, 41.95),
         (-7.2, 41.9), (-8.1, 41.85), (-8.9, 41.9), (-8.8, 42.5)]
MX0, MY0, MW = 56, 540, 870
MH = MW * 8.0 / (13.0 * math.cos(math.radians(40)))
def proj(lon, lat): return (MX0 + (lon + 9.6) / 13.0 * MW, MY0 + (44.0 - lat) / 8.0 * MH)
POLY = [proj(*p) for p in SPAIN]
PATH = MPath(POLY)
MADRID = proj(-3.7, 40.4)
DEST = proj(0.6, 42.55)          # Pirineo
R_COV = 40

random.seed(7)
def rand_points(n, avoid=None, rmin=0):
    pts = []
    xs = [p[0] for p in POLY]; ys = [p[1] for p in POLY]
    while len(pts) < n:
        p = (random.uniform(min(xs), max(xs)), random.uniform(min(ys), max(ys)))
        if not PATH.contains_point(p): continue
        if avoid and math.dist(p, avoid) < rmin: continue
        pts.append(p)
    return pts
ANT = {'M': rand_points(17), 'V': rand_points(10, DEST, 150), 'O': rand_points(9, DEST, 150)}
ANT['O'].append((DEST[0] + 38, DEST[1] + 22))       # Orange llega al Pirineo
ANT['M'] = [p for p in ANT['M'] if math.dist(p, DEST) > 120]   # Movistar no llega a ese punto
COL = {'M': BLUE, 'V': VRED, 'O': ORNG}

def mini_tower(d, x, y, col, a, s=1.0):
    if a <= 0: return
    c = tuple(col) + (int(255 * a),)
    d.line((x, y - 22 * s, x - 9 * s, y), fill=c, width=3); d.line((x, y - 22 * s, x + 9 * s, y), fill=c, width=3)
    d.ellipse((x - 4 * s, y - 26 * s, x + 4 * s, y - 18 * s), fill=c)

def draw_map(ov, t, show, cov_scale, focus=None):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon(POLY, fill=(24, 28, 42, 235), outline=(90, 100, 125, 255))
    for k in 'MVO':
        a = show.get(k, 0)
        if a <= 0: continue
        r = R_COV * cov_scale.get(k, 1)
        for i, (x, y) in enumerate(ANT[k]):
            ai = a * fade(t, 0, 0) if True else a
            d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(COL[k]) + (int(80 * a),))
    lay = Image.composite(lay, Image.new('RGBA', (W, H), (0, 0, 0, 0)), Image.new('L', (W, H), 255))
    mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).polygon(POLY, fill=255)
    clipped = Image.new('RGBA', (W, H), (0, 0, 0, 0)); clipped.paste(lay, (0, 0), mask)
    d2 = ImageDraw.Draw(clipped); d2.polygon(POLY, outline=(110, 120, 145, 255), width=3)
    for k in 'MVO':
        a = show.get(k, 0)
        for (x, y) in ANT[k]: mini_tower(d2, x, y, COL[k], a)
    ov.alpha_composite(clipped)

def live_pin(d, x, y, t, a=1.0):
    if a <= 0: return
    ph = (t * 1.6) % 1
    rr = 14 + 40 * ph
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=RED + (int(220 * (1 - ph) * a),), width=5)
    d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=RED + (int(255 * a),), outline=(255, 255, 255, int(255 * a)), width=4)
    f = font('InterDisplay-Black.otf', 30); w = d.textlength('EN DIRECTO', font=f)
    d.rounded_rectangle((x - w / 2 - 14, y - 74, x + w / 2 + 14, y - 30), 10, fill=RED + (int(240 * a),))
    d.text((x - w / 2, y - 70), 'EN DIRECTO', font=f, fill=(255, 255, 255, int(255 * a)))

# ---------- planos ----------
SHOTS = [
    (0.00, 2.15, 'circuit', 1.0, 1.0, .5, .5, 1.0),
    (2.15, 4.35, 'esp1', 1.05, 1.18, .50, .42, .45),
    (4.35, 5.55, 'dark', 1.0, 1.0, .5, .5, 1.0),
    (5.55, 12.10, 'dark', 1.0, 1.0, .5, .5, 1.0),
    (12.10, 16.10, 'dark', 1.0, 1.0, .5, .5, 1.0),
    (16.10, 20.05, 'esp2', 1.10, 1.02, .45, .45, .32),
    (20.05, 23.55, 'estudio', 1.0, 1.10, .50, .55, .55),
    (23.55, 26.60, 'esp3', 1.0, 1.12, .50, .45, .42),
    (26.60, TOTAL, 'circuit', 1.0, 1.0, .5, .5, 1.0),
]
R.SHOTS[:] = SHOTS   # background() de reel2_v4 usa esta lista
background = R.background

def antenna_trio(d, t, by, s, waves_from, alpha=1.0, down=None):
    for p, ((name, col), x) in enumerate(zip(OP, R.PX)):
        a = fade(t, waves_from[p], waves_from[p] + 0.2) * alpha
        if a <= 0: continue
        dn = down(p) if down else 0
        top = (x, by - 220 * s)
        if dn < 0.5:
            for k in range(3):
                u = (t * 0.9 + k / 3 + p * 0.2) % 1
                r = 30 + 150 * u * s
                bb = (top[0] - r, top[1] - r, top[0] + r, top[1] + r)
                d.arc(bb, 200, 340, fill=tuple(col) + (int(230 * (1 - u) * a),), width=7)
        tower(d, x, by, s, mix(col, (75, 77, 86), dn), a)
        text_c(d, by + 25, name, f_lab, WHITE, a, cx=x)

def graphics(ov, t):
    d = ImageDraw.Draw(ov)
    # portada / gancho
    if t < 2.15:
        tg = font('InterDisplay-Black.otf', 46); tw = d.textlength('CONSEJO #2', font=tg)
        d.rounded_rectangle((SAFE_CX - tw / 2 - 30, 300, SAFE_CX + tw / 2 + 30, 376), 38, fill=RED + (255,))
        d.text((SAFE_CX - tw / 2, 312), 'CONSEJO #2', font=tg, fill=(255, 255, 255, 255))
        fb = font('InterDisplay-Black.otf', 112)
        text_c(d, 430, '¿MOVISTAR,', fb, BLUE)
        text_c(d, 560, 'VODAFONE', fb, VRED)
        text_c(d, 690, 'U ORANGE?', fb, ORNG)
        antenna_trio(d, t, 1250, 0.95, [-1, -1, -1])
    # ¿cuál es mejor?
    if 2.15 <= t < 4.35:
        text_scaled(ov, 420, '¿Cuál es mejor', 96, WHITE, pop(t, 2.2), 1)
        text_scaled(ov, 530, 'para el directo?', 80, WHITE, pop(t, 3.0), 1)
    # LAS TRES
    if 4.35 <= t < 5.55:
        text_scaled(ov, 400, 'LAS TRES', 190, WHITE, pop(t, 4.55, 0.3), 1)
        antenna_trio(d, t, 1050, 1.0, [4.7, 4.85, 5.0])
    # mapa: no todas tienen antena en todos lados + punto de directo
    if 5.55 <= t < 12.10:
        show = {'M': fade(t, 5.7, 6.1), 'V': fade(t, 6.0, 6.4), 'O': fade(t, 6.3, 6.7)}
        draw_map(ov, t, show, {})
        d = ImageDraw.Draw(ov)
        text_c(d, 330, 'No todas tienen antena', f_t2, WHITE, fade(t, 5.6, 5.9) * (1 - fade(t, 7.95, 8.1)))
        text_c(d, 410, 'en todos lados', f_t2, WHITE, fade(t, 6.9, 7.2) * (1 - fade(t, 7.95, 8.1)))
        text_c(d, 330, 'Según dónde', f_t1, WHITE, fade(t, 8.1, 8.35))
        text_c(d, 440, 'hagas el directo…', f_t2, WHITE, fade(t, 8.9, 9.2))
        mv = fade(t, 8.3, 9.9)
        x = MADRID[0] + (DEST[0] - MADRID[0]) * mv; y = MADRID[1] + (DEST[1] - MADRID[1]) * mv - 60 * math.sin(math.pi * mv)
        live_pin(d, x, y, t, fade(t, 8.1, 8.3))
        if t > 10.2:   # Movistar y Vodafone no llegan, Orange sí
            cross(d, DEST[0] - 70, DEST[1] + 70, 22, fade(t, 10.25, 10.45), 9)
            text_c(d, 1250, 'una no llega…', f_t2, mix(WHITE, RED, 0.5), fade(t, 10.3, 10.6), cx=SAFE_CX)
        if t > 11.2:
            o = ANT['O'][-1]
            d.line((DEST[0], DEST[1], o[0], o[1]), fill=ORNG + (255,), width=7)
            check(d, DEST[0] + 85, DEST[1] - 40, 26, fade(t, 11.25, 11.45))
            text_c(d, 1270 + 0, '', f_t2, WHITE, 0)
        if t > 11.2:
            text_c(d, 1320, '…otra sí', f_t2, GREEN, fade(t, 11.3, 11.55))
    # Movistar = mejor cobertura, tu base
    if 12.10 <= t < 16.10:
        g = fade(t, 12.15, 12.9)
        show = {'M': 1, 'V': 1 - 0.75 * g, 'O': 1 - 0.75 * g}
        draw_map(ov, t, show, {'M': 1 + 0.45 * fade(t, 13.7, 14.6)})
        d = ImageDraw.Draw(ov)
        chip(d, SAFE_CX, 300, 'MOVISTAR', BLUE, fade(t, 12.15, 12.35))
        text_c(d, 410, 'Mejor cobertura en España', f_t2, WHITE, fade(t, 13.7, 14.0))
        text_scaled(ov, 1250, 'TU BASE', 130, BLUE, pop(t, 15.3), 1)
    # Vodafone y Orange suman: barra apilada
    if 16.10 <= t < 20.05:
        bx0, bx1, by = SAFE_CX - 110, SAFE_CX + 110, 1150
        segs = [(BLUE, 16.10, 'MOVISTAR'), (VRED, 16.15, 'VODAFONE'), (ORNG, 16.86, 'ORANGE')]
        y = by
        for k, (col, tt, name) in enumerate(segs):
            h = 170 * (fade(t, tt + 0.05, tt + 0.35) if k else 1)
            if h <= 0: continue
            d.rounded_rectangle((bx0, y - h, bx1, y), 14, fill=col + (245,))
            if h > 60: d.text((bx1 + 24, y - h / 2 - 20), name, font=f_lab, fill=(255, 255, 255, 255))
            y -= h + 8
        text_c(d, 330, 'Suman', f_t1, WHITE, fade(t, 17.1, 17.35))
        text_c(d, 1190, '+ antenas', f_t2, WHITE, fade(t, 18.0, 18.25) * (1 - fade(t, 18.95, 19.05)))
        text_c(d, 1190, '+ ancho de banda', f_t2, GREEN, fade(t, 19.05, 19.3))
    # con las tres: casi siempre con señal
    if 20.05 <= t < 23.55:
        antenna_trio(d, t, 720, 0.75, [20.1, 20.25, 20.4])
        tgt = (SAFE_CX, 1010)
        for p, x in enumerate(R.PX):
            a = fade(t, 20.6 + p * 0.1, 21.0 + p * 0.1)
            if a <= 0: continue
            sx, sy = x, 760
            d.line((sx, sy, sx + (tgt[0] - sx) * a, sy + (tgt[1] - sy) * a), fill=OP[p][1] + (235,), width=9)
            u = (t * 1.2 + p * 0.3) % 1
            if a >= 1: d.ellipse((sx + (tgt[0] - sx) * u - 9, sy + (tgt[1] - sy) * u - 9, sx + (tgt[0] - sx) * u + 9, sy + (tgt[1] - sy) * u + 9), fill=(255, 255, 255, 230))
        if t > 21.5:
            d.ellipse((tgt[0] - 26, tgt[1] - 26, tgt[0] + 26, tgt[1] + 26), fill=GREEN + (255,))
        text_c(d, 300, 'Con las tres:', f_t2, WHITE, fade(t, 20.1, 20.35))
        text_c(d, 1100, 'casi siempre con señal', f_t2, GREEN, fade(t, 21.8, 22.1))
    # ¿con cuál transmites tú?
    if 23.55 <= t < 26.60:
        bubble(d, 110, 380, 762, 130, fade(t, 23.6, 23.8))
        if t > 23.6: d.text((150, 412), '¿Con cuál transmites tú?', font=font('InterDisplay-Bold.otf', 56), fill=(20, 22, 30, int(255 * fade(t, 23.6, 23.8))))
        for p, (name, col) in enumerate(OP):
            chip(d, SAFE_CX, 640 + p * 120, name, col, fade(t, 24.0 + p * 0.25, 24.15 + p * 0.25))
        text_c(d, 1060, 'Cuéntanoslo en comentarios', f_t2, WHITE, fade(t, 25.0, 25.3))
    # cierre de marca
    if t >= 26.60:
        lw = 820; lg = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
        sc = pop(t, 26.7, 0.4)
        if sc > 0:
            lw2 = max(4, int(lw * sc)); lg2 = lg.resize((lw2, max(2, int(lg.height * lw2 / lw))), Image.LANCZOS)
            ov.alpha_composite(lg2, (SAFE_CX - lw2 // 2, 640 + (lg.height - lg2.height) // 2))
        d = ImageDraw.Draw(ov)
        yb = 640 + lg.height + 60
        text_c(d, yb, 'Inteligencia creativa para el', f_sm, WHITE, fade(t, 27.7, 28.1))
        text_c(d, yb + 58, 'mundo audiovisual y digital', f_sm, WHITE, fade(t, 29.45, 29.85))
        text_c(d, 1250, '@movilive.global', f_mid, RED, fade(t, 31.3, 31.7))

# ---------- subtítulos ----------
R.WORDS = json.load(open('/home/claude/movilive-reels/src/reel3_words.json'))
R.CHUNKS[:] = R.chunks(R.WORDS)

def frame(t, caps=True):
    img = background(t)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    graphics(ov, t)
    img.alpha_composite(ov)
    top = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dt = ImageDraw.Draw(top)
    if caps and 2.15 <= t < 26.6: R.draw_caps(dt, t)
    ka = 1 - fade(t, 26.4, 26.65)
    if ka > 0 and t > 2.15:
        lg = LOGO_SMALL.copy(); lg.putalpha(LOGO_SMALL.split()[3].point(lambda v: int(v * ka * fade(t, 2.15, 2.5))))
        top.alpha_composite(lg, LOGO_POS)
    img.alpha_composite(top)
    return img.convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1]
    if out == 'portada':
        frame(1.0, caps=False).save(sys.argv[2], quality=94); sys.exit()
    if len(sys.argv) > 2:
        for tt in [float(x) for x in sys.argv[2].split(',')]:
            frame(tt).save(f'{out}_{tt:05.1f}.png')
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out],
                         stdin=subprocess.PIPE)
    for n in range(int(round(TOTAL * FPS))):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
