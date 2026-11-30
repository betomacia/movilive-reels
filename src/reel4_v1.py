"""Reel 4 — Cómo funciona: sin servidor propio, nube Movilive, punto a multipunto, decodificador y SRT.
Reutiliza primitivas de reel2_v4 y el fondo de circuitos de reel3_v1. Render SIN audio.
Uso: python3 reel4_v1.py salida.mp4 | python3 reel4_v1.py prev 1,5 | python3 reel4_v1.py portada ruta.jpg
"""
import json, math, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw
import reel3_v1 as V
import reel2_v4 as R
from reel2_v4 import (W, H, FPS, RED, WHITE, GRAY, GREEN, SAFE_CX, font, ease, fade, pop, text_c, text_scaled, chip,
                      cross, check, bubble, mix, logo, LOGO_SMALL, LOGO_POS, f_t1, f_t2, f_lab, f_mid, f_sm, f_chip)
sys.path.insert(0, '/home/claude')
from estudio import clean_alpha

TOTAL = 43.2
CYAN = (70, 190, 255)
EQUIPO = clean_alpha(Image.open('/home/claude/fotos/cut_front_fix.png'))
def equipo_icon(h):
    e = EQUIPO; return e.resize((int(e.width * h / e.height), h), Image.LANCZOS)

R.SHOTS[:] = [
    (0.00, 2.85, 'circuit', 1.0, 1.0, .5, .5, 1.0),
    (2.85, 4.95, 'dark', 1.0, 1.0, .5, .5, 1.0),
    (4.95, 7.30, 'esp1', 1.10, 1.02, .50, .45, .50),
    (7.30, 10.90, 'dark', 1.0, 1.0, .5, .5, 1.0),
    (10.90, 12.70, 'esp2', 1.05, 1.18, .45, .45, .45),
    (12.70, 14.55, 'b_con', 1.15, 1.02, .50, .48, .40),
    (14.55, 19.55, 'dark', 1.0, 1.0, .5, .5, 1.0),
    (19.55, 20.75, 'dark', 1.0, 1.0, .5, .5, 1.0),
    (20.75, 23.00, 'd_fre', 1.15, 1.35, .50, .50, .55),
    (23.00, 25.65, 'd_con', 1.30, 1.55, .50, .50, .60),
    (25.65, 29.45, 'circuit', 1.0, 1.0, .5, .5, .70),
    (29.45, 32.55, 'esp3', 1.0, 1.12, .50, .45, .42),
    (32.55, 35.10, 'b_frente', 1.0, 1.10, .50, .50, .40),
    (35.10, TOTAL, 'circuit', 1.0, 1.0, .5, .5, 1.0),
]

# ---------- iconos ----------
def server_rack(d, cx, cy, s, col, a=1.0):
    if a <= 0: return
    c = tuple(col) + (int(255 * a),)
    for k in range(3):
        y = cy - 90 * s + k * 62 * s
        d.rounded_rectangle((cx - 80 * s, y, cx + 80 * s, y + 50 * s), 8 * s, outline=c, width=max(2, int(6 * s)))
        d.ellipse((cx + 45 * s, y + 18 * s, cx + 59 * s, y + 32 * s), fill=c)
        d.line((cx - 60 * s, y + 25 * s, cx + 10 * s, y + 25 * s), fill=c, width=max(2, int(5 * s)))

def cloud(d, cx, cy, s, col, a=1.0, fill=None):
    if a <= 0: return
    c = tuple(col) + (int(255 * a),)
    f = (tuple(fill) + (int(230 * a),)) if fill else c
    for (dx, dy, r) in ((-60, 10, 48), (0, -15, 66), (62, 10, 48)):
        d.ellipse((cx + (dx - r) * s, cy + (dy - r) * s, cx + (dx + r) * s, cy + (dy + r) * s), fill=f)
    d.rounded_rectangle((cx - 108 * s, cy + 5 * s, cx + 108 * s, cy + 58 * s), 26 * s, fill=f)

def waves_up(d, x, y, t, col, n=3, spread=1.0):
    for k in range(n):
        u = (t * 0.9 + k / n) % 1
        r = 30 + 160 * u * spread
        d.arc((x - r, y - r, x + r, y + r), 235, 305, fill=tuple(col) + (int(230 * (1 - u)),), width=7)

def packet_line(d, p0, p1, t, col, a=1.0, speed=1.2, phase=0.0, width=7):
    if a <= 0: return
    q = (p0[0] + (p1[0] - p0[0]) * a, p0[1] + (p1[1] - p0[1]) * a)
    d.line((p0, q), fill=tuple(col) + (220,), width=width)
    if a >= 1:
        for k in range(2):
            u = (t * speed + phase + k * 0.5) % 1
            x, y = p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(255, 255, 255, 235))

# ---------- globo con servidores ----------
CITIES = [(-3.7, 40.4), (-0.1, 51.5), (8.7, 50.1), (-74, 40.7), (-93.6, 41.6), (-122.3, 37.8), (-46.6, -23.5),
          (-58.4, -34.6), (-70.6, -33.4), (28.0, -26.2), (55.3, 25.2), (72.9, 19.1), (103.8, 1.35), (139.7, 35.7), (151.2, -33.9)]
def globe(d, cx, cy, r, t, lon0, a=1.0, lit=1.0):
    if a <= 0: return
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(18, 26, 44, int(240 * a)), outline=CYAN + (int(200 * a),), width=4)
    lat0 = math.radians(15)
    def P(lon, lat):
        lo, la = math.radians(lon - lon0), math.radians(lat)
        x = math.cos(la) * math.sin(lo)
        y = math.cos(lat0) * math.sin(la) - math.sin(lat0) * math.cos(la) * math.cos(lo)
        z = math.sin(lat0) * math.sin(la) + math.cos(lat0) * math.cos(la) * math.cos(lo)
        return cx + r * x, cy - r * y, z
    gc = (60, 90, 130, int(150 * a))
    for lat in range(-60, 90, 30):
        pts = [P(lo, lat) for lo in range(-180, 181, 6)]
        for p, q in zip(pts, pts[1:]):
            if p[2] > 0 and q[2] > 0: d.line((p[0], p[1], q[0], q[1]), fill=gc, width=2)
    for lon in range(-180, 180, 30):
        pts = [P(lon, la) for la in range(-90, 91, 6)]
        for p, q in zip(pts, pts[1:]):
            if p[2] > 0 and q[2] > 0: d.line((p[0], p[1], q[0], q[1]), fill=gc, width=2)
    vis = []
    for i, (lo, la) in enumerate(CITIES):
        x, y, z = P(lo, la)
        if z <= 0.05: continue
        k = fade(lit, i / len(CITIES), i / len(CITIES) + 0.1)
        if k <= 0: continue
        ph = (t * 1.3 + i * 0.37) % 1
        rr = 8 + 22 * ph
        d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=RED + (int(200 * (1 - ph) * k * a),), width=3)
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=RED + (int(255 * k * a),), outline=(255, 255, 255, int(255 * k * a)), width=2)
        vis.append((x, y))
    for p, q in zip(vis, vis[1:]):
        d.line((p, q), fill=(255, 255, 255, int(70 * a)), width=2)

# ---------- gráficos ----------
DEST = ['CANAL DE TV', 'STREAMING', 'PRODUCTORA', 'WEB']
def graphics(ov, t):
    d = ImageDraw.Draw(ov)
    if t < 2.85:   # portada
        tg = font('InterDisplay-Black.otf', 46); tw = d.textlength('CÓMO FUNCIONA', font=tg)
        d.rounded_rectangle((SAFE_CX - tw / 2 - 30, 300, SAFE_CX + tw / 2 + 30, 376), 38, fill=RED + (255,))
        d.text((SAFE_CX - tw / 2, 312), 'CÓMO FUNCIONA', font=tg, fill=(255, 255, 255, 255))
        fb = font('InterDisplay-Black.otf', 122)
        text_c(d, 440, '¿HACE FALTA', fb, WHITE)
        text_c(d, 580, 'UN SERVIDOR?', fb, RED)
        server_rack(d, SAFE_CX, 1040, 1.6, (200, 210, 230))
    elif t < 4.95:   # Con Movilive… no.
        server_rack(d, SAFE_CX, 960, 1.4, (150, 160, 180), 1)
        cross(d, SAFE_CX, 920, 170, fade(t, 4.34, 4.5), 26)
        sc = pop(t, 3.42, 0.35)
        if sc > 0:
            lw = max(4, int(560 * sc)); lg = logo.resize((lw, max(2, int(logo.height * lw / logo.width))), Image.LANCZOS)
            ov.alpha_composite(lg, (SAFE_CX - lw // 2, 520 - lg.height // 2))
        d = ImageDraw.Draw(ov)
        text_c(d, 330, 'Con', f_t2, WHITE, fade(t, 3.3, 3.5))
        text_scaled(ov, 1160, 'NO', 180, RED, pop(t, 4.34, 0.3), 1)
    elif t < 7.30:   # el equipo transmite a la plataforma
        cloud(d, SAFE_CX, 560, 1.25, CYAN, fade(t, 5.0, 5.3), fill=(30, 50, 80))
        text_c(d, 545, 'PLATAFORMA', f_lab, WHITE, fade(t, 6.2, 6.5))
        text_c(d, 585, 'MOVILIVE', f_lab, RED, fade(t, 6.82, 7.0))
        if t > 5.2:
            for k in range(3):
                u = (t * 0.9 + k / 3) % 1
                y = 1050 - 380 * u
                r = 40 + 40 * u
                d.arc((SAFE_CX - r, y - r, SAFE_CX + r, y + r), 220, 320, fill=RED + (int(230 * (1 - u)),), width=8)
        text_c(d, 1180, 'El equipo transmite…', f_t2, WHITE, fade(t, 5.2, 5.5))
    elif t < 10.90:   # nube de Google + servidores en todo el mundo
        lon0 = -30 + (t - 7.3) * 14
        globe(d, SAFE_CX, 860, 330, t, lon0, fade(t, 7.3, 7.6), fade(t, 9.0, 10.6) if t > 9.0 else 0)
        cloud(d, SAFE_CX, 420, 0.95, CYAN, fade(t, 7.4, 7.7), fill=(30, 50, 80))
        text_c(d, 410, 'Nube de Google', font('InterDisplay-Bold.otf', 40), WHITE, fade(t, 8.4, 8.7))
        text_c(d, 1230, 'Servidores en todo el mundo', f_t2, WHITE, fade(t, 9.1, 9.4))
    elif t < 12.70:
        chip(d, SAFE_CX, 360, 'DESDE CUALQUIER LUGAR', RED, fade(t, 11.35, 11.55))
        R.live_pin(d, SAFE_CX, 760, t, fade(t, 11.0, 11.2)) if hasattr(R, 'live_pin') else V.live_pin(d, SAFE_CX, 760, t, fade(t, 11.0, 11.2))
    elif t < 14.55:
        chip(d, SAFE_CX, 360, 'BAJO RETARDO', GREEN, fade(t, 13.45, 13.65))
        # cronómetro
        a = fade(t, 12.8, 13.0); cx, cy, r = SAFE_CX, 820, 150
        if a > 0:
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, int(255 * a)), width=12)
            d.rectangle((cx - 22, cy - r - 40, cx + 22, cy - r - 10), fill=(255, 255, 255, int(255 * a)))
            ang = -math.pi / 2 + (t - 12.8) * 9
            d.line((cx, cy, cx + r * 0.8 * math.cos(ang), cy + r * 0.8 * math.sin(ang)), fill=RED + (255,), width=10)
            d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=RED + (255,))
    elif t < 19.55:   # punto a multipunto
        text_c(d, 320, 'PUNTO A MULTIPUNTO', font('InterDisplay-Black.otf', 80), WHITE, fade(t, 15.4, 15.7))
        eq = equipo_icon(260); a = fade(t, 14.6, 14.9)
        if a > 0:
            e2 = eq.copy(); e2.putalpha(eq.split()[3].point(lambda v: int(v * a)))
            ov.alpha_composite(e2, (SAFE_CX - eq.width // 2, 470))
        d = ImageDraw.Draw(ov)
        cpos = (SAFE_CX, 900)
        packet_line(d, (SAFE_CX, 740), (SAFE_CX, cpos[1] - 50), t, RED, fade(t, 14.9, 15.4))
        cloud(d, cpos[0], cpos[1], 0.8, CYAN, fade(t, 15.2, 15.5), fill=(30, 50, 80))
        if t > 15.5: text_c(d, cpos[1] - 10, 'MOVILIVE', f_lab, WHITE, fade(t, 15.5, 15.7))
        xs = [SAFE_CX - 330, SAFE_CX - 110, SAFE_CX + 110, SAFE_CX + 330]
        for k, (x, name) in enumerate(zip(xs, DEST)):
            tt = 17.6 + k * 0.25
            packet_line(d, (cpos[0], cpos[1] + 50), (x, 1120), t, RED, fade(t, tt, tt + 0.35), phase=k * 0.2)
            a2 = fade(t, tt + 0.3, tt + 0.5)
            if a2 > 0:
                d.rounded_rectangle((x - 100, 1130, x + 100, 1200), 16, fill=(30, 32, 44, int(240 * a2)), outline=RED + (int(255 * a2),), width=3)
                ff = font('InterDisplay-Bold.otf', 26); w = d.textlength(name, font=ff)
                d.text((x - w / 2, 1150), name, font=ff, fill=(255, 255, 255, int(255 * a2)))
        text_c(d, 1240, '1 señal → varios destinos', f_t2, GREEN, fade(t, 18.4, 18.7))
    elif t < 20.75:
        text_scaled(ov, 700, '¿CÓMO LA', 130, WHITE, pop(t, 19.8, 0.3), 1)
        text_scaled(ov, 850, 'RECIBES?', 130, RED, pop(t, 20.0, 0.3), 1)
    elif t < 23.0:
        chip(d, SAFE_CX, 360, 'DECODIFICADOR MOVILIVE', RED, fade(t, 21.1, 21.3))
        text_c(d, 1180, 'directo a tu mezclador', f_t2, WHITE, fade(t, 22.7, 22.95))
    elif t < 25.65:
        chip(d, SAFE_CX - 150, 380, 'SDI', (230, 180, 40), fade(t, 23.94, 24.1))
        chip(d, SAFE_CX + 150, 380, 'HDMI', (40, 130, 230), fade(t, 24.66, 24.85))
    elif t < 29.45:   # SRT → vMix, OBS, VLC
        text_scaled(ov, 360, 'SRT', 220, CYAN, pop(t, 26.02, 0.3), 1)
        apps = [('vMix', 26.98), ('OBS', 27.7), ('VLC', 28.5)]
        for k, (name, tt) in enumerate(apps):
            y = 720 + k * 150
            packet_line(d, (SAFE_CX, 640), (SAFE_CX, y - 10), t, CYAN, fade(t, tt - 0.2, tt), phase=k * 0.3, width=5) if k == 0 else None
            sc = pop(t, tt, 0.3)
            if sc > 0:
                bw, bh = 420 * sc, 110 * sc
                d.rounded_rectangle((SAFE_CX - bw / 2, y - bh / 2 + 40, SAFE_CX + bw / 2, y + bh / 2 + 40), 24, fill=(30, 36, 54, 245), outline=CYAN + (255,), width=4)
                text_c(d, y + 40 - 38 * sc, name, font('InterDisplay-Black.otf', max(8, int(70 * sc))), WHITE, 1)
    elif t < 32.55:   # sin servidores, sin instalaciones
        server_rack(d, SAFE_CX - 200, 760, 0.9, (170, 180, 200), fade(t, 29.6, 29.8))
        cross(d, SAFE_CX - 200, 740, 110, fade(t, 30.3, 30.5), 16)
        text_c(d, 380, 'Sin servidores propios', f_t2, WHITE, fade(t, 29.7, 29.95))
        text_c(d, 470, 'Sin instalaciones', f_t2, WHITE, fade(t, 31.2, 31.45))
        # herramienta tachada (llave)
        a = fade(t, 31.2, 31.4)
        if a > 0:
            x, y = SAFE_CX + 200, 740
            d.line((x - 70, y + 70, x + 40, y - 40), fill=(170, 180, 200, int(255 * a)), width=22)
            d.ellipse((x + 20, y - 90, x + 100, y - 10), outline=(170, 180, 200, int(255 * a)), width=18)
            cross(d, x, y, 110, fade(t, 31.7, 31.9), 16)
    elif t < 35.10:   # dudas
        bubble(d, 190, 520, 600, 200, fade(t, 32.65, 32.85))
        if t > 32.65:
            text_c(d, 560, '¿Dudas?', f_t1, (20, 22, 30), fade(t, 32.65, 32.85))
        text_c(d, 830, 'Pregúntanos en comentarios', f_t2, WHITE, fade(t, 33.4, 33.65))
    else:   # cierre
        lw = 820; lg = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
        sc = pop(t, 36.3, 0.4)
        if sc > 0:
            lw2 = max(4, int(lw * sc)); lg2 = lg.resize((lw2, max(2, int(lg.height * lw2 / lw))), Image.LANCZOS)
            ov.alpha_composite(lg2, (SAFE_CX - lw2 // 2, 640 + (lg.height - lg2.height) // 2))
        d = ImageDraw.Draw(ov)
        yb = 640 + lg.height + 60
        text_c(d, yb, 'Inteligencia creativa para el', f_sm, WHITE, fade(t, 37.6, 38.0))
        text_c(d, yb + 58, 'mundo audiovisual y digital', f_sm, WHITE, fade(t, 39.45, 39.85))
        text_c(d, 1250, '@movilive.global', f_mid, RED, fade(t, 41.2, 41.6))
        a1 = fade(t, 35.3, 35.6)
        text_c(d, 330, 'Síguenos y compártelo', f_t2, WHITE, a1)
        sc = pop(t, 35.5, 0.3)
        if sc > 0:
            bw, bh = 300 * sc, 96 * sc; cx, cy = SAFE_CX - 110, 480
            pressed = t > 36.6
            d.rounded_rectangle((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), 24, fill=((60, 62, 74) if pressed else RED) + (255,))
            text_c(d, cy - 30 * sc, 'Siguiendo' if pressed else 'Seguir', font('InterDisplay-Black.otf', max(8, int(50 * sc))), WHITE, 1, cx=cx)
            r = 54 * sc; px = SAFE_CX + 170
            d.ellipse((px - r, cy - r, px + r, cy + r), fill=RED + (255,))
            R.plane(d, px, cy, 30 * sc, 1)

R.WORDS = json.load(open('/home/claude/movilive-reels/src/reel4_words.json'))
R.CHUNKS[:] = R.chunks(R.WORDS)

def frame(t, caps=True):
    img = R.background(t)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); graphics(ov, t); img.alpha_composite(ov)
    top = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dt = ImageDraw.Draw(top)
    if caps and 2.85 <= t < 35.1: R.draw_caps(dt, t)
    ka = 1 - fade(t, 34.9, 35.15)
    if ka > 0 and t > 2.85:
        lg = LOGO_SMALL.copy(); lg.putalpha(LOGO_SMALL.split()[3].point(lambda v: int(v * ka * fade(t, 2.85, 3.2))))
        top.alpha_composite(lg, LOGO_POS)
    img.alpha_composite(top)
    return img.convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1]
    if out == 'portada':
        frame(1.0, caps=False).save(sys.argv[2], quality=94); sys.exit()
    if len(sys.argv) > 2:
        for tt in [float(x) for x in sys.argv[2].split(',')]: frame(tt).save(f'{out}_{tt:05.1f}.png')
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for n in range(int(round(TOTAL * FPS))): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
