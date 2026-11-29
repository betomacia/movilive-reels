"""Reel 2 — Consejo #1: ¿Qué SIM elegir para el directo? (2 de cada operador)
Render del video SIN audio. La voz (ElevenLabs, Bobby) se mezcla después.
Uso: python3 reel2_v1.py salida.mp4  |  python3 reel2_v1.py prev 1,5,15  (fotogramas sueltos)
"""
import json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
F = '/usr/share/fonts/opentype/inter/'
def font(n, s): return ImageFont.truetype(F + n, s)
RED = (226, 24, 32); WHITE = (240, 243, 248); GRAY = (150, 160, 180)
GREEN = (40, 205, 115)
OP = [('MOVISTAR', (70, 150, 255)), ('VODAFONE', (235, 60, 60)), ('ORANGE', (255, 140, 30))]
SAFE_CX = 491
FOTOS = '/home/claude/fotos/'
VID = '/home/claude/movilive-reels/videos/'
TOTAL = 45.9

def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def fade(t, a, b): return ease((t - a) / max(1e-6, b - a))

# ---------- assets ----------
logo = Image.open('/mnt/user-data/uploads/89c967e9-image.png').convert('RGBA')
LOGO_SMALL = logo.resize((int(logo.width * 66 / logo.height), 66), Image.LANCZOS)
LOGO_POS = (SAFE_CX - LOGO_SMALL.width // 2, 226)

def load_bg(path, sc=0.86, dim=1.0, cy=880):
    im = Image.open(path).convert('RGB')
    base = Image.new('RGB', (W, H), (10, 12, 20))
    w, h = int(W * sc), int(H * sc)
    s = im.resize((w, h), Image.LANCZOS)
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rectangle((40, 40, w - 40, h - 40), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(35))
    base.paste(s, (SAFE_CX - w // 2, cy - h // 2), m)
    if dim != 1.0: base = Image.fromarray((np.asarray(base, np.float32) * dim).astype(np.uint8))
    return base

COVER = Image.open(VID + 'movilive_reel2_portada_v2.jpg').convert('RGB')
BG = {
    'cover': COVER,
    'pantalla': load_bg(FOTOS + 'movilive_bolso_lateral_pantalla_v1.jpg', dim=0.45),
    'frente': load_bg(FOTOS + 'movilive_equipo_frente_v1.jpg', dim=0.40),
    'logo': load_bg(FOTOS + 'movilive_equipo_logo_v1.jpg', sc=0.68, dim=0.55, cy=1020),
    'bolso': load_bg(FOTOS + 'movilive_bolso_frente_v1.jpg', sc=0.68, dim=0.5, cy=1040),
    'negro': Image.new('RGB', (W, H), (8, 10, 18)),
}

# ---------- escenas (tiempos de la locución) ----------
S = [('cover', 0.0, 4.0), ('pantalla', 4.0, 13.2), ('frente', 13.2, 22.3),
     ('logo', 22.3, 26.7), ('bolso', 26.7, 39.1), ('negro', 39.1, TOTAL)]
def scene_at(t):
    for i, (k, a, b) in enumerate(S):
        if a <= t < b: return i
    return len(S) - 1

def background(t):
    i = scene_at(t); k, a, b = S[i]
    z = 1 + 0.04 * (t - a) / (b - a)
    img = BG[k]
    if z > 1.001:
        w, h = int(W * z), int(H * z)
        img = img.resize((w, h), Image.BILINEAR).crop(((w - W) // 2, (h - H) // 2, (w - W) // 2 + W, (h - H) // 2 + H))
    if i > 0 and t - a < 0.35:  # fundido desde la escena anterior
        pk = S[i - 1][0]
        img = Image.blend(BG[pk], img, ease((t - a) / 0.35))
    return img.convert('RGBA')

# ---------- dibujos ----------
f_t1 = font('InterDisplay-Black.otf', 92); f_t2 = font('InterDisplay-Bold.otf', 62)
f_big = font('InterDisplay-Black.otf', 150); f_lab = font('InterDisplay-Bold.otf', 34)
f_mid = font('InterDisplay-Bold.otf', 70); f_sm = font('Inter-Medium.otf', 44)

def text_c(d, y, s, f, fill, a=1.0, cx=SAFE_CX):
    if a <= 0: return
    w = d.textlength(s, font=f)
    d.text((cx - w / 2 + 3, y + 4), s, font=f, fill=(0, 0, 0, int(160 * a)))
    d.text((cx - w / 2, y), s, font=f, fill=tuple(int(c) for c in fill) + (int(255 * a),))

def sim(d, cx, cy, col, a=1.0, s=1.0):
    if a <= 0: return
    w, h, c = 84 * s, 112 * s, 24 * s
    x0, y0 = cx - w / 2, cy - h / 2
    pts = [(x0, y0), (x0 + w - c, y0), (x0 + w, y0 + c), (x0 + w, y0 + h), (x0, y0 + h)]
    d.polygon(pts, fill=tuple(col) + (int(255 * a),))
    cw, ch = 40 * s, 34 * s
    d.rounded_rectangle((cx - cw / 2, cy - ch / 2 + 10 * s, cx + cw / 2, cy + ch / 2 + 10 * s), 6 * s,
                        fill=(232, 200, 110, int(255 * a)), outline=(150, 120, 50, int(255 * a)), width=2)

def cross(d, cx, cy, r, a):
    if a <= 0: return
    c = RED + (int(255 * a),)
    d.line((cx - r, cy - r, cx + r, cy + r), fill=c, width=14)
    d.line((cx - r, cy + r, cx + r, cy - r), fill=c, width=14)

def check(d, cx, cy, r, a):
    if a <= 0: return
    c = GREEN + (int(255 * a),)
    d.line((cx - r, cy, cx - r * 0.3, cy + r * 0.7, cx + r, cy - r * 0.7), fill=c, width=13, joint='curve')

def heart(d, cx, cy, r, a):
    if a <= 0: return
    c = RED + (int(255 * a),)
    d.ellipse((cx - r, cy - r * 0.75, cx, cy + r * 0.25), fill=c)
    d.ellipse((cx, cy - r * 0.75, cx + r, cy + r * 0.25), fill=c)
    d.polygon([(cx - r * 0.97, cy - r * 0.1), (cx + r * 0.97, cy - r * 0.1), (cx, cy + r * 0.95)], fill=c)

def mix(c1, c2, k): return tuple(int(c1[i] * (1 - k) + c2[i] * k) for i in range(3))

# ---------- subtítulos ----------
WORDS = json.load(open('/home/claude/movilive-reels/src/reel2_words.json'))
def chunks(words, maxw=3, gap=0.35):
    out, cur = [], []
    for w in words:
        if cur and (len(cur) >= maxw or w[1] - cur[-1][2] > gap or cur[-1][0][-1] in '.,:?!…'):
            out.append(cur); cur = []
        cur.append(w)
    if cur: out.append(cur)
    return out
CHUNKS = chunks(WORDS)
f_cap = font('InterDisplay-Bold.otf', 46); CAP_Y = 1402
def draw_caps(d, t):
    for ci, ch in enumerate(CHUNKS):
        t0 = ch[0][1] - 0.06
        nxt = CHUNKS[ci + 1][0][1] - 0.06 if ci + 1 < len(CHUNKS) else 1e9
        t1 = min(ch[-1][2] + 0.35, nxt)
        if not (t0 <= t < t1): continue
        ws = [w[0] for w in ch]; sp = d.textlength(' ', font=f_cap)
        wd = [d.textlength(w, font=f_cap) for w in ws]; tw = sum(wd) + sp * (len(ws) - 1)
        x = SAFE_CX - tw / 2
        d.rounded_rectangle((x - 22, CAP_Y - 10, x + tw + 22, CAP_Y + 62), 16, fill=(8, 10, 20, 205))
        for w, ww, wt in zip(ws, wd, ch):
            act = wt[1] - 0.04 <= t < wt[2] + 0.12
            d.text((x, CAP_Y), w, font=f_cap, fill=(RED if act else WHITE) + (255,))
            x += ww + sp
        return

# ---------- fotograma ----------
PAIR_X = [SAFE_CX - 270, SAFE_CX, SAFE_CX + 270]
def frame(t):
    img = background(t)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    i = scene_at(t); a0 = S[i][1]; lt = t - a0

    if i == 1:  # el problema: todas en la misma red
        text_c(d, 340, 'Una sola red', f_t1, WHITE, fade(lt, 0, 0.4))
        text_c(d, 450, '= un solo punto de fallo', f_t2, RED, fade(t, 11.0, 11.4))
        sat = fade(t, 4.8, 5.4)
        for k in range(6):
            cx = SAFE_CX - 5 * 65 + k * 130
            sim(d, cx, 720, mix((165, 170, 185), (120, 40, 45), sat), fade(lt, 0.1 + k * 0.08, 0.4 + k * 0.08), 0.95)
        text_c(d, 810, 'MISMA COMPAÑÍA', f_lab, GRAY, fade(lt, 0.6, 1.0))
        cross(d, SAFE_CX, 720, 95, fade(t, 10.6, 10.9))
        text_c(d, 900, 'SIN SEÑAL', f_mid, RED, fade(t, 10.9, 11.2))

    elif i == 2:  # la regla 2+2+2 y por qué
        text_c(d, 300, '2 + 2 + 2', f_big, WHITE, fade(t, 14.6, 15.0))
        tl = [16.5, 17.55, 18.65]
        for p, ((name, col), x) in enumerate(zip(OP, PAIR_X)):
            a = fade(t, tl[p], tl[p] + 0.3)
            down = fade(t, 19.9, 20.3) if p == 1 else 0
            c = mix(col, (60, 62, 70), down)
            sim(d, x - 48, 700, c, a, 0.9); sim(d, x + 48, 700, c, a, 0.9)
            text_c(d, 790, name, f_lab, mix(WHITE, (90, 92, 100), down), a, cx=x)
            if p == 1: cross(d, x, 700, 70, down)
            else: check(d, x, 880, 34, fade(t, 21.0 + p * 0.1, 21.3 + p * 0.1))
        text_c(d, 980, 'Si una cae,', f_t2, WHITE, fade(t, 19.4, 19.8))
        text_c(d, 1060, 'las otras siguen', f_t2, GREEN, fade(t, 21.0, 21.4))

    elif i == 3:  # Movilive une las seis
        text_c(d, 330, '6 SIM', f_t1, WHITE, fade(lt, 0, 0.3))
        text_c(d, 440, '1 señal estable', f_t1, RED, fade(t, 25.0, 25.4))

    elif i == 4:  # interacción
        a1 = fade(lt, 0, 0.3) * (1 - fade(t, 30.0, 30.2))
        text_c(d, 330, 'Comenta', f_t2, WHITE, a1)
        text_c(d, 410, '"DIRECTO"', f_big, RED, a1 * fade(t, 29.2, 29.5))
        a2 = fade(t, 30.05, 30.35) * (1 - fade(t, 34.35, 34.5))
        text_c(d, 340, 'Tus dudas,', f_t1, WHITE, a2)
        text_c(d, 450, 'aquí en comentarios', f_t2, WHITE, a2)
        a3 = fade(t, 34.5, 34.75) * (1 - fade(t, 35.5, 35.65))
        heart(d, SAFE_CX, 395, 70, a3)
        text_c(d, 480, 'Dale a Me gusta', f_t1, WHITE, a3)
        a4 = fade(t, 35.6, 35.85) * (1 - fade(t, 37.55, 37.7))
        text_c(d, 340, 'Compártelo', f_t1, WHITE, a4)
        text_c(d, 450, 'con quien lo necesite', f_t2, WHITE, fade(t, 36.7, 37.0) * a4)
        a5 = fade(t, 37.65, 37.9)
        text_c(d, 340, 'Síguenos', f_t1, WHITE, a5)
        text_c(d, 460, '@movilive.global', f_mid, RED, a5)

    else:  # cierre de marca
        if i == 0: pass
        else:
            lw = 820; lg = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
            la = fade(lt, 0.0, 0.5)
            lg.putalpha(lg.split()[3].point(lambda v: int(v * la)))
            ov.alpha_composite(lg, (SAFE_CX - lw // 2, 640))
            yb = 640 + lg.height + 60
            text_c(d, yb, 'Inteligencia creativa para el', f_sm, WHITE, fade(t, 40.55, 40.95))
            text_c(d, yb + 58, 'mundo audiovisual y digital', f_sm, WHITE, fade(t, 42.35, 42.75))
            text_c(d, 1250, '@movilive.global', f_mid, RED, fade(t, 44.05, 44.5))

    img.alpha_composite(ov)
    top = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dt = ImageDraw.Draw(top)
    if t < 39.1: draw_caps(dt, t)
    ka = 1 - fade(t, 38.85, 39.15)
    if ka > 0 and t > 4.0:
        lg = LOGO_SMALL.copy(); lg.putalpha(LOGO_SMALL.split()[3].point(lambda v: int(v * ka * fade(t, 4.0, 4.4))))
        top.alpha_composite(lg, LOGO_POS)
    img.alpha_composite(top)
    return img.convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1]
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
