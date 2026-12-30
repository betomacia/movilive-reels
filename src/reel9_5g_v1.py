"""Reel 9 — Ver 5G no significa tener internet. Consejo: mirar la SUBIDA. Estilo reel6/7/8.
La portada va también como primer fotograma (INTRO = 0,5 s); la voz entra después.
Uso: python3 reel9_5g_v1.py render words.json salida.mp4 | prev words.json base 1,5 | portada words.json ruta.jpg | info words.json
(prev usa tiempos de la voz, sin contar INTRO)
"""
import json, math, sys, subprocess, unicodedata
from PIL import Image, ImageDraw
from reel6_sdi_v2 import (W, H, FPS, RED, WHITE, GREEN, CYAN, YEL, CX, font, ease, fade, win, pop,
                          text_c, text_scaled, chip, logo, LOGO_SMALL, BG,
                          f_t1, f_t2, f_lab, f_mid, f_cap, chunks)

MODE = sys.argv[1]
WORDS = [w for w in json.load(open(sys.argv[2])) if not (w[0].startswith('[') or w[0].endswith(']'))]
def norm(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if c.isalnum())
def at(word, after=0.0, nth=1):
    k = 0
    for w in WORDS:
        if w[1] >= after and norm(w[0]).startswith(norm(word)):
            k += 1
            if k == nth: return w[1]
    raise KeyError(word)
INTRO = 0.5
T_5G = at('5g'); T_VIDEO = at('y', T_5G); T_ESE = at('ese'); T_MIDE = at('mide'); T_MUCHAS = at('muchas'); T_HAY = at('hay')
T_TU = at('tu', T_HAY); T_4G = at('4g'); T_YSI = at('y', T_4G); T_TAMPOCO = at('tampoco'); T_ANTENA = at('antena')
T_VEL = at('velocidad'); T_REPARTE = at('reparte'); T_TODOS = at('todos'); T_ENTONCES = at('entonces'); T_QUE = at('que', T_ENTONCES)
T_SUBIDA = at('la', T_ENTONCES); T_USAS = at('usas'); T_CASI = at('casi'); T_MENOR = at('mucho', T_CASI)
T_HAZ = at('haz'); T_ANTES = at('antes', T_HAZ); T_MOVI = at('movil', T_HAZ); T_SUMA = at('suma'); T_REP2 = at('reparte', T_SUMA)
T_CADA = at('cada', T_REP2); T_MANDA = at('mandaselo'); T_COMENTA = at('comenta', T_MANDA); T_DIRECTO = at('directo', T_COMENTA)
VOICE_END = WORDS[-1][2]
CL0 = VOICE_END + 0.30
CL_LEN = 3.70
TOTAL = CL0 + CL_LEN + 0.45
CHUNKS = chunks(WORDS)
ORANGE = (255, 150, 40); BLUE = (70, 150, 255); VIOLET = (170, 120, 255); DIM = (150, 158, 184)
BLK = 'InterDisplay-Black.otf'

def spinner(d, cx, cy, r, t, a, w=16):
    for k in range(12):
        an = k / 12 * 2 * math.pi
        b = ((k - t * 14) % 12) / 12
        d.line((cx + math.cos(an) * r * .55, cy + math.sin(an) * r * .55, cx + math.cos(an) * r, cy + math.sin(an) * r),
               fill=(255, 255, 255, int(255 * a * (0.18 + 0.82 * b))), width=w)

def phone(d, cx, cy, w, h, t, a, badge=1.0):
    """Móvil con 5G en la barra de estado y un vídeo que no carga."""
    if a <= 0: return
    A = int(255 * a); x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    d.rounded_rectangle((x0, y0, x1, y1), 60, fill=(24, 28, 42, A), outline=(150, 158, 178, A), width=8)
    d.rounded_rectangle((x0 + 20, y0 + 20, x1 - 20, y1 - 20), 44, fill=(10, 12, 22, A))
    for k in range(4):   # rayitas llenas
        d.rounded_rectangle((x0 + 52 + k * 20, y0 + 92 - 14 - k * 11, x0 + 66 + k * 20, y0 + 92), 3, fill=(255, 255, 255, A))
    f = font(BLK, max(8, int(66 * badge))); s = '5G'; tw = d.textlength(s, font=f)
    bx = x1 - 52 - tw / 2
    d.rounded_rectangle((bx - tw / 2 - 14, y0 + 40, bx + tw / 2 + 14, y0 + 118), 16, fill=CYAN + (A,))
    d.text((bx, y0 + 79), s, font=f, fill=(8, 14, 30, A), anchor='mm')
    vy0, vy1 = cy - h * .20, cy + h * .24
    d.rounded_rectangle((x0 + 42, vy0, x1 - 42, vy1), 22, fill=(38, 43, 62, A))
    spinner(d, cx, (vy0 + vy1) / 2, 64, t, a)
    d.rounded_rectangle((x0 + 42, vy1 + 34, x1 - 42, vy1 + 46), 6, fill=(70, 76, 98, A))
    d.rounded_rectangle((x0 + 42, vy1 + 34, x0 + 66, vy1 + 46), 6, fill=RED + (A,))

def badge(s, size, col, fg):
    im = Image.new('RGBA', (size + 40, size + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, size + 20, size + 20), 80, fill=col + (255,), outline=(255, 255, 255, 255), width=10)
    d.text((size / 2 + 20, size / 2 + 20), s, font=font(BLK, int(size * .52)), fill=fg + (255,), anchor='mm')
    return im
B5 = badge('5G', 440, CYAN, (8, 14, 30)); B4 = badge('4G', 440, (54, 60, 84), (255, 255, 255))
def put(ov, im, cx, cy, a=1.0, s=1.0, rot=0.0):
    if a <= 0 or s <= 0.02: return
    im = im.resize((max(2, int(im.width * s)), max(2, int(im.height * s))), Image.LANCZOS) if s != 1 else im
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    ov.alpha_composite(im, (int(cx - im.width / 2), max(0, int(cy - im.height / 2))))

def tower(d, x, y, h, col, a, t):
    c = col + (int(255 * a),); b = y + h
    d.line((x, y, x - h * .26, b), fill=c, width=8); d.line((x, y, x + h * .26, b), fill=c, width=8)
    for u in (.3, .55, .8): d.line((x - h * .26 * u, y + h * u, x + h * .26 * u, y + h * u), fill=c, width=6)
    d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=c)
    for k in range(3):
        r = 46 + k * 30; b2 = .35 + .65 * ((t * 2 - k * .33) % 1)
        for s0 in (-35, 145): d.arc((x - r, y - r, x + r, y + r), s0, s0 + 70, fill=col + (int(255 * a * b2),), width=8)

def mini(d, x, y, s, col, a):
    d.rounded_rectangle((x - 20 * s, y - 36 * s, x + 20 * s, y + 36 * s), int(8 * s), fill=(28, 32, 48, int(255 * a)), outline=col + (int(255 * a),), width=max(3, int(5 * s)))

def arrow(d, cx, y0, y1, w, col, a, up):
    c = col + (int(255 * a),); hd = min(w * .9, abs(y1 - y0) * .5)
    if up: d.rectangle((cx - w * .27, y0 + hd - 1, cx + w * .27, y1), fill=c); d.polygon([(cx, y0), (cx - w / 2, y0 + hd), (cx + w / 2, y0 + hd)], fill=c)
    else: d.rectangle((cx - w * .27, y0, cx + w * .27, y1 - hd + 1), fill=c); d.polygon([(cx, y1), (cx - w / 2, y1 - hd), (cx + w / 2, y1 - hd)], fill=c)

NETS = [('MÓVIL 1', GREEN, .55), ('MÓVIL 2', ORANGE, .95), ('MÓVIL 3', VIOLET, .3), ('CABLE', CYAN, .75), ('SATÉLITE', YEL, .45)]
def bez(p0, p1, u):
    x = p0[0] + (p1[0] - p0[0]) * u
    return x, p0[1] + (p1[1] - p0[1]) * ease(u)

def graphics(ov, t):
    d = ImageDraw.Draw(ov)
    if t < T_ESE:   # gancho
        text_scaled(ov, 320, 'TU MÓVIL PONE 5G…', 84, WHITE, pop(t, -0.1, .3))
        if t > T_VIDEO: text_scaled(ov, 425, '¿Y EL VÍDEO NO CARGA?', 70, RED, pop(t, T_VIDEO, .3))
        k = 1 + .10 * math.sin(max(0, min(1, (t - T_5G) / .5)) * math.pi)
        phone(ImageDraw.Draw(ov), CX, 950, 430, 800, t, 1, k)
    elif t < T_YSI:   # el icono es una pegatina
        a = win(t, T_ESE, T_YSI - .05)
        e = fade(t, T_MUCHAS - .1, T_MUCHAS + .15)
        text_c(d, 340, 'ESE ICONO NO MIDE', font(BLK, 78), WHITE, fade(t, T_ESE, T_ESE + .25) * a * (1 - e))
        text_c(d, 435, 'TU INTERNET', font(BLK, 104), RED, fade(t, T_MIDE, T_MIDE + .25) * a * (1 - e))
        e2 = fade(t, T_TU - .1, T_TU + .1)
        text_c(d, 350, 'Solo dice:', f_t2, WHITE, e * a * (1 - e2))
        text_c(d, 430, '«HAY 5G EN LA ZONA»', font(BLK, 76), CYAN, fade(t, T_HAY - .1, T_HAY + .15) * a * (1 - e2))
        if t > T_TU: text_scaled(ov, 360, 'Y TÚ SIGUES…', 92, WHITE, pop(t, T_TU, .3), a)
        p = ease((t - T_TU - .15) / max(.3, T_4G - T_TU - .1))
        if p > 0: put(ov, B4, CX, 880, a)
        if T_MUCHAS < t < T_TU + .2:   # ondas de zona
            d = ImageDraw.Draw(ov)
            for k in range(3):
                u = ((t - T_MUCHAS) * .8 + k / 3) % 1
                r = 250 + 90 * u; d.ellipse((CX - r, 880 - r, CX + r, 880 + r), outline=CYAN + (int(200 * (1 - u) * a),), width=7)
        put(ov, B5, CX + 260 * p, 880 - 330 * p, a * (1 - ease((p - .55) / .45)), pop(t, T_ESE, .35), -38 * p)
        if t > T_4G: text_scaled(ov, 1190, 'EN 4G', 130, YEL, pop(t, T_4G, .3), a)
    elif t < T_ENTONCES:   # 5G de verdad, pero compartido
        a = win(t, T_YSI, T_ENTONCES - .05)
        e = fade(t, T_TAMPOCO - .1, T_TAMPOCO + .1)
        text_c(d, 350, '¿Y SI ES 5G', font(BLK, 92), WHITE, a * (1 - e)); text_c(d, 455, 'DE VERDAD?', font(BLK, 92), CYAN, a * (1 - e))
        text_c(d, 350, 'TAMPOCO', font(BLK, 92), WHITE, a * e); text_c(d, 455, 'ES GARANTÍA', font(BLK, 92), RED, a * e)
        full = fade(t, T_ANTENA, T_VEL)
        col = tuple(int(CYAN[i] + (RED[i] - CYAN[i]) * full) for i in range(3))
        tower(d, CX, 660, 230, col, a, t)
        n = 1 + int(11 * ease((t - T_ANTENA + .1) / max(.4, T_REPARTE + .3 - T_ANTENA)))
        for k in range(n):
            row, c = divmod(k, 6); m = min(6, n - row * 6)
            mini(d, CX + (c - (m - 1) / 2) * 118, 1180 + row * 108, 1.3, col, a)
        x0, x1, y = CX - 350, CX + 350, 985
        text_c(d, 925, 'VELOCIDAD', f_lab, WHITE, a)
        seg = (x1 - x0) / n
        for k in range(n):
            g = 5 if n > 1 else 0
            d.rounded_rectangle((x0 + k * seg + g, y, x0 + (k + 1) * seg - g, y + 90), min(20, int(seg / 4)), fill=(GREEN if n < 4 else YEL if n < 8 else RED) + (int(255 * a),))
    elif t < T_HAZ:   # ¿qué tienes que mirar? la subida
        a = win(t, T_ENTONCES, T_HAZ - .05)
        if t < T_SUBIDA:
            text_scaled(ov, 640, 'ENTONCES…', 110, WHITE, pop(t, T_ENTONCES, .3), a)
            if t > T_QUE:
                text_scaled(ov, 790, '¿QUÉ TIENES', 110, YEL, pop(t, T_QUE, .3), a); text_scaled(ov, 915, 'QUE MIRAR?', 110, YEL, pop(t, T_QUE + .12, .3), a)
        else:
            text_scaled(ov, 320, 'LA SUBIDA', 150, RED, pop(t, T_SUBIDA, .3), a)
            text_c(d, 500, 'es la que usas para emitir', f_t2, WHITE, fade(t, T_USAS - .2, T_USAS + .1) * a)
            b = fade(t, T_SUBIDA + .1, T_SUBIDA + .4) * a; q = fade(t, T_CASI, T_CASI + .3)
            base = 1230
            gl = .5 + .5 * math.sin(t * 6)
            up_h = 330
            for k in range(3):
                g = 14 + k * 14; d.rounded_rectangle((300 - 100 - g, base - up_h - 10 - g, 300 + 100 + g, base + 10 + g), 40, outline=RED + (int(110 * b * gl / (k + 1)),), width=8)
            arrow(d, 300, base - up_h, base, 170, RED, b, True)
            arrow(d, 670, base - 330 - 250 * q, base, 170 + 110 * q, CYAN, b * (.35 + .65 * q), False)
            text_c(d, base + 45, 'SUBIDA', font(BLK, 58), RED, b, cx=300); text_c(d, base + 45, 'BAJADA', font(BLK, 58), CYAN, b * (.35 + .65 * q), cx=670)
    elif t < T_MOVI:   # test de velocidad
        a = win(t, T_HAZ, T_MOVI - .05, .18)
        text_c(d, 340, 'HAZ UN TEST', font(BLK, 104), WHITE, a); text_c(d, 460, 'en el sitio, antes de empezar', font('InterDisplay-Bold.otf', 54), YEL, fade(t, T_HAZ + .5, T_HAZ + .75) * a)
        cy = 900; r = 290; A = int(255 * a)
        k = ease((t - T_HAZ - .1) / 1.2); v = .72 * k + .02 * math.sin(t * 17) * k
        d.arc((CX - r, cy - r, CX + r, cy + r), 180, 360, fill=(52, 58, 82, A), width=52)
        d.arc((CX - r, cy - r, CX + r, cy + r), 180, 180 + 180 * max(.01, v), fill=GREEN + (A,), width=52)
        an = math.pi * (1 + v); d.line((CX, cy, CX + math.cos(an) * 215, cy + math.sin(an) * 215), fill=WHITE + (A,), width=14); d.ellipse((CX - 26, cy - 26, CX + 26, cy + 26), fill=WHITE + (A,))
        for y, s, c, m, hi in ((985, 'BAJADA', DIM, .9, 0), (1125, 'SUBIDA', RED, .33, 1)):
            d.rounded_rectangle((CX - 385, y, CX + 385, y + 118), 28, fill=(20, 24, 40, A), outline=c + (A,), width=8 if hi else 4)
            d.text((CX - 350, y + 59), s, font=font(BLK, 50), fill=(255, 255, 255, A), anchor='lm')
            d.rounded_rectangle((CX - 110, y + 42, CX + 350, y + 76), 17, fill=(52, 58, 82, A))
            d.rounded_rectangle((CX - 110, y + 42, CX - 110 + 40 + 420 * m * k, y + 76), 17, fill=c + (A,))
        if t > T_ANTES - .3: text_scaled(ov, 1268, '↑ MIRA ESTE NÚMERO', 58, RED, pop(t, T_ANTES - .3, .3), a)
    elif t < T_MANDA:   # Movilive suma y reparte
        a = win(t, T_MOVI, T_MANDA - .05)
        e = fade(t, T_SUMA - .1, T_SUMA + .1); e2 = fade(t, T_REP2 - .1, T_REP2 + .1)
        text_c(d, 340, 'MOVILIVE', font(BLK, 104), RED, a * (1 - e)); text_c(d, 460, 'NO SE FÍA DEL ICONO', font(BLK, 68), WHITE, a * (1 - e))
        text_c(d, 380, 'SUMA VARIAS REDES', font(BLK, 78), WHITE, a * e * (1 - e2))
        text_c(d, 340, 'REPARTE TU VÍDEO', font(BLK, 82), WHITE, a * e2); text_c(d, 445, 'según lo que da cada una', f_t2, YEL, a * fade(t, T_CADA - .7, T_CADA - .4))
        hub = (640, 930); tot = 0
        for k, (n, c, w) in enumerate(NETS):
            ap = fade(t, T_MOVI + .15 + k * .13, T_MOVI + .4 + k * .13) * a
            y = 610 + k * 160
            live = w * (1 + .30 * math.sin(t * 2.1 + k * 1.9)); tot += live
            on = fade(t, T_SUMA - .1 + k * .08, T_SUMA + .2 + k * .08)
            lw = int(10 + 46 * live * on)
            pts = [bez((330, y), hub, i / 24) for i in range(25)]
            for q0 in pts: d.ellipse((q0[0] - lw / 2, q0[1] - lw / 2, q0[0] + lw / 2, q0[1] + lw / 2), fill=c + (int(255 * ap * (.3 + .7 * on)),))
            d.line(pts, fill=c + (int(255 * ap * (.3 + .7 * on)),), width=lw, joint='curve')
            for j in range(int(2 + 5 * w)):   # más paquetes por la que da más
                u = (t * .9 + j / int(2 + 5 * w)) % 1; q0 = bez((330, y), hub, u)
                d.ellipse((q0[0] - 7, q0[1] - 7, q0[0] + 7, q0[1] + 7), fill=(255, 255, 255, int(240 * ap * on)))
            d.rounded_rectangle((90, y - 44, 335, y + 44), 22, fill=(20, 24, 40, int(255 * ap)), outline=c + (int(255 * ap),), width=6)
            d.text((212, y), n, font=font(BLK, 40), fill=(255, 255, 255, int(255 * ap)), anchor='mm')
        s = fade(t, T_SUMA + .2, T_SUMA + .5) * a
        d.rounded_rectangle((600, 895, 780, 965), 30, fill=RED + (int(255 * s),))
        for j in range(4):
            x = 610 + ((t * 260 + j * 45) % 170); d.ellipse((x - 8, 922, x + 8, 938), fill=(255, 255, 255, int(240 * s)))
        d.rounded_rectangle((715, 830, 905, 1030), 32, fill=(250, 250, 252, int(255 * s)), outline=RED + (int(255 * s),), width=8)
        d.polygon([(780, 868), (780, 942), (848, 905)], fill=RED + (int(255 * s),))
        d.text((810, 985), 'DIRECTO', font=font(BLK, 36), fill=(20, 22, 30, int(255 * s)), anchor='mm')
    elif t < CL0:   # mándaselo + comenta DIRECTO
        a = 1 - fade(t, CL0 - .25, CL0)
        sc = pop(t, T_MANDA, .35)
        if sc > 0:
            x, y, r = CX, 560, 150 * sc
            d.polygon([(x - r, y), (x + r, y - r * .8), (x + r * .2, y + r * .8)], fill=CYAN + (int(255 * a),))
            d.polygon([(x - r * .1, y + r * .1), (x + r, y - r * .8), (x + r * .05, y + r * .45)], fill=(30, 120, 200, int(255 * a)))
        text_c(d, 780, 'Mándaselo a ese amigo', font(BLK, 72), WHITE, fade(t, T_MANDA, T_MANDA + .25) * a)
        text_c(d, 880, 'que presume de 5G', font(BLK, 72), CYAN, fade(t, T_MANDA + .8, T_MANDA + 1.05) * a)
        b = fade(t, T_COMENTA - .1, T_COMENTA + .1) * a
        if b > 0:
            d.rounded_rectangle((210, 1030, 770, 1210), 36, fill=(250, 250, 252, int(245 * b)))
            d.polygon([(290, 1205), (270, 1270), (360, 1205)], fill=(250, 250, 252, int(245 * b)))
            n = int(7 * fade(t, T_DIRECTO, T_DIRECTO + .35)) if t >= T_DIRECTO else 0
            d.text((255, 1048), 'Comenta', font=f_lab, fill=(110, 115, 130, int(255 * b)))
            d.text((255, 1098), 'DIRECTO'[:n], font=font('InterDisplay-Black.otf', 84), fill=RED + (int(255 * b),))
    else:   # cierre corto James
        c = t - CL0
        sc = pop(t, CL0 + 0.02, .4)
        if sc > 0:
            lw = 760; lg = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
            lw2 = max(4, int(lw * sc)); lg2 = lg.resize((lw2, max(2, int(lg.height * lw2 / lw))), Image.LANCZOS)
            ov.alpha_composite(lg2, (CX - lw2 // 2, 520 + (lg.height - lg2.height) // 2))
            d = ImageDraw.Draw(ov)
        text_c(d, 820, 'Video e internet,', f_t1, WHITE, fade(c, 1.05, 1.35))
        text_c(d, 930, 'allá donde vayas', f_t1, RED, fade(c, 2.35, 2.65))
        text_c(d, 1100, '@movilive.global', f_mid, WHITE, fade(c, 2.6, 2.9))

CAP_Y = 1402
def draw_caps(d, t):
    for ci, ch in enumerate(CHUNKS):
        t0 = ch[0][1] - 0.06
        nxt = CHUNKS[ci + 1][0][1] - 0.06 if ci + 1 < len(CHUNKS) else 1e9
        t1 = min(ch[-1][2] + 0.35, nxt)
        if not (t0 <= t < t1): continue
        ws = [w[0] for w in ch]; sp = d.textlength(' ', font=f_cap)
        wd = [d.textlength(w, font=f_cap) for w in ws]; tw = sum(wd) + sp * (len(ws) - 1)
        x = CX - tw / 2
        d.rounded_rectangle((x - 22, CAP_Y - 10, x + tw + 22, CAP_Y + 62), 16, fill=(8, 10, 20, 215))
        for w, ww, wt in zip(ws, wd, ch):
            act = wt[1] - 0.04 <= t < wt[2] + 0.12
            d.text((x, CAP_Y), w, font=f_cap, fill=(RED if act else WHITE) + (255,))
            x += ww + sp
        return

def frame(t, caps=True):
    img = BG.copy()
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); graphics(ov, t); img.alpha_composite(ov)
    top = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dt = ImageDraw.Draw(top)
    if caps and T_ESE - 0.06 <= t < VOICE_END + 0.3: draw_caps(dt, t)
    if t < CL0 - 0.1: top.alpha_composite(LOGO_SMALL, (CX - LOGO_SMALL.width // 2, 226))
    img.alpha_composite(top)
    return img.convert('RGB')

def cover():
    img = BG.copy(); ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    ov.alpha_composite(LOGO_SMALL, (CX - LOGO_SMALL.width // 2, 226))
    d.text((CX, 492), '5G', font=font(BLK, 400), fill=RED + (255,), anchor='mm')
    text_c(d, 670, 'NO SIGNIFICA', font(BLK, 100), WHITE)
    text_c(d, 780, 'TENER INTERNET', font(BLK, 92), WHITE)
    phone(d, CX, 1190, 350, 520, .3, 1)
    img.alpha_composite(ov)
    return img.convert('RGB')

if __name__ == '__main__':
    if MODE == 'portada':
        cover().save(sys.argv[3], quality=93); sys.exit()
    if MODE == 'prev':
        for tt in [float(x) for x in sys.argv[4].split(',')]: frame(tt).save(f'{sys.argv[3]}_{tt:05.1f}.jpg', quality=85)
        sys.exit()
    if MODE == 'info':
        print({k: round(v, 2) for k, v in globals().items() if k.startswith('T_')}, 'VOICE_END', VOICE_END, 'CL0', CL0, 'TOTAL', INTRO + TOTAL); sys.exit()
    out = sys.argv[3]
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    cv = cover().tobytes()
    for n in range(int(round(INTRO * FPS))): p.stdin.write(cv)
    for n in range(int(round(TOTAL * FPS))): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
