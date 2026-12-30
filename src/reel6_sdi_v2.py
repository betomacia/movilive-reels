"""Reel 6 — Consejo: ¿problemas con tu cable SDI? (conector BNC, 75 ohmios, Belden, el SDI no avisa).
Gráficos propios (sin fotos), mismo estilo Movilive: logo arriba, subtítulos palabra a palabra, zona segura.
Voz: Bobby (ElevenLabs). Cierre: James (Movilive, video e internet allá donde vayas).
Uso: python3 reel6_sdi_v1.py salida.mp4 | prev ruta_base 1,5,9 | portada ruta.jpg
"""
import json, math, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
F = '/usr/share/fonts/opentype/inter/'
def font(n, s): return ImageFont.truetype(F + n, s)
RED = (226, 24, 32); WHITE = (240, 243, 248); GREEN = (40, 205, 115); CYAN = (60, 190, 255)
YEL = (255, 200, 40); STEEL = (196, 200, 210); GOLD = (232, 182, 70)
CX = 491                      # centro de la zona segura (x 75–908)
VOICE_END = 61.25
CL0 = 61.45                   # entra el cierre estándar (James, audio crudo)
CL_LEN = 7.47
TOTAL = CL0 + CL_LEN + 0.5

def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def fade(t, a, b): return ease((t - a) / max(1e-6, b - a))
def win(t, a, b, d=0.25): return fade(t, a, a + d) * (1 - fade(t, b - d, b))
def pop(t, a, d=0.35):
    x = (t - a) / d
    if x <= 0: return 0
    if x >= 1: return 1
    return ease(x / 0.6) * 1.12 if x < 0.6 else 1.12 - 0.12 * ease((x - 0.6) / 0.4)

f_hook = font('InterDisplay-Black.otf', 112); f_t1 = font('InterDisplay-Black.otf', 92)
f_t2 = font('InterDisplay-Bold.otf', 60); f_lab = font('InterDisplay-Bold.otf', 38)
f_mid = font('InterDisplay-Bold.otf', 70); f_sm = font('Inter-Medium.otf', 42)
f_chip = font('InterDisplay-Black.otf', 52); f_cap = font('InterDisplay-Bold.otf', 46)
f_num = font('InterDisplay-Black.otf', 150)

# ---------- fondo: azul noche con rejilla y viñeta ----------
def _bg():
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    r = np.sqrt((x - .46) ** 2 + ((y - .42) * 1.1) ** 2)
    base = np.stack([9 + 16 * (1 - r), 12 + 20 * (1 - r), 24 + 34 * (1 - r)], -1).clip(0, 255)
    im = Image.fromarray(base.astype(np.uint8)).convert('RGBA')
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for gx in range(0, W, 60): d.line((gx, 0, gx, H), fill=(120, 160, 255, 22))
    for gy in range(0, H, 60): d.line((0, gy, W, gy), fill=(120, 160, 255, 22))
    im.alpha_composite(g)
    return im
BG = _bg()

logo = Image.open('/home/claude/movilive-reels/ref/movilive_logo_v1.png').convert('RGBA')
LOGO_SMALL = logo.resize((int(logo.width * 66 / logo.height), 66), Image.LANCZOS)

def text_c(d, y, s, f, fill, a=1.0, cx=CX):
    if a <= 0: return
    w = d.textlength(s, font=f)
    d.text((cx - w / 2 + 3, y + 4), s, font=f, fill=(0, 0, 0, int(170 * a)))
    d.text((cx - w / 2, y), s, font=f, fill=tuple(int(c) for c in fill) + (int(255 * a),))

def text_scaled(ov, y, s, size, fill, sc, a=1.0, fname='InterDisplay-Black.otf', cx=CX):
    if a <= 0 or sc <= 0.01: return
    f = font(fname, max(8, int(size * sc)))
    text_c(ImageDraw.Draw(ov), y + size * (1 - sc) / 2, s, f, fill, a, cx=cx)

def chip(d, y, s, col, a, cx=CX):
    if a <= 0: return
    w = d.textlength(s, font=f_chip)
    d.rounded_rectangle((cx - w / 2 - 28, y, cx + w / 2 + 28, y + 80), 40, fill=tuple(col) + (int(235 * a),))
    d.text((cx - w / 2, y + 9), s, font=f_chip, fill=(255, 255, 255, int(255 * a)))

def panel(d, box, a, col=(14, 18, 32), out=None):
    if a <= 0: return
    d.rounded_rectangle(box, 30, fill=col + (int(225 * a),), outline=(out + (int(255 * a),)) if out else None, width=4)

def cross(d, cx, cy, r, a, w=16):
    if a <= 0: return
    c = RED + (int(255 * a),)
    d.line((cx - r, cy - r, cx + r, cy + r), fill=c, width=w); d.line((cx - r, cy + r, cx + r, cy - r), fill=c, width=w)

def check(d, cx, cy, r, a):
    if a <= 0: return
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GREEN + (int(255 * a),))
    d.line((cx - r * .45, cy, cx - r * .1, cy + r * .38, cx + r * .5, cy - r * .35), fill=(255, 255, 255, int(255 * a)), width=max(3, int(r * .22)), joint='curve')

# ---------- monitor con imagen e interferencias ----------
_rng = np.random.default_rng(7)
def _bars_img(w, h):
    cols = [(235, 235, 235), (235, 235, 20), (20, 235, 235), (20, 235, 20), (235, 20, 235), (235, 20, 20), (20, 20, 235)]
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    for i, c in enumerate(cols): d.rectangle((i * w / 7, 0, (i + 1) * w / 7, h * .72), fill=c)
    d.rectangle((0, h * .72, w, h), fill=(16, 16, 30))
    return np.asarray(im, np.float32)
SCR_W, SCR_H = 640, 360
BARS = _bars_img(SCR_W, SCR_H)
def screen_img(t, noise, black=0.0):
    a = BARS.copy()
    if noise > 0:
        n = int(6 + 30 * noise)
        rs = np.random.default_rng(int(t * 30))
        for _ in range(n):
            y = rs.integers(0, SCR_H); hh = rs.integers(2, 4 + int(26 * noise))
            sh = int(rs.integers(-80, 80) * noise)
            a[y:y + hh] = np.roll(a[y:y + hh], sh, axis=1) * rs.uniform(.4, 1.3)
        sn = rs.integers(0, 255, (SCR_H, SCR_W, 1)).astype(np.float32)
        a = a * (1 - .55 * noise) + sn * .55 * noise
        if noise > .5:   # bloques digitales (macrobloques)
            for _ in range(int(10 * noise)):
                x, y = rs.integers(0, SCR_W - 60), rs.integers(0, SCR_H - 40)
                a[y:y + 40, x:x + 60] = rs.integers(0, 255, 3)
    a = a * (1 - black)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')

def monitor(ov, cx, cy, t, noise, black=0.0, a=1.0, s=1.0):
    if a <= 0: return
    w, h = int(SCR_W * s), int(SCR_H * s)
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle((cx - w / 2 - 22, cy - h / 2 - 22, cx + w / 2 + 22, cy + h / 2 + 22), 22, fill=(30, 33, 42, int(255 * a)), outline=(90, 95, 110, int(255 * a)), width=4)
    d.rectangle((cx - 30, cy + h / 2 + 22, cx + 30, cy + h / 2 + 70), fill=(30, 33, 42, int(255 * a)))
    d.rounded_rectangle((cx - 130, cy + h / 2 + 66, cx + 130, cy + h / 2 + 86), 8, fill=(30, 33, 42, int(255 * a)))
    im = screen_img(t, noise, black)
    if s != 1: im = im.resize((w, h), Image.BILINEAR)
    if a < 1: im.putalpha(int(255 * a))
    ov.alpha_composite(im, (int(cx - w / 2), int(cy - h / 2)))

def cable(d, pts, a=1.0, w=30):
    d.line(pts, fill=(20, 20, 24, int(255 * a)), width=w, joint='curve')
    d.line(pts, fill=(70, 72, 82, int(255 * a)), width=max(2, w // 4), joint='curve')

def bnc_plug(d, x, y, a=1.0, s=1.0, ang_left=True):
    """Conector BNC macho mirando a la derecha, punta en (x, y)."""
    c = STEEL + (int(255 * a),)
    d.rounded_rectangle((x - 150 * s, y - 34 * s, x - 40 * s, y + 34 * s), int(10 * s), fill=c)
    d.rectangle((x - 40 * s, y - 26 * s, x, y + 26 * s), fill=(160, 165, 178, int(255 * a)))
    for k in range(4):
        xx = x - 140 * s + k * 26 * s
        d.line((xx, y - 34 * s, xx, y + 34 * s), fill=(130, 135, 148, int(255 * a)), width=max(1, int(3 * s)))
    d.rounded_rectangle((x - 230 * s, y - 22 * s, x - 150 * s, y + 22 * s), int(8 * s), fill=(40, 40, 46, int(255 * a)))

# ---------- corte del BNC hembra con laminillas ----------
def bnc_section(d, cx, cy, t, open_amt, pin_x, pin_r, pin_col=GOLD, wobble=0.0, a=1.0, label=None):
    """Corte del conector hembra (lado del equipo, a la derecha) y el pin macho que entra desde la izquierda.
    open_amt 0 = laminillas cerradas (aprietan), 1 = abiertas del todo."""
    if a <= 0: return
    A = int(255 * a)
    # cuerpo hembra
    d.rounded_rectangle((cx - 40, cy - 190, cx + 380, cy + 190), 26, fill=(60, 64, 78, A), outline=(140, 146, 160, A), width=5)
    d.rectangle((cx - 40, cy - 120, cx + 380, cy + 120), fill=(235, 235, 228, A))       # dieléctrico
    d.rectangle((cx + 170, cy - 22, cx + 380, cy + 22), fill=(200, 160, 70, A))          # contacto central
    # laminillas: dos dedos que parten del contacto y abrazan el pin
    base_x = cx + 175; tip_x = cx + 20
    gap = 10 + 46 * open_amt
    for sg in (-1, 1):
        y_b = cy + sg * 20; y_t = cy + sg * gap
        d.polygon([(base_x, y_b - 9), (tip_x, y_t - 9 * sg - 7), (tip_x, y_t + 7 - 9 * sg + 9 * sg), (base_x, y_b + 9)], fill=(214, 168, 72, A))
        d.line((base_x, y_b, tip_x, y_t), fill=(150, 112, 40, A), width=4)
    # pin macho
    wy = wobble * math.sin(t * 40) * 10
    d.rounded_rectangle((pin_x - 260, cy - pin_r + wy, pin_x, cy + pin_r + wy), int(pin_r), fill=pin_col + (A,), outline=(120, 90, 30, A), width=3)
    if label:
        f = font('InterDisplay-Black.otf', 44); w = d.textlength(label, font=f)
        d.text((cx + 170 - w / 2, cy + 210), label, font=f, fill=WHITE + (A,))

BNC_S = 1.75
def bnc_big(ov, t, open_amt, pin_x, pin_r, **kw):
    """Dibuja el corte del BNC en una capa y la amplía para que llene la zona segura."""
    lay = Image.new('RGBA', (480, 440), (0, 0, 0, 0))
    bnc_section(ImageDraw.Draw(lay), 60, 200, t, open_amt, pin_x - 300 + 60, pin_r, **kw)
    lay = lay.resize((int(480 * BNC_S), int(440 * BNC_S)), Image.LANCZOS)
    ov.alpha_composite(lay, (CX - lay.width // 2 + 20, 470))

# ---------- tarjetas de cable ----------
def cable_card(ov, d, y, t, t0, title, model, metres, maxm, col, sub):
    a = fade(t, t0, t0 + .3)
    if a <= 0: return
    sc = pop(t, t0, .35)
    panel(d, (CX - 400, y, CX + 400, y + 470), a, out=col)
    d.rounded_rectangle((CX - 360, y + 34, CX - 360 + d.textlength(title, font=f_chip) + 56, y + 114), 40, fill=col + (int(255 * a),))
    d.text((CX - 332, y + 43), title, font=f_chip, fill=(255, 255, 255, int(255 * a)))
    d.text((CX - 360, y + 140), sub, font=f_sm, fill=(200, 205, 220, int(255 * a)))
    d.text((CX - 360, y + 200), model, font=f_mid, fill=WHITE + (int(255 * a),))
    # barra de distancia
    k = fade(t, t0 + .6, t0 + 1.8)
    x0, x1, yb = CX - 360, CX + 360, y + 330
    d.rounded_rectangle((x0, yb, x1, yb + 44), 22, fill=(40, 44, 60, int(255 * a)))
    xe = x0 + (x1 - x0) * metres / maxm * k
    if xe > x0 + 44: d.rounded_rectangle((x0, yb, xe, yb + 44), 22, fill=col + (int(255 * a),))
    m = int(round(metres * k))
    f = font('InterDisplay-Black.otf', 60); s = f'≈ {m} m'
    d.text((x1 - d.textlength(s, font=f), yb + 60), s, font=f, fill=WHITE + (int(255 * a),))

# ---------- subtítulos ----------
WORDS = [w for w in json.load(open('/home/claude/movilive-reels/src/reel6_sdi_words.json')) if not (w[0].startswith('[') or w[0].endswith(']'))]
def chunks(words, maxw=3, gap=0.35):
    out, cur = [], []
    for w in words:
        if cur and (len(cur) >= maxw or w[1] - cur[-1][2] > gap or cur[-1][0][-1] in '.,:?!…'):
            out.append(cur); cur = []
        cur.append(w)
    if cur: out.append(cur)
    return out
CHUNKS = chunks(WORDS)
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

# ---------- escenas ----------
def graphics(ov, t):
    d = ImageDraw.Draw(ov)
    if t < 2.4:   # GANCHO
        chip(d, 320, 'CONSEJO DE DIRECTO', RED, fade(t, 0.0, 0.2))
        text_scaled(ov, 440, '¿PROBLEMAS', 118, WHITE, pop(t, 0.05, .3))
        text_scaled(ov, 570, 'CON TU CABLE', 118, WHITE, pop(t, 0.5, .3))
        text_scaled(ov, 700, 'SDI?', 190, RED, pop(t, 1.3, .3))
        noise = 0.15 + 0.85 * (0.5 + 0.5 * math.sin(t * 9)) if t > 0.6 else 0
        monitor(ov, CX, 1130, t, noise)
    elif t < 6.4:   # lo mueves un pelín → interferencias
        mv = fade(t, 2.6, 2.9)
        wig = mv * (math.sin(t * 7) * 22)
        noisy = (0.25 + 0.75 * abs(math.sin(t * 7))) * fade(t, 3.3, 3.5)
        monitor(ov, CX, 560, t, noisy)
        d = ImageDraw.Draw(ov)
        px, py = 760 + wig * .3, 1080 + wig
        cable(d, [(-40, 1250), (250, 1200 + wig * .5), (px - 230, py)], 1)
        bnc_plug(d, px, py)
        d.rounded_rectangle((px, py - 70, px + 240, py + 70), 16, fill=(50, 54, 66, 255), outline=(120, 126, 140, 255), width=4)
        d.text((px + 40, py - 22), 'SDI IN', font=f_lab, fill=WHITE + (255,))
        if t > 3.2:   # flechas de movimiento
            a = win(t, 3.2, 6.3)
            for sg in (-1, 1):
                yy = py + sg * 120
                d.polygon([(px - 120, yy), (px - 150, yy - sg * 30), (px - 90, yy - sg * 30)], fill=YEL + (int(255 * a),))
        text_scaled(ov, 830, '¡INTERFERENCIAS!', 84, YEL, pop(t, 4.5, .3))
    elif t < 9.5:   # no es la cámara: es el conector
        a = win(t, 6.45, 9.45)
        # cámara
        x, y = CX, 560
        d.rounded_rectangle((x - 190, y - 100, x + 140, y + 100), 24, fill=(52, 56, 70, int(255 * a)), outline=(140, 146, 160, int(255 * a)), width=4)
        d.ellipse((x + 110, y - 80, x + 270, y + 80), fill=(30, 32, 40, int(255 * a)), outline=(140, 146, 160, int(255 * a)), width=6)
        d.ellipse((x + 150, y - 40, x + 230, y + 40), fill=(60, 120, 200, int(200 * a)))
        cross(d, x, y, 150, fade(t, 6.8, 7.0) * a)
        text_c(d, 760, 'NO ES LA CÁMARA', f_t1, WHITE, fade(t, 6.7, 6.95) * a)
        text_scaled(ov, 930, 'ES EL', 110, WHITE, pop(t, 8.2, .3), a)
        text_scaled(ov, 1060, 'CONECTOR', 150, RED, pop(t, 8.55, .3), a)
    elif t < 15.0:   # laminillas que abrazan el pin, se cansan con cada conexión
        a = win(t, 9.5, 14.95)
        chip(d, 320, 'DENTRO DEL BNC', RED, a)
        # el pin entra y sale (conexiones)
        cyc = max(0, t - 12.9)
        ins = 1 - abs(math.sin(cyc * 2.4)) if t > 12.9 else fade(t, 9.8, 10.6)
        conn = int(cyc * 2.4 / math.pi * 1) if t > 12.9 else 0
        open_amt = min(1, .05 + 0.28 * conn + 0.1 * fade(t, 13.0, 14.9))
        pin_x = 380 + 230 * ins
        bnc_big(ov, t, open_amt, pin_x, 14, a=a); d = ImageDraw.Draw(ov)
        if t < 12.9:
            text_c(d, 1250, 'Las laminillas', f_t2, WHITE, fade(t, 11.1, 11.4) * a)
            text_c(d, 1320, 'abrazan el pin', f_t2, GREEN, fade(t, 11.8, 12.1) * a)
        else:
            text_c(d, 1250, 'Con cada conexión…', f_t2, WHITE, fade(t, 13.0, 13.3) * a)
            text_c(d, 1320, 'se cansan', f_t2, YEL, fade(t, 14.1, 14.4) * a)
            n = min(999, int(12 * (t - 12.9) ** 1.6))
            d.text((140, 470), f'conexiones: {n}', font=f_lab, fill=(220, 225, 235, int(255 * a)))
    elif t < 20.35:   # 50 ohmios / conector que no corresponde → las abre
        a = win(t, 15.0, 20.3)
        big = fade(t, 15.9, 17.0) * (1 - fade(t, 19.3, 20.0))
        open_amt = 0.35 + 0.65 * fade(t, 16.4, 17.2)
        bnc_big(ov, t, open_amt, 380 + 230 * big, 14 + 22 * fade(t, 15.5, 16.0), pin_col=(200, 205, 215), a=a); d = ImageDraw.Draw(ov)
        chip(d, 320, 'PIN DE 50 Ω', RED, fade(t, 16.4, 16.7) * a)
        text_c(d, 1250, 'o un conector que no', f_t2, WHITE, fade(t, 17.5, 17.8) * a * (1 - fade(t, 19.3, 19.45)))
        text_c(d, 1320, 'corresponde al cable', f_t2, WHITE, fade(t, 18.1, 18.4) * a * (1 - fade(t, 19.3, 19.45)))
        if t > 19.4: text_scaled(ov, 1240, 'LAS ABRE', 130, RED, pop(t, 19.45, .3), a)
        if t > 19.4 and False:
            text_scaled(ov, 1240, 'LAS ABRE', 130, RED, pop(t, 19.45, .3), a)
    elif t < 23.65:   # el bueno ya no aprieta: baila
        a = win(t, 20.4, 23.6)
        ins = fade(t, 20.6, 21.6)
        bnc_big(ov, t, 1.0, 380 + 230 * ins, 14, wobble=fade(t, 22.1, 22.4), a=a); d = ImageDraw.Draw(ov)
        chip(d, 320, 'EL CONECTOR BUENO…', (60, 64, 80), a)
        text_c(d, 1250, 'ya no aprieta:', f_t2, WHITE, fade(t, 21.8, 22.1) * a)
        if t > 22.9: text_scaled(ov, 1200, 'BAILA', 150, RED, pop(t, 22.95, .3), a)
    elif t < 28.4:   # 75 ohmios, no vale cualquier coaxial
        a = win(t, 23.7, 28.35)
        text_c(d, 360, 'El SDI necesita', f_t2, WHITE, fade(t, 23.75, 24.0) * a)
        text_scaled(ov, 450, '75 Ω', 260, CYAN, pop(t, 25.3, .35), a)
        # corte de coaxial: cobre, dieléctrico, malla, cubierta
        cx, cy = CX, 980; k = fade(t, 24.3, 24.8) * a
        for r, c in ((150, (25, 25, 30)), (128, (150, 155, 165)), (116, (230, 232, 225)), (34, (215, 150, 60))):
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c + (int(255 * k),))
        if t > 26.8:
            text_c(d, 1180, 'No vale cualquier coaxial', f_t2, YEL, fade(t, 26.85, 27.1) * a)
    elif t < 33.35:
        a = win(t, 28.4, 33.3)
        text_c(d, 330, 'Para 3G-SDI (1080p)', f_t2, WHITE, fade(t, 28.45, 28.7) * a)
        if a > 0: cable_card(ov, d, 450, t, 28.8, '3G', 'Belden 1694A', 78, 100, CYAN, 'Cable coaxial de 75 Ω')
    elif t < 40.3:
        a = win(t, 33.4, 40.25)
        text_c(d, 330, 'Para 4K en 12G-SDI', f_t2, WHITE, fade(t, 33.45, 33.7) * a)
        if a > 0: cable_card(ov, d, 450, t, 33.9, '12G', 'Belden 4794R', 93, 100, RED, 'Hace falta cable de 12G')
        if t > 38.5: text_c(d, 960, 'hasta ≈ 93 metros', f_t2, WHITE, fade(t, 38.55, 38.8) * a)
    elif t < 46.4:   # el SDI no avisa: precipicio digital
        a = win(t, 40.35, 46.35)
        chip(d, 320, 'OJO: EL SDI NO AVISA', RED, fade(t, 40.4, 40.6) * a)
        # gráfico calidad vs estado del cable
        gx0, gx1, gy0, gy1 = 130, 860, 480, 860
        d.line((gx0, gy0, gx0, gy1, gx1, gy1), fill=(200, 205, 220, int(255 * a)), width=5)
        d.text((gx0 + 14, gy0 - 50), 'imagen', font=f_lab, fill=(220, 225, 235, int(255 * a)))
        d.text((gx1 - 300, gy1 + 14), 'cable peor  →', font=f_lab, fill=(220, 225, 235, int(255 * a)))
        k = fade(t, 41.3, 45.6)
        xc = gx0 + (gx1 - gx0) * 0.72
        pts = []
        for i in range(81):
            u = i / 80; x = gx0 + (gx1 - gx0) * u
            if x > gx0 + (gx1 - gx0) * k: break
            y = gy0 + 30 if x < xc else gy1 - 4
            pts.append((x, y))
        if len(pts) > 1:
            for p0, p1 in zip(pts, pts[1:]):
                col = GREEN if p0[0] < xc else RED
                d.line((p0, (p1[0], p1[1]) if (p0[0] < xc) == (p1[0] < xc) else (p1[0], p0[1])), fill=col + (int(255 * a),), width=10)
            if pts[-1][0] >= xc:
                d.line((xc, gy0 + 30, xc, gy1 - 4), fill=RED + (int(255 * a),), width=10)
        on = 1 if t < 45.2 else 0
        monitor(ov, CX, 1060, t, 0.0, black=1 - on, a=a, s=.62)
        d = ImageDraw.Draw(ov)
        if t < 45.2: text_c(d, 1290, 'Funciona…', f_t2, GREEN, fade(t, 43.9, 44.2) * a)
        else: text_scaled(ov, 1270, '¡CORTE DE GOLPE!', 80, RED, pop(t, 45.25, .3), a)
    elif t < 57.25:   # el consejo
        a = win(t, 46.45, 57.2)
        chip(d, 320, 'EL CONSEJO', GREEN, fade(t, 46.5, 46.7) * a)
        items = [('Conectores de 75 Ω', 'del tamaño de tu cable', 47.4), ('Bien crimpados', 'con la herramienta correcta', 50.4),
                 ('Latiguillo corto', 'fijo en el equipo', 51.6)]
        if t < 53.8:
            for i, (l1, l2, tt) in enumerate(items):
                y = 470 + i * 220; aa = fade(t, tt, tt + .25) * a
                if aa <= 0: continue
                panel(d, (110, y, 880, y + 180), aa)
                check(d, 185, y + 90, 46, pop(t, tt + .1, .3) * aa)
                d.text((260, y + 30), l1, font=f_mid, fill=WHITE + (int(255 * aa),))
                d.text((262, y + 112), l2, font=f_sm, fill=(200, 205, 220, int(255 * aa)))
        else:   # esquema: equipo ← latiguillo ← cable de la calle
            b = fade(t, 53.85, 54.2) * a
            ex = 690
            d.rounded_rectangle((ex, 520, ex + 215, 960), 28, fill=(52, 56, 70, int(255 * b)), outline=(140, 146, 160, int(255 * b)), width=5)
            d.text((ex + 28, 545), 'EQUIPO', font=f_lab, fill=WHITE + (int(255 * b),))
            d.ellipse((ex - 18, 712, ex + 18, 748), fill=STEEL + (int(255 * b),))
            cable(d, [(ex - 6, 730), (470, 730)], b, 34)
            d.rounded_rectangle((420, 692, 500, 768), 12, fill=GREEN + (int(255 * b),))
            text_c(d, 800, 'latiguillo', f_lab, GREEN, b, cx=580)
            cable(d, [(420, 730), (260, 730), (130, 820), (100, 1000)], b, 40)
            if t > 54.3:
                for k2 in range(7):
                    ang = k2 / 7 * 2 * math.pi + t * 3
                    r = 64 + 22 * math.sin(t * 6 + k2)
                    x, y = 460 + r * math.cos(ang), 730 + r * math.sin(ang)
                    d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=YEL + (int(230 * b),))
            text_c(d, 1030, 'El desgaste se lo lleva', f_t2, WHITE, fade(t, 54.1, 54.4) * a)
            text_c(d, 1105, 'una pieza barata', f_t2, GREEN, fade(t, 55.3, 55.6) * a)
            text_c(d, 1180, 'y fácil de cambiar', f_t2, GREEN, fade(t, 56.0, 56.3) * a)
    elif t < CL0:   # ¿te ha pasado? comenta DIRECTO
        a = 1 - fade(t, CL0 - .3, CL0)
        text_scaled(ov, 380, '¿TE HA PASADO?', 104, WHITE, pop(t, 57.35, .3), a)
        b = fade(t, 58.15, 58.35) * a
        if b > 0:
            d.rounded_rectangle((170, 560, 810, 780), 40, fill=(250, 250, 252, int(245 * b)))
            d.polygon([(250, 775), (230, 850), (330, 775)], fill=(250, 250, 252, int(245 * b)))
            n = int(7 * fade(t, 58.72, 59.0)) if t >= 58.72 else 0
            d.text((220, 585), 'Comenta', font=f_lab, fill=(110, 115, 130, int(255 * b)))
            d.text((220, 640), 'DIRECTO'[:n], font=font('InterDisplay-Black.otf', 100), fill=RED + (int(255 * b),))
        text_c(d, 930, 'y te traemos más consejos', f_t2, WHITE, fade(t, 59.2, 59.5) * a)
        text_c(d, 1030, 'Síguenos @movilive.global', f_t2, RED, fade(t, 60.0, 60.3) * a)
    else:   # cierre estándar James: Movilive · video e internet allá donde vayas · comenta DIRECTO, síguenos y compártelo
        c = t - CL0
        sc = pop(t, CL0 + 0.02, .4)
        if sc > 0:
            lw = 760; lg = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
            lw2 = max(4, int(lw * sc)); lg2 = lg.resize((lw2, max(2, int(lg.height * lw2 / lw))), Image.LANCZOS)
            ov.alpha_composite(lg2, (CX - lw2 // 2, 430 + (lg.height - lg2.height) // 2))
            d = ImageDraw.Draw(ov)
        text_c(d, 720, 'Video e internet,', f_t1, WHITE, fade(c, 1.05, 1.35))
        text_c(d, 830, 'allá donde vayas', f_t1, RED, fade(c, 2.35, 2.65))
        b = fade(c, 3.85, 4.05)
        if b > 0:
            d.rounded_rectangle((210, 1000, 770, 1180), 36, fill=(250, 250, 252, int(245 * b)))
            d.polygon([(290, 1175), (270, 1240), (360, 1175)], fill=(250, 250, 252, int(245 * b)))
            n = int(7 * fade(c, 4.75, 5.15)) if c >= 4.75 else 0
            d.text((255, 1018), 'Comenta', font=f_lab, fill=(110, 115, 130, int(255 * b)))
            d.text((255, 1068), 'DIRECTO'[:n], font=font('InterDisplay-Black.otf', 84), fill=RED + (int(255 * b),))
        text_c(d, 1270, 'Síguenos y compártelo', f_t2, WHITE, fade(c, 5.7, 6.0))
        text_c(d, 1345, '@movilive.global', f_t2, RED, fade(c, 6.1, 6.4))

def frame(t, caps=True):
    img = BG.copy()
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); graphics(ov, t); img.alpha_composite(ov)
    top = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dt = ImageDraw.Draw(top)
    if caps and 2.4 <= t < VOICE_END + 0.3: draw_caps(dt, t)
    if t < CL0 - 0.1:
        top.alpha_composite(LOGO_SMALL, (CX - LOGO_SMALL.width // 2, 226))
    img.alpha_composite(top)
    return img.convert('RGB')

def cover():
    img = BG.copy(); ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    ov.alpha_composite(LOGO_SMALL, (CX - LOGO_SMALL.width // 2, 226))
    chip(d, 330, 'CONSEJO DE DIRECTO', RED, 1)
    fh = font('InterDisplay-Black.otf', 96)
    text_c(d, 460, '¿POR QUÉ FALLA', fh, WHITE)
    text_c(d, 580, 'TU CONECTOR', fh, WHITE)
    text_c(d, 710, 'SDI?', font('InterDisplay-Black.otf', 200), RED)
    monitor(ov, CX, 1180, 3.7, 0.8)
    img.alpha_composite(ov)
    return img.convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1]
    if out == 'portada':
        cover().save(sys.argv[2], quality=93); sys.exit()
    if out == 'prev':
        for tt in [float(x) for x in sys.argv[3].split(',')]:
            frame(tt).save(f'{sys.argv[2]}_{tt:05.1f}.jpg', quality=85)
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for n in range(int(round(TOTAL * FPS))):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
