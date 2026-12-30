"""Reel 10 — ¿Por qué algunos reporteros tardan en contestar? No es el reportero: es el equipo.
La respuesta se guarda para el final. La portada va como primer fotograma (INTRO = 0,5 s).
Uso: python3 reel10_reportero_v1.py render words.json salida.mp4 | prev words.json base 1,5 | portada words.json ruta.jpg | info words.json
(prev usa tiempos de la voz, sin contar INTRO)
"""
import json, math, sys, subprocess, unicodedata
from PIL import Image, ImageDraw
from reel6_sdi_v2 import (W, H, FPS, RED, WHITE, GREEN, CYAN, YEL, CX, font, ease, fade, win, pop,
                          text_c, text_scaled, chip, cross, check, logo, LOGO_SMALL, BG,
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
T_TARDAN = at('tardan'); T_NOES = at('no'); T_DECIR = at('decir'); T_TELO = at('te', T_DECIR); T_FINAL = at('final')
T_PRIMERO = at('primero'); T_COMO = at('como', T_PRIMERO); T_SIN = at('sin'); T_CAMION = at('camion'); T_LA = at('la', T_CAMION)
T_EQUIPO = at('equipo'); T_ENVIA = at('envia'); T_RED = at('red', T_ENVIA); T_COMO2 = at('como', T_RED); T_PERO = at('pero')
T_YSI = at('y', T_PERO); T_CAE = at('cae'); T_MOVI = at('movilive'); T_SI2 = at('si', T_MOVI); T_FALLA = at('falla'); T_DEMAS = at('las', T_FALLA)
T_ESP0 = at('y', T_DEMAS); T_NOREP = at('no', T_ESP0); T_ESEQ = at('es', T_NOREP, 2); T_LENTO = at('si', T_ESEQ); T_PREG = at('pregunta', T_LENTO)
T_TARDE = at('tarde', T_PREG); T_RESP = at('y', T_TARDE); T_VUELVE = at('vuelve'); T_TARDE2 = at('tarde', T_VUELVE); T_MOVI2 = at('movilive', T_TARDE2)
T_BAJO = at('bajo'); T_PREG2 = at('le', T_BAJO); T_CONT2 = at('y', T_PREG2); T_MANDA = at('mandaselo'); T_ESE = at('ese', T_MANDA)
T_COMENTA = at('comenta', T_MANDA); T_DIRECTO = at('directo', T_COMENTA)
VOICE_END = WORDS[-1][2]
CL0 = VOICE_END + 0.30
CL_LEN = 3.70
TOTAL = CL0 + CL_LEN + 0.45
CHUNKS = chunks(WORDS)
ORANGE = (255, 150, 40); BLUE = (70, 150, 255); VIOLET = (170, 120, 255); DIM = (150, 158, 184)
BLK = 'InterDisplay-Black.otf'
def T(s): return font(BLK, s)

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

NETS = [('MÓVIL 1', GREEN, .55), ('MÓVIL 2', ORANGE, .95), ('MÓVIL 3', VIOLET, .3), ('CABLE', CYAN, .75), ('SATÉLITE', YEL, .45)]
def bez(p0, p1, u):
    x = p0[0] + (p1[0] - p0[0]) * u
    return x, p0[1] + (p1[1] - p0[1]) * ease(u)


SKIN = (240, 196, 160)
def person(d, cx, base, s, suit, t, talk=False, mic=False, sad=False):
    """Busto: base = y del borde inferior."""
    d.rounded_rectangle((cx - 92 * s, base - 105 * s, cx + 92 * s, base + 60 * s), int(48 * s), fill=suit)
    d.polygon([(cx - 26 * s, base - 105 * s), (cx + 26 * s, base - 105 * s), (cx, base - 45 * s)], fill=(245, 246, 250))
    d.polygon([(cx - 8 * s, base - 98 * s), (cx + 8 * s, base - 98 * s), (cx + 6 * s, base - 50 * s), (cx, base - 38 * s), (cx - 6 * s, base - 50 * s)], fill=RED)
    d.rectangle((cx - 18 * s, base - 130 * s, cx + 18 * s, base - 98 * s), fill=(222, 176, 140))
    hy = base - 172 * s
    d.ellipse((cx - 54 * s, hy - 62 * s, cx + 54 * s, hy + 58 * s), fill=SKIN)
    d.pieslice((cx - 58 * s, hy - 70 * s, cx + 58 * s, hy + 46 * s), 180, 360, fill=(52, 38, 34))
    d.ellipse((cx - 46 * s, hy - 32 * s, cx + 46 * s, hy + 20 * s), fill=SKIN)
    bl = (t % 2.6) < .12
    for sx in (-1, 1):
        ex = cx + sx * 20 * s
        if bl: d.line((ex - 7 * s, hy, ex + 7 * s, hy), fill=(30, 26, 30), width=max(2, int(4 * s)))
        else: d.ellipse((ex - 6 * s, hy - 7 * s, ex + 6 * s, hy + 7 * s), fill=(30, 26, 30))
    if talk:
        o = 5 + 9 * abs(math.sin(t * 13)); d.ellipse((cx - 13 * s, hy + 30 * s - o * s / 2, cx + 13 * s, hy + 30 * s + o * s), fill=(130, 30, 40))
    else: d.line((cx - 13 * s, hy + 32 * s, cx + 13 * s, hy + 32 * s), fill=(130, 60, 60), width=max(2, int(5 * s)))
    if mic:
        d.ellipse((cx + 48 * s, hy - 6 * s, cx + 62 * s, hy + 14 * s), fill=(250, 250, 252))   # auricular
        d.line((cx + 58 * s, hy + 10 * s, cx + 70 * s, base - 80 * s), fill=(250, 250, 252), width=max(2, int(4 * s)))
        d.line((cx - 46 * s, base - 10 * s, cx - 22 * s, hy + 84 * s), fill=(28, 30, 40), width=int(16 * s))
        d.ellipse((cx - 40 * s, hy + 52 * s, cx - 2 * s, hy + 92 * s), fill=(28, 30, 40), outline=(210, 214, 226), width=max(2, int(4 * s)))
        d.rounded_rectangle((cx - 54 * s, base - 72 * s, cx - 8 * s, base - 34 * s), int(6 * s), fill=RED)

PW, PH = 810, 310; X0 = CX - PW // 2; Y1, Y2 = 522, 985
MASK = Image.new('L', (PW, PH), 0); ImageDraw.Draw(MASK).rounded_rectangle((0, 0, PW - 1, PH - 1), 34, fill=255)
def studio(t, talk):
    im = Image.new('RGBA', (PW, PH), (22, 48, 104, 255)); d = ImageDraw.Draw(im)
    for k in range(5): d.rectangle((k * 170 + 10, 24, k * 170 + 160, 170), fill=(34, 72, 148), outline=(70, 130, 230), width=3)
    person(d, 190, 262, 1.0, (44, 50, 76), t, talk)
    d.rounded_rectangle((-20, 256, PW + 20, PH + 30), 18, fill=(228, 232, 242)); d.rectangle((0, 268, PW, 280), fill=RED)
    return im
def street(t, talk):
    im = Image.new('RGBA', (PW, PH), (30, 34, 62, 255)); d = ImageDraw.Draw(im)
    for k, (w, h) in enumerate(((130, 190), (110, 240), (150, 170), (120, 260), (140, 205), (130, 235), (120, 180))):
        x = sum((130, 110, 150, 120, 140, 130, 120)[:k]) - 20
        d.rectangle((x, PH - h, x + w - 8, PH), fill=(48, 54, 92))
        for r in range(4):
            for c in range(3):
                if (k * 7 + r * 3 + c * 5) % 4: d.rectangle((x + 16 + c * 34, PH - h + 20 + r * 42, x + 34 + c * 34, PH - h + 42 + r * 42), fill=(250, 214, 120) if (k + r + c) % 3 else (90, 100, 150))
    person(d, 190, 300, 1.12, (150, 44, 52), t, talk, mic=True)
    return im
def pane(ov, im, y, a, out):
    m = MASK if a >= 1 else MASK.point(lambda v: int(v * a))
    lay = Image.new('RGBA', (PW, PH), (0, 0, 0, 0)); lay.paste(im, (0, 0), m); ov.alpha_composite(lay, (X0, y))
    ImageDraw.Draw(ov).rounded_rectangle((X0, y, X0 + PW, y + PH), 34, outline=out + (int(255 * a),), width=6)
def tag(d, x, y, s, col, a):
    f = T(34); w = d.textlength(s, font=f)
    d.rounded_rectangle((x - w - 28, y, x, y + 50), 14, fill=col + (int(255 * a),)); d.text((x - w - 14, y + 5), s, font=f, fill=(255, 255, 255, int(255 * a)))
def bub(d, x, y, s, a, col=(20, 22, 30), sz=44):
    """Globo de diálogo con la punta a la izquierda (x, y = punta)."""
    if a <= 0: return
    f = T(sz); w = d.textlength(s, font=f); A = int(250 * a)
    d.polygon([(x, y), (x + 36, y - 20), (x + 36, y + 20)], fill=(250, 250, 252, A))
    d.rounded_rectangle((x + 30, y - 46, x + 66 + w, y + 46), 26, fill=(250, 250, 252, A)); d.text((x + 48, y), s, font=f, fill=col + (int(255 * a),), anchor='lm')
def watch(d, cx, cy, r, u, col, a):
    """Cronómetro: u = vueltas de la aguja."""
    if a <= 0: return
    A = int(255 * a)
    d.rounded_rectangle((cx - r * .14, cy - r * 1.32, cx + r * .14, cy - r * .9), 6, fill=col + (A,)); d.rounded_rectangle((cx - r * .3, cy - r * 1.42, cx + r * .3, cy - r * 1.22), 8, fill=col + (A,))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(250, 250, 252, A), outline=col + (A,), width=max(4, int(r * .14)))
    if u > 0: d.pieslice((cx - r * .74, cy - r * .74, cx + r * .74, cy + r * .74), -90, -90 + 360 * min(1, u), fill=col + (int(110 * a),))
    for k in range(12):
        an = k * math.pi / 6; d.line((cx + math.cos(an) * r * .68, cy + math.sin(an) * r * .68, cx + math.cos(an) * r * .8, cy + math.sin(an) * r * .8), fill=(40, 44, 60, A), width=max(2, int(r * .05)))
    an = -math.pi / 2 + 2 * math.pi * u
    d.line((cx, cy, cx + math.cos(an) * r * .66, cy + math.sin(an) * r * .66), fill=(24, 26, 38, A), width=max(3, int(r * .09))); d.ellipse((cx - r * .1, cy - r * .1, cx + r * .1, cy + r * .1), fill=(24, 26, 38, A))
def duo(ov, t, a, tp, tr, oc=(110, 130, 180), oc2=None):
    pane(ov, studio(t, tp), Y1, a, oc); pane(ov, street(t, tr), Y2, a, oc2 or oc)
    d = ImageDraw.Draw(ov); tag(d, X0 + PW - 20, Y1 + 16, 'PLATÓ', BLUE, a); tag(d, X0 + PW - 20, Y2 + 16, 'CALLE', RED, a)
    return d
def pill(d, y, s, col, a, up, x=CX):
    """Mensaje que viaja entre el plató y la calle."""
    f = T(46); w = d.textlength(s, font=f); A = int(255 * a)
    d.rounded_rectangle((x - w / 2 - 66, y - 42, x + w / 2 + 30, y + 42), 42, fill=col + (A,), outline=(255, 255, 255, A), width=5)
    ax = x - w / 2 - 34; sg = -1 if up else 1
    d.polygon([(ax - 16, y - 12 * sg), (ax + 16, y - 12 * sg), (ax, y + 16 * sg)], fill=(255, 255, 255, A)); d.text((x - w / 2 - 6, y), s, font=f, fill=(255, 255, 255, A), anchor='lm')
def track(d, a, col, t, up):
    for k in range(4):
        y = Y1 + PH + 14 + k * 40; d.line((CX, y, CX, y + 22), fill=col + (int(200 * a),), width=10)

def truck(d, cx, cy, a):
    A = int(255 * a); c = (222, 226, 238, A)
    d.rounded_rectangle((cx - 280, cy - 110, cx + 130, cy + 90), 20, fill=c); d.rounded_rectangle((cx + 120, cy - 50, cx + 270, cy + 90), 26, fill=c)
    d.polygon([(cx + 165, cy - 32), (cx + 225, cy - 32), (cx + 250, cy + 18), (cx + 165, cy + 18)], fill=(70, 130, 200, A))
    d.rectangle((cx - 280, cy + 20, cx + 130, cy + 44), fill=RED + (A,)); d.text((cx - 75, cy - 45), 'TV', font=T(84), fill=(40, 48, 80, A), anchor='mm')
    for x in (-180, 185): d.ellipse((cx + x - 52, cy + 45, cx + x + 52, cy + 149), fill=(28, 30, 42, A), outline=(160, 166, 186, A), width=14)
    d.line((cx - 80, cy - 110, cx - 80, cy - 190), fill=c, width=16)
    d.chord((cx - 200, cy - 370, cx + 20, cy - 150), 20, 200, fill=c); d.line((cx - 90, cy - 260, cx - 10, cy - 350), fill=(160, 166, 186, A), width=10); d.ellipse((cx - 24, cy - 366, cx + 4, cy - 338), fill=RED + (A,))
def camera(d, cx, cy, s, a):
    A = int(255 * a)
    d.rounded_rectangle((cx - 100 * s, cy - 50 * s, cx + 55 * s, cy + 55 * s), int(16 * s), fill=(58, 64, 90, A), outline=(200, 206, 224, A), width=5)
    d.polygon([(cx + 55 * s, cy - 18 * s), (cx + 110 * s, cy - 48 * s), (cx + 110 * s, cy + 52 * s), (cx + 55 * s, cy + 22 * s)], fill=(200, 206, 224, A))
    d.rounded_rectangle((cx - 70 * s, cy - 84 * s, cx + 25 * s, cy - 60 * s), int(8 * s), fill=(200, 206, 224, A)); d.ellipse((cx - 82 * s, cy - 32 * s, cx - 58 * s, cy - 8 * s), fill=RED + (A,))
def unit(d, cx, cy, s, a, col=RED, name='EQUIPO'):
    A = int(255 * a)
    for k in (-1, 0, 1): d.line((cx + k * 50 * s, cy - 62 * s, cx + k * 50 * s, cy - 112 * s), fill=(200, 206, 224, A), width=int(12 * s))
    d.rounded_rectangle((cx - 100 * s, cy - 64 * s, cx + 100 * s, cy + 64 * s), int(20 * s), fill=(28, 33, 54, A), outline=col + (A,), width=int(8 * s))
    d.text((cx, cy + 4 * s), name, font=T(int(42 * s)), fill=(255, 255, 255, A), anchor='mm')
def monitor(d, a, t, ok=True):
    A = int(255 * a)
    d.rounded_rectangle((712, 815, 905, 1045), 28, fill=(250, 250, 252, A), outline=RED + (A,), width=8)
    d.polygon([(780, 853), (780, 927), (848, 890)], fill=RED + (A,)); d.text((809, 968), 'EN', font=T(36), fill=(20, 22, 30, A), anchor='mm'); d.text((809, 1006), 'DIRECTO', font=T(36), fill=(20, 22, 30, A), anchor='mm')
def nets(d, t, a, broken=0.0, boost=0.0, grow=lambda k: 1.0, mon=0.0, k0=1):
    hub = (640, 930)
    for k, (n, c, w) in enumerate(NETS):
        g = grow(k) * a
        if g <= 0: continue
        y = 610 + k * 160; bad = broken if k == k0 else 0
        col = tuple(int(c[i] + (RED[i] - c[i]) * bad) for i in range(3))
        lw = int((14 + 34 * w) * (1 + .45 * boost * (k != k0)) * (1 - .45 * bad))
        pts = [bez((330, y), hub, i / 40) for i in range(41)]
        lim = 41 if bad < .3 else int(41 * .42)
        segs = [pts[:lim]] + ([pts[int(41 * .62):]] if bad >= .3 else [])
        for j, sg in enumerate(segs): d.line(sg, fill=col + (int(255 * g * (1 if j == 0 else .35)),), width=lw, joint='curve')
        if bad < .3:
            m = int(2 + 5 * w)
            for j in range(m):
                q = bez((330, y), hub, (t * .9 + j / m) % 1); d.ellipse((q[0] - 7, q[1] - 7, q[0] + 7, q[1] + 7), fill=(255, 255, 255, int(240 * g)))
        else: q = pts[int(41 * .52)]; cross(d, q[0], q[1], 30, g * bad, 13)
        d.rounded_rectangle((90, y - 44, 335, y + 44), 22, fill=(20, 24, 40, int(255 * g)), outline=col + (int(255 * g),), width=6)
        d.text((212, y), n, font=T(40), fill=(255, 255, 255, int(255 * g)), anchor='mm')
    if mon > 0:
        d.rounded_rectangle((600, 895, 760, 965), 30, fill=RED + (int(255 * mon * a),)); monitor(d, mon * a, t)

def stamp():
    im = Image.new('RGBA', (780, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, 770, 310), 36, fill=(20, 16, 26, 255), outline=YEL + (255,), width=14)
    d.text((390, 98), 'LA RESPUESTA', font=T(78), fill=YEL + (255,), anchor='mm'); d.text((390, 210), 'AL FINAL', font=T(120), fill=(255, 255, 255, 255), anchor='mm')
    return im
STAMP = stamp()
def two(d, y, s1, c1, s2, c2, a, z1=88, z2=88): text_c(d, y, s1, T(z1), c1, a); text_c(d, y + z1 + 6, s2, T(z2), c2, a)

def graphics(ov, t):
    d = ImageDraw.Draw(ov)
    if t < T_NOES:   # gancho: el reportero no contesta
        two(d, 305, '¿POR QUÉ TARDAN', WHITE, 'EN CONTESTAR?', RED, 1, 84, 84)
        d = duo(ov, t, 1, t < T_TARDAN + .2, False)
        bub(d, X0 + 280, Y1 + 160, '¿Qué ha pasado?', fade(t, .15, .35))
        b = fade(t, T_TARDAN - .3, T_TARDAN)
        bub(d, X0 + 290, Y2 + 150, '            ', b)
        for k in range(3):
            r = 9 + 5 * max(0, math.sin(t * 6 - k * .9)); x = X0 + 353 + k * 38
            if b > 0: d.ellipse((x - r, Y2 + 150 - r, x + r, Y2 + 150 + r), fill=(20, 22, 30, int(255 * b)))
        watch(d, X0 + 640, Y2 + 190, 84, max(0, t - .5) / 3.6, YEL, fade(t, .3, .55))
    elif t < T_PRIMERO:   # ¿en blanco? → al final
        a = win(t, T_NOES, T_PRIMERO - .05)
        two(d, 330, '¿SE HA QUEDADO', WHITE, 'EN BLANCO?', YEL, a, 90, 104)
        im = street(t, False).resize((int(PW * 1), int(PH * 1))); big = im.crop((0, 0, 400, PH)).resize((755, 585), Image.LANCZOS)
        m = Image.new('L', big.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 754, 584), 40, fill=int(255 * a)); lay = Image.new('RGBA', big.size, (0, 0, 0, 0)); lay.paste(big, (0, 0), m); ov.alpha_composite(lay, (CX - 377, 640)); d = ImageDraw.Draw(ov)
        for k in range(3): d.text((640 + k * 85, 760 - k * 30 + 12 * math.sin(t * 5 + k)), '?', font=T(110 + 20 * k), fill=(255, 255, 255, int(255 * a * fade(t, T_NOES + .2 + k * .15, T_NOES + .35 + k * .15))), anchor='mm')
        cross(d, CX, 500 - 20, 110, fade(t, T_DECIR, T_DECIR + .15) * a * (t < T_TELO), 26)
        if t > T_TELO: put(ov, STAMP, CX, 940, a, 1 + .8 * (1 - ease((t - T_TELO) / .22)), 7)
    elif t < T_LA:   # sin camión
        a = win(t, T_PRIMERO, T_LA - .05)
        two(d, 340, '¿CÓMO SALEN', WHITE, 'EN DIRECTO?', RED, fade(t, T_PRIMERO, T_PRIMERO + .2) * a, 100, 100)
        s = fade(t, T_SIN - .35, T_SIN)
        if t < T_SIN: 
            k = (1 - s) * a; camera(d, CX - 10, 900, 2.0, k); text_c(d, 1120, 'EN DIRECTO', T(60), WHITE, k)
        x = CX + 900 * (1 - s)
        if s > 0:
            truck(d, x, 990, a); cross(d, CX, 940, 230, fade(t, T_CAMION + .1, T_CAMION + .3) * a, 34)
            if t > T_CAMION + .35: text_scaled(ov, 1230, 'SIN CAMIÓN', 110, YEL, pop(t, T_CAMION + .35, .3), a)
    elif t < T_YSI:   # cámara → equipo → red móvil → varias
        a = win(t, T_LA, T_YSI - .05)
        e1 = fade(t, T_COMO2 - .1, T_COMO2 + .1); e2 = fade(t, T_PERO - .1, T_PERO + .1)
        z = a * (1 - e1)
        if z > 0:
            if t < T_ENVIA: two(d, 330, 'LA CÁMARA VA A UN', WHITE, 'EQUIPO PEQUEÑO', RED, z, 72, 92)
            else: two(d, 330, 'Y SALE POR LA', WHITE, 'RED MÓVIL', CYAN, z, 78, 104)
            b = fade(t, T_EQUIPO - .4, T_EQUIPO - .1) * z; c = fade(t, T_ENVIA, T_ENVIA + .3) * z
            d.line((250, 780, 250, 1010, 330, 1010), fill=(200, 206, 224, int(255 * b)), width=14, joint='curve')
            for k in range(3):
                u = (t * 1.1 + k / 3) % 1; q = (250, 800 + 210 * u * 1.35) if u < .74 else (250 + 80 * (u - .74) / .26, 1010); d.ellipse((q[0] - 10, q[1] - 10, q[0] + 10, q[1] + 10), fill=RED + (int(255 * b),))
            camera(d, 255, 700, 1.45, fade(t, T_LA, T_LA + .2) * z)
            unit(d, 440, 1010, 1.15 * max(.1, pop(t, T_EQUIPO - .3, .35)), b)
            for k in range(5):
                u = (t * 1.0 + k / 5) % 1; q = (560 + 190 * u, 960 - 250 * u); d.ellipse((q[0] - 12, q[1] - 12, q[0] + 12, q[1] + 12), fill=CYAN + (int(255 * c * math.sin(math.pi * u)),))
            tower(d, 770, 690, 480, CYAN, c, t)
        z = a * e1 * (1 - e2)
        if z > 0:
            two(d, 330, 'COMO TU', WHITE, 'TELÉFONO…', CYAN, z, 92, 104)
            d.rounded_rectangle((360, 640, 622, 1130), 44, fill=(12, 14, 26, int(255 * z)), outline=(200, 206, 224, int(255 * z)), width=9)
            for k in range(4): d.rounded_rectangle((CX - 92 + k * 48, 890 - 50 - k * 38, CX - 56 + k * 48, 890), 8, fill=CYAN + (int(255 * z),))
            text_c(d, 960, '1 RED', T(64), WHITE, z)
        z = a * e2
        if z > 0:
            two(d, 330, 'NO POR UNA', WHITE, 'SOLA RED', RED, z, 92, 112)
            nets(d, t, z, grow=lambda k: fade(t, T_PERO + .05 + k * .16, T_PERO + .25 + k * .16))
    elif t < T_ESP0:   # se cae una → las demás siguen
        if t < T_MOVI:
            a = win(t, T_YSI, T_MOVI - .02, .15); two(d, 330, '¿Y SI UNA', WHITE, 'SE CAE?', RED, a, 92, 112)
            nets(d, t, 1, broken=fade(t, T_CAE - .05, T_CAE + .2))
        else:
            a = win(t, T_MOVI, T_ESP0 - .05); e = fade(t, T_SI2 - .1, T_SI2 + .1)
            two(d, 330, 'MOVILIVE UNE', RED, 'VARIAS A LA VEZ', WHITE, a * (1 - e), 100, 86); two(d, 330, 'SI UNA FALLA,', WHITE, 'LAS DEMÁS SIGUEN', GREEN, a * e, 84, 84)
            nets(d, t, 1 - fade(t, T_ESP0 - .3, T_ESP0 - .05), broken=fade(t, T_FALLA - .05, T_FALLA + .15) if t > T_SI2 else 1 - fade(t, T_MOVI, T_MOVI + .25), boost=fade(t, T_DEMAS, T_DEMAS + .4), mon=fade(t, T_MOVI + .3, T_MOVI + .6), k0=3 if t > T_SI2 else 1)
    elif t < T_LENTO:   # ¿y la espera? es el equipo
        a = win(t, T_ESP0, T_LENTO - .05); e = fade(t, T_ESEQ - .08, T_ESEQ + .08)
        z = a * (1 - e)
        if z > 0:
            if t < T_NOREP: two(d, 305, '¿Y LA', WHITE, 'ESPERA?', YEL, z, 80, 96)
            else: two(d, 305, 'NO ES EL', WHITE, 'REPORTERO', CYAN, z, 80, 96)
            d = duo(ov, t, z, False, False); bub(d, X0 + 280, Y1 + 160, '¿Me oyes?', z)
            watch(d, X0 + 640, Y2 + 190, 84, (t - T_ESP0) / 2.4, YEL, z)
            if t > T_NOREP: check(d, X0 + 420, Y2 + 180, 62 * pop(t, T_NOREP + .3, .3), z)
        if e > 0:
            unit(d, CX, 1020, 2.2 * max(.1, pop(t, T_ESEQ, .35)), a * e, RED); two(d, 420, 'ES EL', WHITE, 'EQUIPO', RED, a * e, 110, 170)
            watch(d, CX + 270, 1200, 90, (t - T_ESEQ) * .8, YEL, a * e)
    elif t < T_MOVI2:   # equipo lento: pregunta y respuesta van despacio
        a = win(t, T_LENTO, T_MOVI2 - .05); r = t >= T_RESP
        if t < T_PREG - .2: two(d, 305, 'CON UN', WHITE, 'EQUIPO LENTO…', YEL, a, 80, 92)
        elif not r: two(d, 305, 'LA PREGUNTA', WHITE, 'LLEGA TARDE', YEL, a, 84, 92)
        else: two(d, 305, 'Y LA RESPUESTA', WHITE, 'MÁS TARDE AÚN', RED, a, 80, 88)
        d = duo(ov, t, a, t < T_LENTO + .6, r and t < T_VUELVE + .2, YEL); track(d, a, YEL, t, r)
        watch(d, X0 + 640, Y2 + 190, 84, (t - T_LENTO) / (T_MOVI2 - T_LENTO), RED if r else YEL, a)
        u = (t - T_LENTO - .3) / (T_TARDE + .2 - T_LENTO - .3) if not r else (t - T_RESP) / (T_TARDE2 + .4 - T_RESP)
        u = max(0, min(1, u)); y0, y1 = Y1 + PH - 30, Y2 + 40
        pill(d, y0 + (y1 - y0) * u if not r else y1 - (y1 - y0) * u, 'PREGUNTA' if not r else 'RESPUESTA', (190, 130, 0) if not r else RED, a, r)
    elif t < T_MANDA:   # Movilive: bajo retardo
        a = win(t, T_MOVI2, T_MANDA - .05); q = t >= T_PREG2; c = t >= T_CONT2
        if not q: two(d, 305, 'MOVILIVE', RED, 'BAJO RETARDO', GREEN, a, 92, 92)
        else: text_c(d, 340, 'PREGUNTAN…', T(92), WHITE, a * (1 - .0)) if not c else two(d, 305, 'PREGUNTAN…', WHITE, 'Y CONTESTA', GREEN, a, 80, 100)
        d = duo(ov, t, a, q and not c, c, GREEN); track(d, a, GREEN, t, c); y0, y1 = Y1 + PH - 30, Y2 + 40
        if q and not c: bub(d, X0 + 280, Y1 + 160, '¿Qué ha pasado?', a)
        if c: bub(d, X0 + 290, Y2 + 150, '¡Te cuento!', a * fade(t, T_CONT2, T_CONT2 + .15))
        if not q:
            for k in range(3):
                u = (t * 1.8 + k / 3) % 1; y = y0 + (y1 - y0) * u; d.ellipse((CX - 14, y - 14, CX + 14, y + 14), fill=(255, 255, 255, int(255 * a)))
        else:
            u = max(0, min(1, (t - (T_CONT2 if c else T_PREG2)) / .35)); pill(d, y1 - (y1 - y0) * u if c else y0 + (y1 - y0) * u, 'RESPUESTA' if c else 'PREGUNTA', (20, 150, 80), a, c)
        watch(d, X0 + 705, Y2 + 215, 62, .06 + .02 * math.sin(t * 3), GREEN, a)
    elif t < CL0:   # mándaselo + comenta DIRECTO
        a = 1 - fade(t, CL0 - .25, CL0)
        sc = pop(t, T_MANDA, .35)
        if sc > 0:
            x, y, r = CX, 560, 150 * sc
            d.polygon([(x - r, y), (x + r, y - r * .8), (x + r * .2, y + r * .8)], fill=CYAN + (int(255 * a),))
            d.polygon([(x - r * .1, y + r * .1), (x + r, y - r * .8), (x + r * .05, y + r * .45)], fill=(30, 120, 200, int(255 * a)))
        text_c(d, 780, 'Mándaselo a ese periodista', font(BLK, 62), WHITE, fade(t, T_MANDA, T_MANDA + .25) * a)
        text_c(d, 880, 'que sale en directo', font(BLK, 72), CYAN, fade(t, T_MANDA + .8, T_MANDA + 1.05) * a)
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
    if caps and T_NOES - 0.06 <= t < VOICE_END + 0.3: draw_caps(dt, t)
    if t < CL0 - 0.1: top.alpha_composite(LOGO_SMALL, (CX - LOGO_SMALL.width // 2, 226))
    img.alpha_composite(top)
    return img.convert('RGB')

def cover():
    img = BG.copy(); ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    ov.alpha_composite(LOGO_SMALL, (CX - LOGO_SMALL.width // 2, 226))
    text_c(d, 315, '¿POR QUÉ', T(150), WHITE); text_c(d, 480, 'TARDA?', T(208), RED)
    text_c(d, 760, 'No es el reportero…', T(78), YEL)
    big = street(.5, False).resize((int(PW * 1.0), int(PH * 1.0)))
    im = big.crop((0, 0, 560, PH)).resize((810, 448), Image.LANCZOS); m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 809, 447), 40, fill=255)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); lay.paste(im, (0, 0), m); ov.alpha_composite(lay, (X0, 910)); d.rounded_rectangle((X0, 910, X0 + 810, 1358), 40, outline=(110, 130, 180, 255), width=7)
    watch(d, 700, 1165, 130, .7, YEL, 1)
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
