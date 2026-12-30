"""Flipa3D — reel de presentación v2 (cubo con bracitos y patitas) (1080x1920, 30 fps).
El cubo Flipa salta por la pantalla, títulos animados, fotos de productos y
subtítulos palabra por palabra. Audio: mezcla v3 de ElevenLabs (voz +0,3 s).
Uso: python3 flipa_presentacion_v1.py salida.mp4 [audio.mp3]
     python3 flipa_presentacion_v1.py prev 1,5,9   (fotogramas de prueba)
"""
import json, math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

W, H, FPS = 1080, 1920, 30
TOTAL = 46.0
VOFF = 0.3
BASE = '/home/claude/flipa3d/'
FOT = BASE + 'fotos/WhatsApp Image 2026-12-27 at 23.29.12'

CREAM = (255, 246, 232)
YEL = (255, 201, 60)
COR = (255, 90, 60)
COR2 = (217, 67, 42)
NAVY = (30, 35, 64)
TURQ = (38, 196, 180)
WHITE = (255, 255, 255)

def font(sz, wght='Bold'):
    f = ImageFont.truetype(BASE + 'fonts/Fredoka.ttf', sz)
    f.set_variation_by_name(wght)
    return f
F_T1 = font(104); F_T2 = font(78); F_T3 = font(60, 'SemiBold'); F_CAP = font(66, 'SemiBold')
F_CHIP = font(50, 'SemiBold'); F_BIG = font(150); F_SM = font(44, 'Medium')

# ---------- utilidades de animación ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def fade(t, a, b): return ease((t - a) / max(1e-6, b - a))
def elastic(t):
    t = clamp(t)
    if t in (0, 1): return t
    return 1 + 2 ** (-10 * t) * math.sin((t - 0.075) * 2 * math.pi / 0.3)
def pop(t, t0, d=0.45): return elastic((t - t0) / d) if t >= t0 else 0.0
def back_out(t):
    t = clamp(t); c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

# ---------- fotos ----------
def load_photo(idx, framed):
    p = FOT + (f' ({idx}).jpeg' if idx else '.jpeg')
    im = ImageOps.exif_transpose(Image.open(p)).convert('RGB')
    if framed:
        im = im.crop((32, 232, 868, 1075))
    else:
        w, h = im.size; s = min(w, h)
        im = im.crop(((w - s) // 2, int(h * 0.30), (w - s) // 2 + s, int(h * 0.30) + s))
    return im
PH = {
    'letraA': load_photo(1, True), 'lampara': load_photo(2, True), 'organizador': load_photo(3, True),
    'llaveros': load_photo(4, True), 'soporte_logo': load_photo(5, True), 'comedero': load_photo(6, False),
    'maceta': load_photo(7, False), 'cartel': load_photo(8, False), 'soporte_movil': load_photo(9, False),
    'letraC': load_photo(0, True),
}
_card_cache = {}
def card(name, size):
    key = (name, size)
    if key in _card_cache: return _card_cache[key]
    im = PH[name].resize((size, size), Image.LANCZOS)
    pad = 16; tot = size + pad * 2
    c = Image.new('RGBA', (tot + 40, tot + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((24, 30, 24 + tot, 30 + tot), 46, fill=(30, 35, 64, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    c.alpha_composite(sh)
    ImageDraw.Draw(c).rounded_rectangle((20, 20, 20 + tot, 20 + tot), 46, fill=WHITE)
    m = Image.new('L', (size, size), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), 32, fill=255)
    c.paste(im, (20 + pad, 20 + pad), m)
    _card_cache[key] = c
    return c

def paste_center(dst, im, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01: return
    if scale != 1.0:
        im = im.resize((max(2, int(im.width * scale)), max(2, int(im.height * scale))), Image.BILINEAR)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        a = im.getchannel('A').point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    dst.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

# ---------- cubo Flipa ----------
def _bez(p0, p1, p2, n=16):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]

def draw_limbs(d, k, ox, oy, limbs, front):
    """Bracitos y patitas estilo dibujo animado (manguera de goma)."""
    if not limbs: return
    Q = lambda x, y: (ox + x * k, oy + y * k)
    lw = int(5 * k)
    def limb(sx, sy, ex, ey, bend, end):
        mx, my = (sx + ex) / 2, (sy + ey) / 2
        dx, dy = ex - sx, ey - sy; L = math.hypot(dx, dy) or 1
        cx, cy = mx - dy / L * bend, my + dx / L * bend
        pts = [Q(*p) for p in _bez((sx, sy), (cx, cy), (ex, ey))]
        d.line(pts, fill=NAVY, width=lw, joint='curve')
        if end == 'glove':
            r = 7 * k; gx, gy = Q(ex, ey)
            d.ellipse((gx - r, gy - r, gx + r, gy + r), fill=WHITE, outline=NAVY, width=int(2.2 * k))
        else:
            gx, gy = Q(ex, ey); dirx = 1 if end == 'shoeR' else -1
            d.ellipse((gx - 9 * k + dirx * 3 * k, gy - 5 * k, gx + 9 * k + dirx * 3 * k, gy + 5 * k), fill=NAVY)
            d.ellipse((gx - 6 * k + dirx * 5 * k, gy - 4 * k, gx + 2 * k + dirx * 5 * k, gy - 1 * k), fill=(90, 96, 130))
    if not front:
        # patitas (detrás del cubo, salen de abajo)
        lg = limbs.get('legs', 1.0); kick = limbs.get('kick', 0.0)
        limb(38, 106, 32 - kick * 6, 106 + 26 * lg, 6 * (1.2 - lg) + kick * 4, 'shoeL')
        limb(82, 106, 88 + kick * 6, 106 + 26 * lg, -6 * (1.2 - lg) - kick * 4, 'shoeR')
    else:
        aL = math.radians(limbs.get('armL', -40)); aR = math.radians(limbs.get('armR', -40))
        L = 30
        limb(11, 60, 11 - L * math.cos(aL), 60 - L * math.sin(aL), 8, 'glove')
        limb(109, 60, 109 + L * math.cos(aR), 60 - L * math.sin(aR), -8, 'glove')

def draw_cube(size, mouth=0.0, wink=False, look=0.0, blink=False, limbs=None):
    """Cubo isométrico del logo con cara. size = ancho aproximado en px."""
    S = 2; k = size * S / 120.0
    mx_, my_ = (40, 5) if limbs else (5, 5)
    im = Image.new('RGBA', (int((120 + 2 * mx_) * k), int((140 + (40 if limbs else 0)) * k)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    o = 5 * k; ox = mx_ * k
    draw_limbs(d, k, ox, o, limbs, False)
    P = lambda pts: [(ox + x * k, o + y * k) for x, y in pts]
    d.polygon(P([(60, 5), (110, 32), (60, 59), (10, 32)]), fill=YEL)
    d.polygon(P([(10, 32), (60, 59), (60, 120), (10, 93)]), fill=COR)
    d.polygon(P([(110, 32), (60, 59), (60, 120), (110, 93)]), fill=COR2)
    lx = look * 3
    # ojo izquierdo (redondo, parpadea)
    ex, ey = ox + (26 + lx) * k, o + 62 * k
    if blink:
        d.line([(ex - 5 * k, ey), (ex + 5 * k, ey)], fill=NAVY, width=int(4 * k))
    else:
        d.ellipse((ex - 5 * k, ey - 5 * k, ex + 5 * k, ey + 5 * k), fill=NAVY)
    # ojo derecho (guiño o abierto)
    if wink or blink:
        d.line(P([(38 + lx, 68), (50 + lx, 72)]), fill=NAVY, width=int(5 * k))
    else:
        cx2, cy2 = ox + (44 + lx) * k, o + 70 * k
        d.ellipse((cx2 - 5 * k, cy2 - 5 * k, cx2 + 5 * k, cy2 + 5 * k), fill=NAVY)
    # boca: sonrisa que se abre al hablar
    if mouth < 0.08:
        pts = []
        for i in range(21):
            t = i / 20
            x = (1 - t) ** 2 * 22 + 2 * (1 - t) * t * 34 + t * t * 50
            y = (1 - t) ** 2 * 80 + 2 * (1 - t) * t * 94 + t * t * 88
            pts.append((ox + (x + lx) * k, o + y * k))
        d.line(pts, fill=NAVY, width=int(5 * k), joint='curve')
    else:
        top, bot = [], []
        for i in range(21):
            t = i / 20
            x = 22 + 28 * t
            yt = 80 + 8 * t - 6 * math.sin(math.pi * t) * (1 - mouth)
            yb = 80 + 8 * t + (8 + 10 * mouth) * math.sin(math.pi * t)
            top.append((ox + (x + lx) * k, o + yt * k)); bot.append((ox + (x + lx) * k, o + yb * k))
        d.polygon(top + bot[::-1], fill=NAVY)
        # lengua
        mx, my = ox + (36 + lx) * k, o + (90 + 6 * mouth) * k
        d.ellipse((mx - 6 * k, my - 3 * k * mouth - 1, mx + 6 * k, my + 4 * k * mouth + 1), fill=(255, 140, 150))
    draw_limbs(d, k, ox, o, limbs, True)
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)

# palabras para la boca y los subtítulos
WRAW = json.load(open(BASE + 'words_flipa_v1.json'))
WORDS = []; intag = False
for w, s, e in WRAW:
    if not w: continue
    if w.startswith('['): intag = True
    if intag:
        if w.endswith(']'): intag = False
        continue
    WORDS.append([w, s + VOFF, e + VOFF])

def talking(t):
    for w, s, e in WORDS:
        if s - 0.02 <= t <= e + 0.02: return True
    return False

# trayectoria del cubo: (tiempo, x, y, tamaño, rotación)
KEYS = [
    (0.00, 540, 1000, 0, 0), (0.45, 540, 1000, 400, 0), (4.0, 540, 1000, 400, 0),
    (4.5, 200, 330, 190, -8), (7.6, 200, 330, 190, -8),
    (8.0, 880, 330, 170, 8), (11.0, 880, 330, 170, 8),
    (11.4, 190, 330, 170, -8), (18.2, 190, 330, 170, -8),
    (18.6, 880, 330, 170, 8), (22.9, 880, 330, 170, 8),
    (23.3, 540, 1060, 360, 0), (26.5, 540, 1060, 360, 0),
    (26.9, 840, 360, 200, 6), (28.8, 840, 360, 200, 6),
    (29.2, 190, 330, 170, -8), (33.8, 190, 330, 170, -8),
    (34.2, 540, 980, 360, 0), (36.8, 540, 980, 360, 0),
    (37.2, 540, 760, 300, 0), (38.6, 540, 760, 300, 0),
    (39.0, 540, 560, 280, 0), (44.25, 540, 560, 280, 0),
    (45.0, 540, -400, 280, 0), (46.0, 540, -400, 280, 0),
]
def cube_state(t):
    for i in range(len(KEYS) - 1):
        a, b = KEYS[i], KEYS[i + 1]
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0])
            moving = (a[1], a[2]) != (b[1], b[2])
            if moving:
                ue = ease(u)
                x = a[1] + (b[1] - a[1]) * ue
                y = a[2] + (b[2] - a[2]) * ue - math.sin(math.pi * u) * 260  # salto en arco
                s = a[3] + (b[3] - a[3]) * ue
                r = a[4] + (b[4] - a[4]) * ue + math.sin(math.pi * u) * 20
                return x, y, s, r, 'air', u
            s = a[3] + (b[3] - a[3]) * (elastic(u * (b[0] - a[0]) / 0.45) if a[3] == 0 else 1)
            return a[1], a[2], s, a[4], 'ground', u
    return KEYS[-1][1], KEYS[-1][2], KEYS[-1][3], 0, 'ground', 1

def render_cube(ov, t):
    x, y, s, r, mode, u = cube_state(t)
    if s < 5: return
    sx = sy = 1.0
    if mode == 'ground':
        # pequeños saltitos en el sitio, con aplastamiento al tocar suelo
        ph = (t * 1.6) % 1.0
        hop = math.sin(ph * math.pi) ** 2
        y0 = y
        y -= hop * s * 0.18
        if ph < 0.12 or ph > 0.92:
            sq = 1 - abs(((ph + 0.08) % 1.0) - 0.1) / 0.1
            sx, sy = 1 + 0.12 * sq, 1 - 0.12 * sq
    else:
        sx, sy = 1 - 0.08 * math.sin(math.pi * u), 1 + 0.12 * math.sin(math.pi * u)
    mouth = (0.45 + 0.55 * abs(math.sin(t * 2 * math.pi * 4.2))) if talking(t) else 0.0
    wink = (t % 3.7) < 0.35
    blink = (t % 4.9) > 4.75
    look = math.sin(t * 0.9) * 0.6
    if 23.2 < t < 26.4:  # secreto: mira de reojo
        look = -1.0
    tk = talking(t)
    if mode == 'air':
        limbs = {'armL': 55, 'armR': 55, 'legs': 0.55, 'kick': 1.0}   # brazos arriba, patitas encogidas
    else:
        ph = (t * 1.6) % 1.0
        legs = 1.0 - 0.35 * max(0.0, 1 - abs(ph - 0.0) / 0.12) - 0.35 * max(0.0, 1 - abs(ph - 1.0) / 0.12)
        armR = (35 + 35 * math.sin(t * 9)) if tk else (-35 + 12 * math.sin(t * 2.4))   # saluda al hablar
        armL = (-20 + 25 * math.sin(t * 4.5 + 1)) if tk else (-40 + 10 * math.sin(t * 2.1))
        if 23.2 < t < 26.4:   # secreto: mano en la boca
            armR = 25 + 6 * math.sin(t * 5)
        if 44.0 < t < 44.3:
            armL = armR = 60
        limbs = {'armL': armL, 'armR': armR, 'legs': legs, 'kick': 0.25 * math.sin(t * 6) if tk else 0.0}
    im = draw_cube(int(s), mouth, wink, look, blink and not wink, limbs)
    im = im.resize((max(2, int(im.width * sx)), max(2, int(im.height * sy))), Image.BILINEAR)
    # sombra en el suelo
    if mode == 'ground' and y > 0:
        sh = Image.new('RGBA', (int(s * 1.0), int(s * 0.22)), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse((0, 0, sh.width - 1, sh.height - 1), fill=(30, 35, 64, 50))
        ov.alpha_composite(sh, (int(x - sh.width / 2), int(y0 + s * 0.36)))
    paste_center(ov, im, x, y, 1.0, r)

# ---------- fondo ----------
rng = np.random.default_rng(4)
DOTS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(6, 16), [YEL, COR, TURQ][i % 3], rng.uniform(15, 40))
        for i in range(36)]
def background(t):
    img = Image.new('RGBA', (W, H), CREAM + (255,)); d = ImageDraw.Draw(img)
    # rayas diagonales suaves
    off = (t * 40) % 160
    for i in range(-20, 20):
        x0 = i * 160 + off
        d.polygon([(x0, 0), (x0 + 60, 0), (x0 + 60 - H * 0.35, H), (x0 - H * 0.35, H)], fill=(255, 240, 220, 255))
    for x, y, r, c, sp in DOTS:
        yy = (y - t * sp) % (H + 40) - 20
        d.ellipse((x - r, yy - r, x + r, yy + r), fill=c + (70,))
    return img

# ---------- textos ----------
def text_w(d, s, f): return d.textlength(s, font=f)
def pill_text(ov, s, f, cx, cy, fg, bg, scale=1.0, rot=0.0, padx=40, pady=22, radius=999):
    if scale <= 0.02: return
    tmp = Image.new('RGBA', (10, 10)); dd = ImageDraw.Draw(tmp)
    tw = text_w(dd, s, f); bb = f.getbbox(s); th = bb[3] - bb[1]
    im = Image.new('RGBA', (int(tw + padx * 2 + 20), int(th + pady * 2 + 26)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if bg is not None:
        d.rounded_rectangle((6, 12, im.width - 6, im.height - 2), min(radius, im.height // 2), fill=(30, 35, 64, 60))
        d.rounded_rectangle((0, 0, im.width - 12, im.height - 14), min(radius, im.height // 2), fill=bg)
    d.text(((im.width - 12) / 2, (im.height - 14) / 2), s, font=f, fill=fg, anchor='mm')
    paste_center(ov, im, cx, cy, scale, rot)

def title(ov, t, t0, lines, y, t1=None):
    """lines: [(texto, fuente, fg, bg, rot)] con retardo escalonado."""
    if t < t0 or (t1 is not None and t > t1 + 0.25): return
    out = 1.0 if t1 is None else 1 - fade(t, t1, t1 + 0.25)
    yy = y
    for k, (s, f, fg, bg, rot) in enumerate(lines):
        sc = pop(t, t0 + k * 0.18) * out
        pill_text(ov, s, f, 540, yy, fg, bg, sc, rot)
        yy += f.size + 70

def product(ov, t, name, t0, t1, cx, cy, size, rot, label=None):
    if t < t0 or t > t1 + 0.3: return
    sc = pop(t, t0, 0.5) * (1 - fade(t, t1, t1 + 0.3))
    paste_center(ov, card(name, size), cx, cy + math.sin((t - t0) * 2.2) * 8, sc, rot + math.sin((t - t0) * 1.7) * 1.5)
    if label:
        pill_text(ov, label, F_CHIP, cx, cy + size / 2 + 70, WHITE, COR, pop(t, t0 + 0.2) * (1 - fade(t, t1, t1 + 0.3)), -rot / 2)

def stamp(ov, t, t0, t1, s, cx, cy, rot=-12):
    if t < t0 or t > t1 + 0.3: return
    sc = (2.2 - 1.2 * back_out((t - t0) / 0.25)) if t < t0 + 0.25 else 1.0
    a = 1 - fade(t, t1, t1 + 0.3)
    pill_text(ov, s, F_BIG, cx, cy, COR, None, sc * a, rot)
    # borde de sello
    if a > 0.05:
        tmp = Image.new('RGBA', (10, 10)); w = text_w(ImageDraw.Draw(tmp), s, F_BIG)
        box = Image.new('RGBA', (int(w + 80), 230), (0, 0, 0, 0))
        ImageDraw.Draw(box).rounded_rectangle((4, 4, box.width - 4, box.height - 4), 30, outline=COR + (255,), width=12)
        paste_center(ov, box, cx, cy, sc * a, rot)

# icono de impresión 3D: boquilla y capas que crecen
def printer_anim(ov, t, t0, t1, cx, cy):
    if t < t0 or t > t1 + 0.3: return
    a = 1 - fade(t, t1, t1 + 0.3); p = clamp((t - t0) / 1.4)
    d = ImageDraw.Draw(ov)
    n = int(14 * p); lw = 300; lh = 16
    for i in range(n):
        w = lw * (1 - 0.35 * (i / 14) ** 1.5)
        col = [COR, YEL, TURQ][i % 3]
        d.rounded_rectangle((cx - w / 2, cy - i * lh, cx + w / 2, cy - i * lh + lh - 3), 6, fill=col + (int(255 * a),))
    # boquilla
    nx = cx + math.sin(t * 14) * 120 * (1 - p * 0.3)
    ny = cy - n * lh - 50
    d.polygon([(nx - 40, ny - 70), (nx + 40, ny - 70), (nx + 14, ny), (nx - 14, ny)], fill=NAVY + (int(255 * a),))
    d.rectangle((nx - 60, ny - 110, nx + 60, ny - 70), fill=(70, 78, 110, int(255 * a)))

# pasos 1-2-3
def step(ov, t, t0, n, txt, y, icon):
    if t < t0: return
    sc = pop(t, t0)
    d = ImageDraw.Draw(ov)
    cx = 180
    r = 70 * sc
    if r > 2:
        d.ellipse((cx - r, y - r, cx + r, y + r), fill=[COR, YEL, TURQ][n - 1])
        d.text((cx, y), str(n), font=font(int(max(8, 80 * sc))), fill=WHITE if n != 2 else NAVY, anchor='mm')
    pill_text(ov, txt, F_T3, 610, y, NAVY, WHITE, sc)

# ---------- subtítulos ----------
def chunks(words, maxw=3, gap=0.35):
    out, cur = [], []
    for w in words:
        if cur and (len(cur) >= maxw or w[1] - cur[-1][2] > gap or cur[-1][0][-1] in '.,:;?!…'):
            out.append(cur); cur = []
        cur.append(w)
    if cur: out.append(cur)
    return out
CH = chunks(WORDS)
CAP_Y = 1500
def captions(ov, t):
    d = ImageDraw.Draw(ov)
    for ci, ch in enumerate(CH):
        t0 = ch[0][1] - 0.06
        nxt = CH[ci + 1][0][1] - 0.06 if ci + 1 < len(CH) else 1e9
        t1 = min(ch[-1][2] + 0.4, nxt)
        if not (t0 <= t < t1): continue
        ws = [w[0].replace('…', '') for w in ch]
        sp = text_w(d, ' ', F_CAP); wd = [text_w(d, w, F_CAP) for w in ws]
        tw = sum(wd) + sp * (len(ws) - 1); x = 540 - tw / 2
        sc = 0.9 + 0.1 * back_out((t - t0) / 0.15)
        d.rounded_rectangle((x - 30, CAP_Y - 14, x + tw + 30, CAP_Y + 84), 26, fill=(30, 35, 64, 225))
        for w, ww, wt in zip(ws, wd, ch):
            act = wt[1] - 0.03 <= t < wt[2] + 0.1
            d.text((x, CAP_Y), w, font=F_CAP, fill=(YEL if act else WHITE) + (255,))
            x += ww + sp
        return

# ---------- logo pequeño ----------
LOGO_CUBE = draw_cube(70)
def small_logo(ov, a=1.0):
    if a <= 0: return
    im = Image.new('RGBA', (360, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    im.alpha_composite(LOGO_CUBE, (0, 4))
    d.text((92, 55), 'flipa', font=font(64), fill=NAVY, anchor='lm')
    w = d.textlength('flipa', font=font(64))
    d.text((92 + w + 4, 55), '3D', font=font(64), fill=COR, anchor='lm')
    paste_center(ov, im, 540, 160, 1.0, 0, a)

# ---------- composición por tiempo ----------
def graphics(ov, t):
    # 0 — hola
    title(ov, t, 1.9, [('¡HOLA!', F_T1, NAVY, YEL, -4), ('SOY FLIPA', F_T1, WHITE, COR, 3)], 330, 4.1)
    if 2.9 <= t < 4.3:
        sc = pop(t, 2.9) * (1 - fade(t, 4.0, 4.3))
        im = Image.new('RGBA', (760, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.text((380, 100), 'flipa', font=F_BIG, fill=NAVY, anchor='rm')
        d.text((392, 100), '3D', font=F_BIG, fill=COR, anchor='lm')
        paste_center(ov, im, 540, 1345, sc)
    # 1 — qué hacemos
    title(ov, t, 4.4, [('PIEZAS EN 3D', F_T1, NAVY, YEL, -3), ('¡A TU MEDIDA!', F_T2, WHITE, COR, 3)], 560, 7.6)
    for k, (nm, x, y, r) in enumerate([('llaveros', 300, 1080, -6), ('lampara', 780, 1060, 5)]):
        product(ov, t, nm, 5.0 + k * 0.4, 7.5, x, y, 380, r)
    # 2 — regalos
    title(ov, t, 7.8, [('REGALOS', F_T2, WHITE, COR, -3), ('PERSONALIZADOS', F_T3, NAVY, YEL, 2)], 560, 10.9)
    product(ov, t, 'letraA', 8.2, 9.4, 540, 1050, 520, -4, 'Con tu nombre')
    product(ov, t, 'lampara', 9.4, 10.9, 540, 1050, 520, 4, 'Con tu foto')
    stamp(ov, t, 10.35, 10.95, '¡HECHO!', 540, 1050)
    # 3 — empresas
    title(ov, t, 11.4, [('PARA TU', F_T3, NAVY, YEL, -2), ('EMPRESA', F_T1, WHITE, NAVY, 2)], 560, 18.2)
    product(ov, t, 'soporte_logo', 12.2, 13.7, 540, 1060, 500, -3, 'Con tu logo')
    product(ov, t, 'organizador', 13.7, 14.9, 540, 1060, 500, 3, 'Regalos corporativos')
    product(ov, t, 'cartel', 14.9, 16.6, 540, 1060, 500, -3, 'Carteles y expositores')
    title(ov, t, 16.7, [('¡TODO LO QUE', F_T2, NAVY, YEL, -3), ('SE TE OCURRA!', F_T2, WHITE, COR, 3)], 1000, 18.2)
    # 4 — gustos
    title(ov, t, 18.5, [('LO QUE', F_T3, NAVY, YEL, -2), ('TE GUSTA', F_T1, WHITE, COR, 2)], 560, 22.9)
    product(ov, t, 'maceta', 19.6, 20.6, 540, 1060, 500, -4, 'Tu afición')
    product(ov, t, 'soporte_movil', 20.6, 21.8, 540, 1060, 500, 4, 'Tu estilo')
    product(ov, t, 'comedero', 21.8, 22.9, 540, 1060, 500, -3, '¡Tu mascota!')
    # 5 — pieza que falta
    title(ov, t, 23.9, [('¿TE FALTA', F_T1, NAVY, YEL, -3), ('UNA PIEZA?', F_T1, WHITE, COR, 3)], 360, 26.6)
    title(ov, t, 26.8, [('TE LA DISEÑAMOS', F_T3, WHITE, NAVY, -2), ('Y FABRICAMOS', F_T2, NAVY, YEL, 2)], 600, 28.8)
    printer_anim(ov, t, 26.9, 28.8, 540, 1240)
    # 6 — cómo funciona
    title(ov, t, 29.0, [('ASÍ DE FÁCIL', F_T2, WHITE, COR, -2)], 560, 33.8)
    if t < 34.1:
        a = 1 - fade(t, 33.8, 34.1)
        if a > 0.02:
            tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            step(tmp, t, 29.3, 1, 'Nos cuentas tu idea', 820, None)
            step(tmp, t, 30.6, 2, 'La hacemos realidad', 1020, None)
            step(tmp, t, 32.2, 3, '¡Te la enviamos a casa!', 1220, None)
            if t > 32.2:
                pill_text(tmp, 'Envíos a toda España', F_SM, 540, 1390, NAVY, None, pop(t, 32.6))
            if a < 1:
                tmp.putalpha(tmp.getchannel('A').point(lambda v: int(v * a)))
            ov.alpha_composite(tmp)
    # 7 — slogan
    title(ov, t, 34.0, [('DISEÑAMOS', F_T1, NAVY, YEL, -3), ('LO QUE', F_T2, WHITE, NAVY, 2), ('TE FLIPA', F_BIG, WHITE, COR, -2)], 330, 36.8)
    # 8 — pregunta
    title(ov, t, 36.9, [('Y a ti…', F_T2, NAVY, None, 0), ('¿qué te flipa hoy?', F_T2, NAVY, YEL, -3)], 1100, 38.6)
    # 9 — llamada a la acción
    if 38.7 <= t < 44.8:
        o = 1 - fade(t, 44.3, 44.7)
        if o <= 0: return
        tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ovv = ov; ov = tmp
        pill_text(ov, '¡Escríbenos!', F_T2, 540, 860, WHITE, COR, pop(t, 38.75), -3)
        pill_text(ov, 'Pregúntanos lo que quieras', F_CHIP, 540, 1000, NAVY, WHITE, pop(t, 39.4), 2)
        pill_text(ov, 'Síguenos', F_T3, 300, 1150, NAVY, YEL, pop(t, 40.9), -4)
        pill_text(ov, 'Suscríbete', F_T3, 780, 1150, WHITE, COR, pop(t, 41.7), 4)
        pill_text(ov, 'Compártelo', F_T3, 540, 1270, WHITE, TURQ, pop(t, 42.6), -2)
        pill_text(ov, '@flipa3d.es · flipa3d.com', F_SM, 540, 1395, NAVY, None, pop(t, 43.0))
        if o < 1: tmp.putalpha(tmp.getchannel('A').point(lambda v: int(v * o)))
        ovv.alpha_composite(tmp)

def frame(t):
    img = background(t)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    graphics(ov, t)
    render_cube(ov, t)
    small_logo(ov, fade(t, 4.2, 4.6) * (1 - fade(t, 44.5, 45.0)))
    if t >= 44.6:  # cierre: logo grande
        sc = pop(t, 44.6)
        im = Image.new('RGBA', (900, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        im.alpha_composite(draw_cube(230), (335, 0))
        d.text((450, 380), 'flipa', font=F_BIG, fill=NAVY, anchor='rm')
        d.text((462, 380), '3D', font=F_BIG, fill=COR, anchor='lm')
        d.text((450, 480), 'Diseñamos lo que te flipa', font=F_T3, fill=COR2, anchor='mm')
        paste_center(ov, im, 540, 760, sc)
    captions(ov, t)
    img.alpha_composite(ov)
    return img.convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1]
    if out == 'prev':
        for tt in [float(x) for x in sys.argv[2].split(',')]:
            frame(tt).save(BASE + f'prev_{tt:05.1f}.jpg', quality=85)
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out],
                         stdin=subprocess.PIPE)
    for n in range(int(TOTAL * FPS)):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
