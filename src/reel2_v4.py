"""Reel 2 v4 — Consejo #1: ¿Qué SIM elegir para el directo?
Más dinámico: cambio de imagen cada 1-3 s al ritmo de la voz, zooms, cortes con barrido y gráficos animados.
Render SIN audio (la voz final se mezcla aparte).
Uso: python3 reel2_v3.py salida.mp4  |  python3 reel2_v3.py prev 1,5,15
"""
import json, math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
F = '/usr/share/fonts/opentype/inter/'
def font(n, s): return ImageFont.truetype(F + n, s)
RED = (226, 24, 32); WHITE = (240, 243, 248); GRAY = (150, 160, 180); GREEN = (40, 205, 115)
OP = [('MOVISTAR', (70, 150, 255)), ('VODAFONE', (235, 60, 60)), ('ORANGE', (255, 140, 30))]
SAFE_CX = 491
FO = '/home/claude/fotos/'
VID = '/home/claude/movilive-reels/videos/'
TOTAL = 45.9

def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def fade(t, a, b): return ease((t - a) / max(1e-6, b - a))
def pop(t, a, d=0.35):  # escala con rebote 0 -> 1.12 -> 1
    x = (t - a) / d
    if x <= 0: return 0
    if x >= 1: return 1
    return ease(x / 0.6) * 1.12 if x < 0.6 else 1.12 - 0.12 * ease((x - 0.6) / 0.4)

# ---------- imágenes ----------
def L(name): return Image.open(FO + name).convert('RGB')
IMG = {
    'cover': Image.open(VID + 'movilive_reel2_portada_v2.jpg').convert('RGB'),
    'frente': L('movilive_equipo_frente_v1.jpg'), 'logo': L('movilive_equipo_logo_v1.jpg'),
    'conect': L('movilive_equipo_conectores_v1.jpg'), 'estudio': L('movilive_equipo_estudio_v1.jpg'),
    'trasera': L('movilive_equipo_trasera_v1.jpg'),
    'b_frente': L('movilive_bolso_frente_v1.jpg'), 'b_pant': L('movilive_bolso_lateral_pantalla_v1.jpg'),
    'b_con': L('movilive_bolso_lateral_conectores_v1.jpg'), 'b_cer': L('movilive_bolso_lateral_cerrado_v1.jpg'),
    'd_fre': L('movilive_decodificador_frente_v1.jpg'), 'd_con': L('movilive_decodificador_conectores_v1.jpg'),
    'bat': L('movilive_bateria_frente_v1.jpg'), 'bat_e': L('movilive_bateria_etiqueta_v1.jpg'),
    'esp1': L('movilive_espalda_1_v1.jpg'), 'esp2': L('movilive_espalda_2_v1.jpg'), 'esp3': L('movilive_espalda_3_v1.jpg'),
    'dark': Image.new('RGB', (W, H), (9, 11, 19)),
}
IMG = {k: np.asarray(v, np.float32) for k, v in IMG.items()}

# (inicio, fin, imagen, zoom inicial, zoom final, foco x, foco y, brillo)
SHOTS = [
    (0.00, 2.15, 'cover', 1.00, 1.05, .50, .45, 1.0),
    (2.15, 4.00, 'frente', 1.75, 2.05, .50, .23, .85),
    (4.00, 5.40, 'esp1', 1.05, 1.15, .50, .45, .45),
    (5.40, 6.10, 'b_pant', 1.10, 1.20, .50, .45, .45),
    (6.10, 7.00, 'esp2', 1.10, 1.18, .45, .45, .45),
    (7.00, 7.90, 'b_cer', 1.05, 1.15, .50, .45, .45),
    (7.90, 9.90, 'esp1', 1.15, 1.05, .50, .40, .45),
    (9.90, 13.20, 'b_pant', 1.00, 1.08, .50, .45, .32),
    (13.20, 14.50, 'conect', 1.20, 1.40, .45, .45, .75),
    (14.50, 16.20, 'dark', 1.0, 1.0, .5, .5, 1.0),
    (16.20, 19.30, 'frente', 1.00, 1.10, .50, .45, .40),
    (19.30, 22.30, 'dark', 1.0, 1.0, .5, .5, 1.0),
    (22.30, 23.50, 'logo', 1.25, 1.05, .50, .40, .35),
    (23.50, 26.70, 'estudio', 1.00, 1.08, .50, .50, .55),
    (26.70, 30.10, 'esp3', 1.00, 1.12, .50, .45, .60),
    (30.10, 32.30, 'b_con', 1.05, 1.18, .50, .48, .42),
    (32.30, 34.40, 'conect', 1.10, 1.25, .45, .48, .42),
    (34.40, 35.60, 'esp1', 1.10, 1.02, .50, .45, .42),
    (35.60, 37.60, 'esp2', 1.15, 1.05, .50, .45, .55),
    (37.60, 39.10, 'b_frente', 1.00, 1.10, .50, .50, .38),
    (39.10, TOTAL, 'dark', 1.0, 1.0, .5, .5, 1.0),
]
def shot_at(t):
    for i, s in enumerate(SHOTS):
        if s[0] <= t < s[1]: return i
    return len(SHOTS) - 1

def render_shot(i, t):
    a, b, k, z0, z1, fx, fy, br = SHOTS[i]
    lt = t - a; p = (t - a) / (b - a)
    z = z0 + (z1 - z0) * ease(p) + 0.06 * (1 - ease(lt / 0.3))  # empujón al entrar
    src = IMG[k]
    if z <= 1.001 and k in ('dark', 'cover'):
        return src * br
    cw, ch = W / z, H / z
    x0 = min(max(fx * W - cw / 2, 0), W - cw); y0 = min(max(fy * H - ch / 2, 0), H - ch)
    im = Image.fromarray(src.astype(np.uint8)).resize((W, H), Image.BILINEAR,
                                                      box=(x0, y0, x0 + cw, y0 + ch))
    return np.asarray(im, np.float32) * br

TR = 0.16
def background(t):
    i = shot_at(t)
    cur = render_shot(i, t)
    lt = t - SHOTS[i][0]
    if i > 0 and lt < TR:  # barrido: entra desde la derecha
        k = ease(lt / TR); prev = render_shot(i - 1, t)
        off = int(W * 0.30 * (1 - k))
        sh = np.roll(cur, off, axis=1)
        cur = prev * (1 - k) + sh * k
        cur = cur + 70 * (1 - k)  # destello
    return Image.fromarray(np.clip(cur, 0, 255).astype(np.uint8)).convert('RGBA')

# ---------- dibujo ----------
f_t1 = font('InterDisplay-Black.otf', 92); f_t2 = font('InterDisplay-Bold.otf', 62)
f_big = font('InterDisplay-Black.otf', 170); f_lab = font('InterDisplay-Bold.otf', 34)
f_mid = font('InterDisplay-Bold.otf', 70); f_sm = font('Inter-Medium.otf', 44)
f_chip = font('InterDisplay-Black.otf', 54)

def text_c(d, y, s, f, fill, a=1.0, cx=SAFE_CX):
    if a <= 0: return
    w = d.textlength(s, font=f)
    d.text((cx - w / 2 + 3, y + 4), s, font=f, fill=(0, 0, 0, int(170 * a)))
    d.text((cx - w / 2, y), s, font=f, fill=tuple(int(c) for c in fill) + (int(255 * a),))

def text_scaled(ov, y, s, size, fill, sc, a=1.0, fname='InterDisplay-Black.otf', cx=SAFE_CX):
    if a <= 0 or sc <= 0.01: return
    f = font(fname, max(8, int(size * sc)))
    d = ImageDraw.Draw(ov); text_c(d, y + size * (1 - sc) / 2, s, f, fill, a, cx=cx)

def chip(d, cx, y, s, col, a):
    if a <= 0: return
    w = d.textlength(s, font=f_chip)
    d.rounded_rectangle((cx - w / 2 - 28, y, cx + w / 2 + 28, y + 84), 42, fill=tuple(col) + (int(235 * a),))
    d.text((cx - w / 2, y + 10), s, font=f_chip, fill=(255, 255, 255, int(255 * a)))

def sim(d, cx, cy, col, a=1.0, s=1.0):
    if a <= 0: return
    w, h, c = 84 * s, 112 * s, 24 * s
    x0, y0 = cx - w / 2, cy - h / 2
    d.polygon([(x0, y0), (x0 + w - c, y0), (x0 + w, y0 + c), (x0 + w, y0 + h), (x0, y0 + h)], fill=tuple(col) + (int(255 * a),))
    cw, ch = 40 * s, 34 * s
    d.rounded_rectangle((cx - cw / 2, cy - ch / 2 + 10 * s, cx + cw / 2, cy + ch / 2 + 10 * s), 6 * s,
                        fill=(232, 200, 110, int(255 * a)), outline=(150, 120, 50, int(255 * a)), width=2)

def bars(d, cx, by, level, col, a=1.0, s=1.0):  # 4 barras de señal, level 0..4 (float)
    if a <= 0: return
    bw, gap = 34 * s, 14 * s
    x = cx - (4 * bw + 3 * gap) / 2
    for k in range(4):
        h = (40 + 38 * k) * s
        on = max(0, min(1, level - k))
        d.rounded_rectangle((x, by - h, x + bw, by), 6, fill=(70, 74, 86, int(200 * a)))
        if on > 0:
            d.rounded_rectangle((x, by - h * on, x + bw, by), 6, fill=tuple(col) + (int(255 * a),))
        x += bw + gap

def cross(d, cx, cy, r, a, w=14):
    if a <= 0: return
    c = RED + (int(255 * a),)
    d.line((cx - r, cy - r, cx + r, cy + r), fill=c, width=w); d.line((cx - r, cy + r, cx + r, cy - r), fill=c, width=w)

def check(d, cx, cy, r, a):
    if a <= 0: return
    d.line((cx - r, cy, cx - r * 0.3, cy + r * 0.7, cx + r, cy - r * 0.7), fill=GREEN + (int(255 * a),), width=13, joint='curve')

def heart(d, cx, cy, r, a):
    if a <= 0 or r <= 1: return
    c = RED + (int(255 * a),)
    d.ellipse((cx - r, cy - r * 0.75, cx, cy + r * 0.25), fill=c); d.ellipse((cx, cy - r * 0.75, cx + r, cy + r * 0.25), fill=c)
    d.polygon([(cx - r * 0.97, cy - r * 0.1), (cx + r * 0.97, cy - r * 0.1), (cx, cy + r * 0.95)], fill=c)

def plane(d, cx, cy, r, a):  # icono de compartir (avión de papel)
    if a <= 0 or r <= 1: return
    c = (255, 255, 255, int(255 * a))
    d.polygon([(cx - r, cy), (cx + r, cy - r * 0.8), (cx + r * 0.25, cy + r * 0.85)], fill=c)
    d.polygon([(cx - r * 0.05, cy + r * 0.12), (cx + r, cy - r * 0.8), (cx + r * 0.05, cy + r * 0.55)], fill=(200, 205, 215, int(255 * a)))

def bubble(d, x0, y0, w, h, a, col=(250, 250, 252)):
    if a <= 0: return
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 34, fill=tuple(col) + (int(245 * a),))
    d.polygon([(x0 + 60, y0 + h - 2), (x0 + 40, y0 + h + 40), (x0 + 110, y0 + h - 2)], fill=tuple(col) + (int(245 * a),))

def tower(d, cx, by, s, col, a):
    if a <= 0: return
    c = tuple(col) + (int(255 * a),)
    d.line((cx, by - 220 * s, cx - 70 * s, by), fill=c, width=int(10 * s)); d.line((cx, by - 220 * s, cx + 70 * s, by), fill=c, width=int(10 * s))
    d.line((cx - 40 * s, by - 90 * s, cx + 40 * s, by - 90 * s), fill=c, width=int(8 * s))
    d.ellipse((cx - 16 * s, by - 236 * s, cx + 16 * s, by - 204 * s), fill=c)
    for k, r in enumerate((60, 100)):
        bb = (cx - r * s, by - 220 * s - r * s, cx + r * s, by - 220 * s + r * s)
        d.arc(bb, 200, 250, fill=c, width=int(9 * s)); d.arc(bb, 290, 340, fill=c, width=int(9 * s))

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

logo = Image.open('/mnt/user-data/uploads/89c967e9-image.png').convert('RGBA')
LOGO_SMALL = logo.resize((int(logo.width * 66 / logo.height), 66), Image.LANCZOS)
LOGO_POS = (SAFE_CX - LOGO_SMALL.width // 2, 226)

# ---------- capas gráficas ----------
PX = [SAFE_CX - 270, SAFE_CX, SAFE_CX + 270]
def graphics(ov, t):
    d = ImageDraw.Draw(ov)
    # 2.15-4.0 riesgo: pulso rojo sobre las ranuras SIM
    if 2.15 <= t < 4.0:
        ph = (t - 2.15) * 2.2 % 1
        d.rounded_rectangle((105, 690, 940, 885), 30, outline=RED + (int(255 * (1 - ph)),), width=int(6 + 10 * (1 - ph)))
        text_scaled(ov, 400, 'EL RIESGO', 120, RED, pop(t, 2.7), 1)
    # 4.0-7.9 red saturada: torre + chips de lugares
    if 4.0 <= t < 7.9:
        sat = fade(t, 4.8, 5.4)
        d.rounded_rectangle((SAFE_CX - 330, 540, SAFE_CX + 330, 1260), 40, fill=(8, 10, 18, int(165 * fade(t, 4.0, 4.2))))
        tower(d, SAFE_CX, 830, 1.2, mix(WHITE, RED, sat), fade(t, 4.0, 4.2))
        lv = 4 - 3.6 * fade(t, 4.9, 5.6) + 0.3 * math.sin(t * 25) * sat
        bars(d, SAFE_CX, 1010, lv, mix(GREEN, RED, sat), fade(t, 4.05, 4.25), 1.2)
        text_c(d, 1040, 'RED SATURADA', f_t2, RED, fade(t, 4.9, 5.2))
        for k, (s, tt) in enumerate((('PARTIDO', 5.42), ('CONCIERTO', 6.24), ('EVENTO', 7.1))):
            chip(d, SAFE_CX, 1150 + k * 0, s, (30, 32, 44), fade(t, tt, tt + 0.12) * (1 - fade(t, [6.2, 7.05, 7.85][k], [6.25, 7.1, 7.9][k])))
    # 7.9-9.9 sin cobertura: barras que caen a 0
    if 7.9 <= t < 9.9:
        lv = 4 * (1 - fade(t, 8.5, 9.2))
        d.rounded_rectangle((SAFE_CX - 360, 560, SAFE_CX + 360, 1010), 40, fill=(8, 10, 18, int(170 * fade(t, 7.9, 8.1))))
        bars(d, SAFE_CX, 820, lv, mix(GREEN, RED, fade(t, 8.5, 9.0)), 1, 2.0)
        text_c(d, 870, 'SIN COBERTURA', f_t1, RED, fade(t, 8.9, 9.2))
    # 9.9-13.2 seis SIM de la misma red, todas caen
    if 9.9 <= t < 13.2:
        sat = fade(t, 10.0, 10.5)
        for k in range(6):
            sim(d, SAFE_CX - 5 * 65 + k * 130, 700 + 8 * math.sin(t * 9 + k) * sat, mix((165, 170, 185), (120, 40, 45), sat), fade(t, 9.9 + k * 0.05, 10.1 + k * 0.05), 0.95)
        text_c(d, 800, 'LA MISMA COMPAÑÍA', f_lab, GRAY, fade(t, 10.0, 10.3))
        cross(d, SAFE_CX, 700, 110, fade(t, 10.7, 10.9), 18)
        text_scaled(ov, 880, 'SIN SEÑAL', 130, RED, pop(t, 10.8), 1)
        k6 = fade(t, 12.2, 12.4)
        text_c(d, 1060, '...aunque lleves 6 SIM', f_t2, WHITE, k6)
    # 13.2-14.5 la regla
    if 13.2 <= t < 14.5:
        text_scaled(ov, 500, 'LA REGLA', 150, WHITE, pop(t, 13.35), 1)
    # 14.5-16.2 2+2+2 cinético
    if 14.5 <= t < 16.2:
        for k, x in enumerate(PX):
            a = fade(t, 14.6 + k * 0.18, 14.75 + k * 0.18)
            sc = pop(t, 14.6 + k * 0.18, 0.3)
            if sc > 0: text_scaled(ov, 560, '2', 260, OP[k][1], sc, a, cx=PX[k])
            if sc > 0:
                f = font('InterDisplay-Black.otf', 260); dd = ImageDraw.Draw(ov)
        d = ImageDraw.Draw(ov)
        for k in range(2):
            text_c(d, 600, '+', font('InterDisplay-Black.otf', 160), WHITE, fade(t, 14.8 + k * 0.18, 14.9 + k * 0.18), cx=(PX[k] + PX[k + 1]) / 2)
        text_c(d, 900, 'SIM de cada operador', f_t2, WHITE, fade(t, 15.2, 15.5))
    # 16.2-19.3 los tres operadores
    if 16.2 <= t < 19.3:
        tl = [16.5, 17.55, 18.65]
        for p, ((name, col), x) in enumerate(zip(OP, PX)):
            sc = pop(t, tl[p], 0.3)
            if sc <= 0: continue
            sim(d, x - 50, 700, col, 1, 0.95 * sc); sim(d, x + 50, 700, col, 1, 0.95 * sc)
            text_c(d, 800, name, f_lab, WHITE, fade(t, tl[p], tl[p] + 0.2), cx=x)
        text_c(d, 400, '2 + 2 + 2', f_t1, WHITE, 1)
    # 19.3-22.3 una cae, las otras siguen
    if 19.3 <= t < 22.3:
        for p, ((name, col), x) in enumerate(zip(OP, PX)):
            a = fade(t, 19.3 + p * 0.08, 19.5 + p * 0.08)
            down = fade(t, 19.9, 20.3) if p == 1 else 0
            c = mix(col, (75, 77, 86), down)
            top = (x, 1000 - 220 * 0.95)
            if p != 1 or t < 19.95:  # ondas que salen de la antena
                for k in range(3):
                    u = (t * 0.9 + k / 3 + p * 0.2) % 1
                    r = 30 + 150 * u
                    al = int(230 * (1 - u) * a)
                    bb = (top[0] - r, top[1] - r, top[0] + r, top[1] + r)
                    d.arc(bb, 200, 340, fill=tuple(col) + (al,), width=7)
            tower(d, x, 1000, 0.95, c, a)
            text_c(d, 1025, name, f_lab, mix(WHITE, (100, 100, 110), down), a, cx=x)
            if p == 1: cross(d, x, 880, 80, down, 16)
            else: check(d, x, 1130, 36, fade(t, 20.9 + p * 0.1, 21.1 + p * 0.1))
        text_c(d, 420, 'Si una cae,', f_t1, WHITE, fade(t, 19.35, 19.6))
        text_c(d, 530, 'las otras siguen', f_t2, GREEN, fade(t, 20.6, 20.9))
    # 22.3-23.5 ¡Movilive! golpe de marca
    if 22.3 <= t < 23.5:
        sc = pop(t, 22.5, 0.35)
        if sc > 0:
            lw = int(760 * sc); lg = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
            ov.alpha_composite(lg, (SAFE_CX - lw // 2, 470 - lg.height // 2))
    # 23.5-26.7 seis líneas que se unen en una
    if 23.5 <= t < 26.7:
        cols = [OP[0][1], OP[0][1], OP[1][1], OP[1][1], OP[2][1], OP[2][1]]
        M = (SAFE_CX + 150, 860)
        gr = fade(t, 23.6, 24.6)
        for k in range(6):
            p0 = (120, 600 + k * 105)
            sim(d, p0[0], p0[1], cols[k], fade(t, 23.5 + k * 0.05, 23.7 + k * 0.05), 0.55)
            q = (p0[0] + (M[0] - p0[0]) * gr, p0[1] + (M[1] - p0[1]) * gr)
            d.line((p0[0] + 30, p0[1], q[0], q[1]), fill=tuple(cols[k]) + (230,), width=8)
            u = (t * 1.3 + k * 0.17) % 1
            if gr >= 1: d.ellipse((p0[0] + (M[0] - p0[0]) * u - 9, p0[1] + (M[1] - p0[1]) * u - 9, p0[0] + (M[0] - p0[0]) * u + 9, p0[1] + (M[1] - p0[1]) * u + 9), fill=(255, 255, 255, 230))
        one = fade(t, 24.6, 25.0)
        if one > 0:
            d.line((M[0], M[1], M[0] + 230 * one, M[1]), fill=RED + (255,), width=22)
            d.ellipse((M[0] - 22, M[1] - 22, M[0] + 22, M[1] + 22), fill=(255, 255, 255, 255))
        text_c(d, 380, '6 SIM', f_t1, WHITE, fade(t, 23.6, 23.9))
        text_c(d, 1130, '1 señal estable', f_t1, RED, fade(t, 25.6, 25.9))
    # 26.7-30.1 comenta DIRECTO
    if 26.7 <= t < 30.1:
        text_c(d, 380, 'Más consejos', f_t1, WHITE, fade(t, 26.8, 27.1) * (1 - fade(t, 28.3, 28.5)))
        a = fade(t, 28.4, 28.6)
        bubble(d, 190, 470, 600, 210, a)
        n = int(len('DIRECTO') * fade(t, 29.2, 29.8)) if t >= 29.2 else 0
        cur = '|' if (t * 3) % 1 < 0.5 and n < 7 else ''
        if a > 0:
            d.text((240, 495), 'Comenta', font=f_lab, fill=(110, 115, 130, int(255 * a)))
            d.text((240, 540), 'DIRECTO'[:n] + cur, font=f_mid, fill=RED + (int(255 * a),))
    # 30.1-34.4 dudas en comentarios
    if 30.1 <= t < 34.4:
        text_c(d, 380, 'Tus dudas,', f_t1, WHITE, fade(t, 30.15, 30.4))
        text_c(d, 490, 'aquí en comentarios', f_t2, WHITE, fade(t, 32.3, 32.6))
        for k, (x, y, tt) in enumerate(((150, 650, 30.6), (520, 760, 31.1), (230, 900, 31.6))):
            a = fade(t, tt, tt + 0.15)
            if a <= 0: continue
            bubble(d, x, y, 300, 110, a, (255, 255, 255) if k != 1 else (226, 24, 32))
            d.text((x + 125, y + 8), '?', font=f_mid, fill=((20, 22, 30) if k != 1 else (255, 255, 255)) + (int(255 * a),))
    # 34.4-35.6 me gusta
    if 34.4 <= t < 35.6:
        sc = pop(t, 34.5, 0.35)
        heart(d, SAFE_CX, 640, 170 * sc, 1)
        text_c(d, 880, 'Dale a Me gusta', f_t1, WHITE, fade(t, 34.6, 34.85))
    # 35.6-37.6 compartir
    if 35.6 <= t < 37.6:
        sc = pop(t, 35.65, 0.35)
        d.ellipse((SAFE_CX - 170 * sc, 640 - 170 * sc, SAFE_CX + 170 * sc, 640 + 170 * sc), fill=RED + (240,))
        plane(d, SAFE_CX + 10 * math.sin(t * 4), 640 - 6 * math.cos(t * 4), 95 * sc, 1)
        text_c(d, 880, 'Compártelo', f_t1, WHITE, fade(t, 35.7, 35.95))
        text_c(d, 990, 'con quien lo necesite', f_t2, WHITE, fade(t, 36.7, 36.95))
    # 37.6-39.1 síguenos: botón seguir con toque
    if 37.6 <= t < 39.1:
        d.rounded_rectangle((SAFE_CX - 330, 390, SAFE_CX + 330, 860), 40, fill=(8, 10, 18, int(165 * fade(t, 37.6, 37.8))))
        text_c(d, 420, 'Síguenos', f_t1, WHITE, fade(t, 37.65, 37.9))
        pressed = t > 38.4
        sc = pop(t, 37.75, 0.3) * (0.94 if 38.35 < t < 38.5 else 1)
        if sc > 0:
            bw, bh = 420 * sc, 120 * sc
            col = (60, 62, 74) if pressed else RED
            d.rounded_rectangle((SAFE_CX - bw / 2, 640 - bh / 2, SAFE_CX + bw / 2, 640 + bh / 2), 26, fill=col + (255,))
            label = 'Siguiendo' if pressed else 'Seguir'
            text_c(d, 640 - 38 * sc, label, font('InterDisplay-Black.otf', max(8, int(64 * sc))), WHITE, 1)
        text_c(d, 760, '@movilive.global', f_mid, RED, fade(t, 37.9, 38.2))
    # cierre
    if t >= 39.1:
        lt = t - 39.1
        lw = 820; lg = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
        sc = pop(t, 39.25, 0.4)
        if sc > 0:
            lw2 = int(lw * sc); lg2 = lg.resize((lw2, int(lg.height * lw2 / lw)), Image.LANCZOS)
            ov.alpha_composite(lg2, (SAFE_CX - lw2 // 2, 640 + (lg.height - lg2.height) // 2))
        d = ImageDraw.Draw(ov)
        yb = 640 + lg.height + 60
        text_c(d, yb, 'Inteligencia creativa para el', f_sm, WHITE, fade(t, 40.55, 40.95))
        text_c(d, yb + 58, 'mundo audiovisual y digital', f_sm, WHITE, fade(t, 42.35, 42.75))
        text_c(d, 1250, '@movilive.global', f_mid, RED, fade(t, 44.05, 44.5))

def frame(t):
    img = background(t)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    graphics(ov, t)
    img.alpha_composite(ov)
    top = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dt = ImageDraw.Draw(top)
    if t < 39.1: draw_caps(dt, t)
    ka = 1 - fade(t, 38.85, 39.15)
    if ka > 0 and t > 2.15:
        lg = LOGO_SMALL.copy(); lg.putalpha(LOGO_SMALL.split()[3].point(lambda v: int(v * ka * fade(t, 2.15, 2.5))))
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
