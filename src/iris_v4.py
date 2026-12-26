"""IRIS v4 — reel del patrullero (agente generado con IA).
Monta clips de IA + fotos + gráficos encima. Audio: composición final de ElevenLabs.
Uso: python3 horus_v1.py salida.mp4 | python3 horus_v1.py prev 1,5,25
"""
import json, math, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
TOTAL = 56.9
SH = 1.6          # apertura alargada para la llamada de apoyo por radio
APOYO = [w for w in json.load(open('/home/claude/iris_audio/words_apoyo.json')) if not w[0].startswith('[') and not w[0].endswith(']')]
APOYO_OFF = 0.15
U = '/mnt/user-data/uploads/'
F = '/usr/share/fonts/opentype/inter/'
def font(n, s): return ImageFont.truetype(F + n, s)
RED = (226, 24, 32); WHITE = (240, 243, 248); BLUE = (60, 130, 255)
CX = 491  # centro de la zona segura

def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def fade(t, a, b): return ease((t - a) / max(1e-6, b - a))
def pop(t, a, d=0.35):
    x = (t - a) / d
    if x <= 0: return 0
    if x >= 1: return 1
    return ease(x / 0.6) * 1.12 if x < 0.6 else 1.12 - 0.12 * ease((x - 0.6) / 0.4)

# ---------- fuentes de video ----------
CLIP = {
    'front': U + '61c858d8-ElevenLabs_video_kling-3-0-pro_Roof-mounted_fo_2026-12-25T20_30_41.mp4',
    'rear': U + 'a57a130b-ElevenLabs_video_kling-3-0-pro_Roof-mounted_re_2026-12-25T20_30_52.mp4',
    'side': U + '1b1ad513-ElevenLabs_video_kling-3-0-pro_Roof-mounted_si_2026-12-25T20_30_43.mp4',
    'ext': U + '6fa7b352-ElevenLabs_video_kling-3-0-pro_The_patrol_car__2026-12-26T09_42_34.mp4',
    'radio': U + 'a475e760-ElevenLabs_video_eleven-lipsync_2026-12-26T18_03_42.mp4',
    'ag1': U + '0506a850-ElevenLabs_video_eleven-lipsync_2026-12-26T13_05_27.mp4',
    'ag2': U + '1e040f54-ElevenLabs_video_eleven-lipsync_2026-12-26T13_00_56.mp4',
}
class Src:
    def __init__(self, path):
        self.cap = cv2.VideoCapture(path); self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)); self.idx = -1; self.frame = None
    def at(self, t):
        i = min(self.n - 1, max(0, int(t * self.fps + 0.5)))
        if i != self.idx:
            if i != self.idx + 1: self.cap.set(cv2.CAP_PROP_POS_FRAMES, i)
            ok, fr = self.cap.read()
            if ok: self.frame = cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)
            self.idx = i
        return self.frame
SRC = {k: Src(v) for k, v in CLIP.items()}
# copias pequeñas (para pantallas) en otra instancia, así no se pisan las lecturas
SMALL = {k: Src(CLIP[k]) for k in ('front', 'rear', 'side')}

def still(path):
    im = Image.open(path).convert('RGB').resize((W, H), Image.LANCZOS)
    return np.asarray(im)
IMG = {
    'dash': still(U + '40053c52-image.png'), 'seat': still(U + '735325b4-image.png'),
    'bar': still(U + '74a76a4e-image.png'), 'central': still(U + 'fb832cd2-image.png'),
}
S = W / 1152  # escala de coordenadas de las fotos (1152x2048) a 1080x1920
def P(pts): return np.float32([[x * S, y * S] for x, y in pts])

# fondo circuito (cierre), igual que los reels anteriores
_wp = Image.open(U + '470c569d-Copilot_20260822_212746.png').convert('RGB')
_bg = Image.new('RGB', (W, H), (7, 11, 22)); _side = 300
_L = _wp.crop((0, 0, 260, 1024)).resize((_side, H)); _R = _wp.crop((1276, 0, 1536, 1024)).resize((_side, H))
_g = Image.linear_gradient('L').rotate(90).resize((_side, H)).point(lambda v: int(v * 0.55))
_bg.paste(_L, (0, 0), _g.transpose(Image.FLIP_LEFT_RIGHT)); _bg.paste(_R, (W - _side, 0), _g)
IMG['circuit'] = np.asarray(_bg)

logo = Image.open(U + 'dc542792-image.png').convert('RGBA')
LOGO_SMALL = logo.resize((int(logo.width * 60 / logo.height), 60), Image.LANCZOS)

# ---------- utilidades de imagen ----------
def kb(img, t, a, b, z0, z1, fx=.5, fy=.5):
    """Ken Burns sobre un array HxWx3."""
    p = ease((t - a) / (b - a)); z = z0 + (z1 - z0) * p
    h, w = img.shape[:2]; cw, ch = w / z, h / z
    x0 = min(max(fx * w - cw / 2, 0), w - cw); y0 = min(max(fy * h - ch / 2, 0), h - ch)
    M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR)

def warp_into(base, content, quad, mask_poly=None):
    h, w = content.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), quad)
    warped = cv2.warpPerspective(content, M, (W, H))
    m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, quad.astype(np.int32), 255)
    if mask_poly is not None: cv2.fillPoly(m, [mask_poly.astype(np.int32)], 0)
    m = cv2.GaussianBlur(m, (3, 3), 0)[..., None] / 255.0
    return (base * (1 - m) + warped * m).astype(np.uint8)

def strobe(t):
    """Patrón de luces: dos destellos por ciclo (0..1)."""
    c = (t * 1.6) % 1.0
    return max(0.0, 1 - abs(c - 0.08) / 0.07) + max(0.0, 1 - abs(c - 0.30) / 0.07)

def blue_flash(img, t, amt=0.35):
    k = strobe(t) * amt
    if k <= 0.01: return img
    over = np.zeros_like(img); over[..., 0] = 40; over[..., 1] = 90; over[..., 2] = 255
    return cv2.addWeighted(img, 1.0, over, k, 0)

f_quad_lab = font('InterDisplay-Bold.otf', 20)
def cam_grid(t, w=960, h=640, mirror_left=True, header=True):
    """Pantalla con las 4 cámaras reales del patrullero."""
    hd = 44 if header else 0
    pad = 6; cw, ch = (w - 3 * pad) // 2, (h - 3 * pad - hd) // 2
    img = Image.new('RGB', (w, h), (12, 14, 20)); d = ImageDraw.Draw(img)
    if header:
        lg = logo.resize((int(logo.width * 30 / logo.height), 30), Image.LANCZOS)
        img.paste(lg, (14, 8), lg)
    views = [('FRONT', SMALL['front'].at(t % 5.0), False), ('REAR', SMALL['rear'].at(t % 5.0), False),
             ('LEFT', SMALL['side'].at((t + 1.3) % 5.0), True), ('RIGHT', SMALL['side'].at(t % 5.0), False)]
    for k, (name, fr, mir) in enumerate(views):
        x = pad + (k % 2) * (cw + pad); y = hd + pad + (k // 2) * (ch + pad)
        fr2 = fr[::-1] if False else fr
        if mir: fr2 = fr2[:, ::-1]
        # recorte central horizontal de un cuadro vertical
        fh, fw = fr2.shape[:2]; ah = int(fw * ch / cw); y0 = int(fh * 0.30)
        crop = fr2[y0:y0 + ah]
        im = Image.fromarray(np.ascontiguousarray(crop)).resize((cw, ch), Image.BILINEAR)
        img.paste(im, (x, y))
        d.rounded_rectangle((x + 8, y + 8, x + 86, y + 34), 6, fill=(0, 0, 0))
        on = (t * 2) % 1 < 0.7
        d.ellipse((x + 14, y + 15, x + 26, y + 27), fill=RED if on else (90, 20, 20))
        d.text((x + 32, y + 10), 'LIVE', font=f_quad_lab, fill=WHITE)
        tw = d.textlength(name, font=f_quad_lab)
        d.rounded_rectangle((x + 8, y + ch - 36, x + 22 + tw, y + ch - 8), 6, fill=(0, 0, 0))
        d.text((x + 15, y + ch - 34), name, font=f_quad_lab, fill=WHITE)
    return np.asarray(img)

def one_screen(t, w=960, h=640):
    img = Image.fromarray(np.ascontiguousarray(SMALL['front'].at(t % 5.0)[400:400 + 1080 * h // w])).resize((w, h), Image.BILINEAR)
    d = ImageDraw.Draw(img); fl = font('InterDisplay-Bold.otf', 34)
    d.rounded_rectangle((18, 18, 300, 70), 10, fill=(0, 0, 0))
    on = (t * 2) % 1 < 0.7
    d.ellipse((30, 32, 54, 56), fill=RED if on else (90, 20, 20))
    d.text((64, 24), 'LIVE · UNIDAD 12', font=fl, fill=WHITE)
    return np.asarray(img)

# pantallas dentro de las fotos (coordenadas en la foto original 1152x2048)
Q_DASH = P([(206, 650), (1028, 662), (1004, 1210), (184, 1168)])
FINGER = P([(600, 1330), (650, 1250), (700, 1175), (728, 1132), (752, 1120), (772, 1132), (768, 1170), (748, 1225), (720, 1300), (690, 1360)])
Q_CENT = P([(256, 222), (930, 200), (930, 890), (253, 892)])

# ---------- plano por plano ----------
SEG = [
    (0.00, 1.40, 'front', 0.0), (1.40, 4.30, 'central1', 0), (4.30, 6.00, 'bar', 0),
    (6.00, 8.18, 'side', 0.0), (8.18, 10.65, 'radio', 0.0), (10.65, 16.30, 'ag1', 2.47),
    (16.30, 19.20, 'centralfix', 0), (19.20, 22.40, 'ext', 0.0), (22.40, 25.10, 'dash', 0),
    (25.10, 27.90, 'central4', 0), (27.90, 31.60, 'seat', 0), (31.60, 33.60, 'front', 1.0),
    (33.60, 36.04, 'rear', 0.0), (36.04, 44.40, 'ag2', 0.0), (44.40, 46.60, 'ext', 2.8),
    (46.60, 49.20, 'side', 1.5), (49.20, TOTAL, 'close', 0),
]
SPEED = {('front', 0.00): 1.5, ('side', 6.00): 1.3, ('front', 31.60): 1.5, ('rear', 33.60): 1.4,
         ('side', 46.60): 1.3}
def seg_at(t):
    for i, s in enumerate(SEG):
        if s[0] <= t < s[1]: return i
    return len(SEG) - 1

def render_seg(i, t):
    a, b, k, off = SEG[i]; lt = t - a
    if k in ('front', 'side', 'rear', 'ext', 'ag1', 'ag2', 'radio'):
        sp = SPEED.get((k, a), 1.0)
        lead = LIPLEAD if k in ('ag1', 'ag2', 'radio') else 0.0
        fr = SRC[k].at(min(4.99 if k not in ('ag1', 'ag2') else 99, off + lt * sp + lead))
        if k == 'radio': fr = blue_flash(fr, t, 0.12)
        if k in ('front', 'side', 'rear', 'ext'):
            fr = kb(fr, t, a, b, 1.06, 1.10)
            dx = 5 * math.sin(t * 37.0) + 3 * math.sin(t * 61.0); dy = 4 * math.sin(t * 43.0)
            fr = cv2.warpAffine(fr, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        return fr
    if k == 'central1':
        base = kb(IMG['central'], t, a, b, 1.00, 1.06, .5, .30)
        sc = warp_into(IMG['central'], one_screen(t), Q_CENT)
        return kb(sc, t, a, b, 1.00, 1.06, .5, .30)
    if k == 'central4':
        sc = warp_into(IMG['central'], cam_grid(t), Q_CENT)
        return kb(sc, t, a, b, 1.08, 1.00, .5, .30)
    if k == 'centralfix':
        return kb(IMG['central'], t, a, b, 1.10, 1.30, .92, .30)
    if k == 'dash':
        sc = warp_into(IMG['dash'], cam_grid(t, 900, 600, header=False), Q_DASH, FINGER)
        return blue_flash(kb(sc, t, a, b, 1.00, 1.07, .5, .45), t, 0.18)
    if k == 'bar':
        return blue_flash(kb(IMG['bar'], t, a, b, 1.0, 1.35, .53, .46), t, 0.30)
    if k == 'seat':
        return blue_flash(kb(IMG['seat'], t, a, b, 1.0, 1.25, .45, .62), t, 0.22)
    if k == 'close':
        return IMG['circuit']

TR = 0.14
LIPLEAD = 0.07  # medido: la boca del lipsync va ~1 cuadro detrás del audio
def background(t):
    i = seg_at(t); cur = render_seg(i, t).astype(np.float32)
    lt = t - SEG[i][0]
    if 0 < i and lt < TR and SEG[i][2] != 'close':
        k = ease(lt / TR); prev = render_seg(i - 1, t).astype(np.float32)
        cur = prev * (1 - k) + cur * k + 60 * (1 - k)
    return Image.fromarray(np.clip(cur, 0, 255).astype(np.uint8)).convert('RGBA')

# ---------- textos ----------
f_hook = font('InterDisplay-Black.otf', 74); f_t1 = font('InterDisplay-Black.otf', 64)
f_t2 = font('InterDisplay-Bold.otf', 46); f_sm = font('Inter-Medium.otf', 40)
f_lab = font('InterDisplay-Bold.otf', 30); f_tiny = font('Inter-Medium.otf', 26)
f_cap = font('InterDisplay-Bold.otf', 46)

def text_c(d, y, s, f, fill, a=1.0, cx=CX):
    if a <= 0: return
    w = d.textlength(s, font=f)
    d.text((cx - w / 2 + 3, y + 4), s, font=f, fill=(0, 0, 0, int(190 * a)))
    d.text((cx - w / 2, y), s, font=f, fill=tuple(fill) + (int(255 * a),))

def panel(d, y0, y1, a, x0=CX - 420, x1=CX + 420):
    if a > 0: d.rounded_rectangle((x0, y0, x1, y1), 28, fill=(6, 8, 16, int(185 * a)))

def tag(d, x, y, s, col, a=1.0, f=None):
    f = f or f_lab
    if a <= 0: return
    w = d.textlength(s, font=f)
    d.rounded_rectangle((x, y, x + w + 36, y + 50), 12, fill=tuple(col) + (int(230 * a),))
    d.text((x + 18, y + 8), s, font=f, fill=(255, 255, 255, int(255 * a)))

def live_badge(d, x, y, t, label='EN VIVO', a=1.0):
    if a <= 0: return
    w = d.textlength(label, font=f_lab)
    d.rounded_rectangle((x, y, x + w + 70, y + 52), 12, fill=(0, 0, 0, int(190 * a)))
    on = (t * 2) % 1 < 0.7
    d.ellipse((x + 16, y + 14, x + 40, y + 38), fill=(RED if on else (100, 20, 20)) + (int(255 * a),))
    d.text((x + 52, y + 8), label, font=f_lab, fill=WHITE + (int(255 * a),))

def radio_chip(d, t, a0, a1, who):
    a = fade(t, a0, a0 + 0.2) * (1 - fade(t, a1, a1 + 0.2))
    if a <= 0: return
    s = who; w = d.textlength(s, font=f_lab)
    x = CX - (w + 110) / 2; y = 1250
    d.rounded_rectangle((x, y, x + w + 110, y + 60), 30, fill=(10, 14, 26, int(220 * a)), outline=BLUE + (int(255 * a),), width=3)
    # ondas de radio
    for k in range(3):
        h = 10 + 9 * k + 6 * abs(math.sin(t * 9 + k))
        d.rounded_rectangle((x + 24 + k * 14, y + 30 - h / 2, x + 32 + k * 14, y + 30 + h / 2), 3, fill=BLUE + (int(255 * a),))
    d.text((x + 82, y + 12), s, font=f_lab, fill=WHITE + (int(255 * a),))

# subtítulos con tiempos reales de cada voz
WDS = {x['id']: x['words'] for x in json.load(open('/home/claude/iris_audio/words_v3.json'))}
OFFS = [('1Rbunj5ZStoV4S4M3iGQ', 1.40), ('LNrUr7BDJnGK8sGZBfVG', 8.18), ('4M8xm2C3i49Rp27H8jl6', 16.50),
        ('i6hxw6jPdHg13jHdtrGy', 36.04), ('mKIkG04u9YkgWQKrKTLm', 44.50), ('qlAlLCYm5gMy9oQICsuM', 49.46)]
WORDS = []
for gid, off in OFFS:
    intag = False
    for w0, s0, e0 in WDS[gid]:
        if not w0: continue
        if w0.startswith('['): intag = True
        if intag:
            if w0.endswith(']'): intag = False
            continue
        w0 = w0.replace('Movilaiv', 'Movilive').replace('…', '')
        WORDS.append([w0, s0 + off, e0 + off])
def chunks(words, maxw=3, gap=0.35):
    out, cur = [], []
    for w in words:
        if cur and (len(cur) >= maxw or w[1] - cur[-1][2] > gap or cur[-1][0][-1] in '.,:;?!'):
            out.append(cur); cur = []
        cur.append(w)
    if cur: out.append(cur)
    return out
CHUNKS = chunks(WORDS); CAP_Y = 1402
def draw_caps_chunk(d, t, ch):
    ws = [w[0] for w in ch]; sp = d.textlength(' ', font=f_cap)
    wd = [d.textlength(w, font=f_cap) for w in ws]; tw = sum(wd) + sp * (len(ws) - 1)
    x = CX - tw / 2
    d.rounded_rectangle((x - 22, CAP_Y - 10, x + tw + 22, CAP_Y + 62), 16, fill=(8, 10, 20, 205))
    for w, ww, wt in zip(ws, wd, ch):
        act = wt[1] - 0.04 <= t < wt[2] + 0.12
        d.text((x, CAP_Y), w, font=f_cap, fill=(RED if act else WHITE) + (255,))
        x += ww + sp
def draw_caps(d, t):
    for ci, ch in enumerate(CHUNKS):
        t0 = ch[0][1] - 0.06
        nxt = CHUNKS[ci + 1][0][1] - 0.06 if ci + 1 < len(CHUNKS) else 1e9
        t1 = min(ch[-1][2] + 0.35, nxt)
        if not (t0 <= t < t1): continue
        ws = [w[0] for w in ch]; sp = d.textlength(' ', font=f_cap)
        wd = [d.textlength(w, font=f_cap) for w in ws]; tw = sum(wd) + sp * (len(ws) - 1)
        x = CX - tw / 2
        d.rounded_rectangle((x - 22, CAP_Y - 10, x + tw + 22, CAP_Y + 62), 16, fill=(8, 10, 20, 205))
        for w, ww, wt in zip(ws, wd, ch):
            act = wt[1] - 0.04 <= t < wt[2] + 0.12
            d.text((x, CAP_Y), w, font=f_cap, fill=(RED if act else WHITE) + (255,))
            x += ww + sp
        return

AG = [(8.10, 16.30), (36.04, 44.40)]

def graphics(ov, t):
    d = ImageDraw.Draw(ov)
    # gancho
    if t < 1.40:
        a = fade(t, 0.0, 0.12)
        panel(d, 470, 650, a)
        text_c(d, 490, 'LO QUE VE', f_hook, WHITE, a)
        text_c(d, 566, 'EL PATRULLERO…', f_hook, WHITE, a)
        live_badge(d, 90, 1200, t, 'CÁMARA DEL PATRULLERO', a)
    if 1.40 <= t < 4.30:
        a = fade(t, 1.42, 1.6)
        panel(d, 1010, 1190, a)
        text_c(d, 1030, '…LO VE LA CENTRAL.', f_hook, WHITE, a)
        text_c(d, 1108, 'EN VIVO', f_hook, RED, fade(t, 2.0, 2.2))
    radio_chip(d, t, 1.40, 7.88, 'CENTRAL → UNIDAD 12')
    radio_chip(d, t, 8.18, 10.30, 'UNIDAD 12 → CENTRAL')
    if 4.30 <= t < 6.00:
        tag(d, CX - 300, 1150, 'CÁMARA OCULTA EN LAS LUCES', RED, fade(t, 4.4, 4.6))
    if 6.00 <= t < 8.18:
        live_badge(d, 90, 1150, t, 'CÁMARA LATERAL', fade(t, 6.05, 6.2))
    if 16.30 <= t < 19.20:
        a = fade(t, 16.5, 16.7)
        panel(d, 470, 650, a)
        text_c(d, 490, 'CÁMARA FIJA:', f_t1, WHITE, a)
        text_c(d, 566, 'SIEMPRE EL MISMO PUNTO', f_t2, WHITE, a)
    if 19.20 <= t < 22.40:
        a = fade(t, 19.3, 19.5)
        panel(d, 470, 650, a)
        text_c(d, 490, 'IRIS VA', f_t1, WHITE, a)
        text_c(d, 566, 'DONDE PASA TODO', f_t1, RED, a)
    if 22.40 <= t < 25.10:
        a = fade(t, 22.5, 22.7)
        panel(d, 330, 450, a)
        text_c(d, 350, '4 CÁMARAS EN EL TABLERO', f_t2, WHITE, a)
    if 25.10 <= t < 27.90:
        a = fade(t, 25.2, 25.4)
        panel(d, 1010, 1190, a)
        text_c(d, 1030, 'LA CENTRAL VE LO MISMO', f_t2, WHITE, a)
        text_c(d, 1100, 'EN TIEMPO REAL', f_t1, RED, a)
    if 27.90 <= t < 31.60:
        a = fade(t, 28.0, 28.2)
        panel(d, 330, 520, a)
        text_c(d, 350, 'INTERNET EN EL PATRULLERO', f_t2, WHITE, a)
        text_c(d, 420, 'SIEMPRE CONECTADOS', f_t1, RED, fade(t, 30.0, 30.2))
    if 31.60 <= t < 36.04:
        lab = 'CÁMARA FRONTAL' if t < 33.60 else 'CÁMARA TRASERA'
        live_badge(d, 90, 1150, t, lab, fade(t, 31.65, 31.8))
    if 36.04 <= t < 44.40:
        a = fade(t, 36.2, 36.4) * (1 - fade(t, 40.2, 40.5))
        panel(d, 330, 520, a)
        text_c(d, 350, 'IRIS', f_t1, RED, a)
        text_c(d, 430, 'EL OJO QUE TODO LO VE', f_t2, WHITE, fade(t, 36.7, 36.9) * (1 - fade(t, 40.2, 40.5)))
    if 44.40 <= t < 49.20:
        a = fade(t, 44.6, 44.8)
        panel(d, 470, 660, a)
        text_c(d, 490, 'MÁS PREVENCIÓN', f_t1, WHITE, a)
        text_c(d, 570, 'MÁS SEGURIDAD', f_t1, RED, fade(t, 45.9, 46.1))
        live_badge(d, 90, 1150, t, 'EN CAMINO', a)
    # marca de recreación con IA
    for a0, a1 in AG:
        if a0 <= t < a1:
            s = 'Recreación · personaje generado con IA'
            w = d.textlength(s, font=f_tiny)
            d.rounded_rectangle((CX - w / 2 - 16, 1500, CX + w / 2 + 16, 1544), 10, fill=(0, 0, 0, 150))
            d.text((CX - w / 2, 1506), s, font=f_tiny, fill=(255, 255, 255, 235))
    # cierre
    if t >= 49.20:
        text_c(d, 430, 'IRIS', font('InterDisplay-Black.otf', 150), WHITE, fade(t, 49.3, 49.6))
        text_c(d, 600, 'el ojo que todo lo ve', f_t2, RED, fade(t, 49.4, 49.7))
        text_c(d, 680, 'de', f_t2, WHITE, fade(t, 49.5, 49.8))
        sc = pop(t, 49.6, 0.4)
        if sc > 0:
            lw = 760; lg = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
            lw2 = max(4, int(lw * sc)); lg2 = lg.resize((lw2, max(2, int(lg.height * lw2 / lw))), Image.LANCZOS)
            ov.alpha_composite(lg2, (CX - lw2 // 2, 740 + (lg.height - lg2.height) // 2))
            d = ImageDraw.Draw(ov)
        text_c(d, 1040, 'Video e internet,', f_t1, WHITE, fade(t, 50.6, 50.9))
        text_c(d, 1120, 'allá donde vayas', f_t1, RED, fade(t, 51.9, 52.2))
        a = fade(t, 53.9, 54.1)
        if a > 0:
            d.rounded_rectangle((CX - 300, 1240, CX + 300, 1330), 30, fill=(250, 250, 252, int(240 * a)))
            n = int(len('DIRECTO') * fade(t, 54.7, 55.1)) if t >= 54.7 else 0
            d.text((CX - 270, 1262), 'Comenta', font=f_lab, fill=(110, 115, 130, int(255 * a)))
            d.text((CX - 110, 1252), 'DIRECTO'[:n], font=f_t2, fill=RED + (int(255 * a),))
        text_c(d, 1370, 'Síguenos @movilive.global', f_t2, WHITE, fade(t, 55.2, 55.5))
        text_c(d, 1440, 'y compártelo', f_t2, RED, fade(t, 55.9, 56.2))

def frame(T):
    t = T * 1.4 / (1.4 + SH) if T < 1.4 + SH else T - SH
    img = background(t)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); graphics(ov, t); img.alpha_composite(ov)
    top = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dt = ImageDraw.Draw(top)
    if T < 1.4 + SH:
        radio_chip(dt, T, 0.10, 2.85, 'UNIDAD 7 → CENTRAL')
        ws = [[w[0], w[1] + APOYO_OFF, w[2] + APOYO_OFF] for w in APOYO]
        if ws[0][1] - 0.06 <= T < ws[-1][2] + 0.3:
            for ch in chunks(ws):
                if ch[0][1] - 0.06 <= T:
                    cur = ch
            draw_caps_chunk(dt, T, cur)
    elif t < 49.20:
        draw_caps(dt, t)
    if t < 49.1 and SEG[seg_at(t)][2] not in ('central1', 'central4', 'dash'):
        top.alpha_composite(LOGO_SMALL, (CX - LOGO_SMALL.width // 2, 226))
    img.alpha_composite(top)
    return img.convert('RGB')

def cover():
    img = Image.fromarray(warp_into(IMG['central'], one_screen(1.0), Q_CENT)).convert('RGBA')
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rectangle((0, 0, W, H), fill=(0, 0, 0, 70))
    panel(d, 960, 1330, 1)
    tag(d, CX - 130, 990, 'IRIS · MOVILIVE', RED)
    text_c(d, 1070, 'LO QUE VE', f_hook, WHITE)
    text_c(d, 1146, 'EL PATRULLERO,', f_hook, WHITE)
    text_c(d, 1222, 'LO VE LA CENTRAL', f_hook, RED)
    img.alpha_composite(ov)
    return img.convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1]
    if out == 'cover':
        cover().save(sys.argv[2], quality=93); sys.exit()
    if len(sys.argv) > 2:
        for tt in [float(x) for x in sys.argv[2].split(',')]:
            frame(tt).save(f'{out}_{tt:05.1f}.jpg', quality=88)
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for n in range(int(round((TOTAL + SH) * FPS))):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
