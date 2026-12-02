"""Reel 5 — Un botón y estás en directo: conectas, presionas, caminos -> nube Movilive -> bonding -> SRT.
Reutiliza primitivas de reel2_v4 / reel3_v1 / reel4_v1. Render SIN audio.
Uso: python3 reel5_v1.py salida.mp4 | python3 reel5_v1.py prev 1,5 | python3 reel5_v1.py portada ruta.jpg
"""
import json, math, sys, subprocess
from PIL import Image, ImageDraw
import reel4_v1 as F4
import reel3_v1 as V
import reel2_v4 as R
from reel2_v4 import (W, H, FPS, RED, WHITE, GREEN, OP, SAFE_CX, font, ease, fade, pop, text_c, text_scaled, chip,
                      cross, check, bubble, logo, LOGO_SMALL, LOGO_POS, f_t1, f_t2, f_lab, f_mid, f_sm)
from reel4_v1 import cloud, packet_line, equipo_icon, CYAN

TOTAL = 44.5
CTA0, END0 = 33.6, 37.95
DIM = .28
R.SHOTS[:] = [
    (0.00, 2.20, 'circuit', 1.0, 1.0, .5, .5, 1.0),
    (2.20, 3.70, 'dark', 1.0, 1.0, .5, .5, 1.0),
    (3.70, 6.60, 'conect', 1.45, 1.75, .39, .28, .85),
    (6.60, 9.70, 'frente', 1.55, 1.95, .505, .69, .85),
    (9.70, 13.00, 'esp1', 1.0, 1.08, .5, .45, DIM),
    (13.00, 18.00, 'b_pant', 1.0, 1.08, .5, .45, DIM),
    (18.00, 24.50, 'esp2', 1.0, 1.08, .5, .45, DIM),
    (24.50, 28.60, 'b_con', 1.0, 1.08, .5, .45, DIM),
    (28.60, CTA0, 'estudio', 1.0, 1.08, .5, .5, DIM),
    (CTA0, END0, 'esp3', 1.0, 1.10, .5, .45, .42),
    (END0, 99, 'circuit', 1.0, 1.0, .5, .5, 1.0),
]

def view_xy(px, py, t):
    """Posición en pantalla de un punto de la foto original, siguiendo el zoom del plano actual."""
    i = R.shot_at(t); a, b, k, z0, z1, fx, fy, br = R.SHOTS[i]
    p = (t - a) / (b - a); lt = t - a
    z = z0 + (z1 - z0) * ease(p) + 0.06 * (1 - ease(lt / 0.3))
    cw, ch = W / z, H / z
    x0 = min(max(fx * W - cw / 2, 0), W - cw); y0 = min(max(fy * H - ch / 2, 0), H - ch)
    return (px - x0) * z, (py - y0) * z, z

# fuentes de señal: (nombre, color, momento en que aparecen)
SRC = [('M', OP[0][1], 13.07), ('M', OP[0][1], 13.17), ('V', OP[1][1], 13.27), ('V', OP[1][1], 13.37),
       ('O', OP[2][1], 13.47), ('O', OP[2][1], 13.57), ('WIFI', (40, 205, 115), 14.87), ('LAN', (220, 225, 235), 15.4),
       ('SAT', (180, 120, 255), 16.87)]
EQ_Y, CL = 1150, (300, 470)
def diagram(ov, t, show_paths=1.0, fail=0.0):
    d = ImageDraw.Draw(ov)
    eq = equipo_icon(250)
    ov.alpha_composite(eq, (SAFE_CX - eq.width // 2, EQ_Y - 125))
    d = ImageDraw.Draw(ov)
    glow = fade(t, 9.75, 10.1)
    if glow > 0 and t < 13.0:   # se enciende: pulso alrededor del equipo
        ph = (t * 1.5) % 1; r = 150 + 80 * ph
        d.ellipse((SAFE_CX - r, EQ_Y - r, SAFE_CX + r, EQ_Y + r), outline=RED + (int(200 * (1 - ph) * glow),), width=6)
    n = len(SRC)
    for k, (name, col, tt) in enumerate(SRC):
        a = fade(t, tt, tt + 0.35) * show_paths
        if a <= 0: continue
        sx = SAFE_CX - 140 + 280 * k / (n - 1); sy = EQ_Y - 130
        ex = CL[0] - 90 + 180 * k / (n - 1); ey = CL[1] + 55
        dead = fail if k == 5 else 0
        c = tuple(int(col[i] * (1 - dead) + 70 * dead) for i in range(3))
        packet_line(d, (sx, sy), (ex, ey), t, c, a, speed=0.9 if dead < 0.5 else 0, phase=k * 0.11, width=6)
        if k == 5 and dead > 0: cross(d, (sx + ex) / 2, (sy + ey) / 2, 34, dead, 10)
    cloud(d, CL[0], CL[1], 0.95, CYAN, fade(t, 9.8, 10.1), fill=(30, 50, 80))
    if t > 19.2: text_c(d, CL[1] - 2, 'MOVILIVE', f_lab, WHITE, fade(t, 19.27, 19.5), cx=CL[0])
    labels = [('MÓDEMS', 13.07), ('WIFI', 14.87), ('CABLE DE RED', 15.4), ('SATÉLITE', 16.87)]
    x = 110
    for name, tt in labels:
        a = fade(t, tt, tt + 0.2) * (1 - fade(t, 18.0, 18.3))
        if a > 0:
            ff = font('InterDisplay-Bold.otf', 30); w = d.textlength(name, font=ff)
            d.rounded_rectangle((x, 1300, x + w + 30, 1350), 22, fill=(30, 32, 44, int(235 * a)))
            d.text((x + 15, 1307), name, font=ff, fill=(255, 255, 255, int(255 * a)))
            x += w + 44

def beam(d, t, a):
    if a <= 0: return
    x0, x1, y = CL[0] + 110, 880, CL[1] + 10
    xe = x0 + (x1 - x0) * a
    d.line((x0, y, xe, y), fill=RED + (255,), width=34)
    if a >= 1:
        d.polygon([(x1 - 4, y - 40), (x1 + 40, y), (x1 - 4, y + 40)], fill=RED + (255,))
        for k in range(3):
            u = (t * 1.1 + k / 3) % 1
            px = x0 + (x1 - x0) * u
            d.ellipse((px - 11, y - 11, px + 11, y + 11), fill=(255, 255, 255, 240))

def graphics(ov, t):
    d = ImageDraw.Draw(ov)
    if t < 2.2:   # portada
        tg = font('InterDisplay-Black.otf', 46); tw = d.textlength('CÓMO FUNCIONA', font=tg)
        d.rounded_rectangle((SAFE_CX - tw / 2 - 30, 300, SAFE_CX + tw / 2 + 30, 376), 38, fill=RED + (255,))
        d.text((SAFE_CX - tw / 2, 312), 'CÓMO FUNCIONA', font=tg, fill=(255, 255, 255, 255))
        fb = font('InterDisplay-Black.otf', 120)
        text_c(d, 430, 'UN BOTÓN', fb, WHITE)
        text_c(d, 560, 'Y ESTÁS EN', fb, WHITE)
        text_c(d, 690, 'DIRECTO', fb, RED)
        # botón de encendido grande
        cx, cy, r = SAFE_CX, 1080, 150
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(40, 42, 52, 255), outline=(200, 205, 215, 255), width=10)
        d.arc((cx - 70, cy - 70, cx + 70, cy + 70), 300, 240, fill=RED + (255,), width=16)
        d.line((cx, cy - 95, cx, cy - 5), fill=RED + (255,), width=16)
        ph = (t * 1.2) % 1; rr = r + 60 * ph
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=RED + (int(200 * (1 - ph)),), width=6)
    elif t < 3.7:
        text_scaled(ov, 700, 'ASÍ DE', 150, WHITE, pop(t, 2.8, 0.3), 1)
        text_scaled(ov, 870, 'SIMPLE', 190, RED, pop(t, 3.3, 0.3), 1)
    elif t < 6.6:   # 1. conecta tu cámara: cable entrando al BNC
        chip(d, SAFE_CX, 330, '1. CONECTA TU CÁMARA', RED, fade(t, 3.9, 4.1))
        bx, by, z = view_xy(426, 536, t)
        k = ease((t - 4.0) / 1.4)
        sx, sy = -40, by + 520
        ex = sx + (bx - 90 - sx) * k; ey = sy + (by - sy) * k
        d.line((sx, sy, (sx + ex) / 2 - 40, (sy + ey) / 2 + 60, ex, ey), fill=(25, 25, 28, 255), width=26, joint='curve')
        d.line((sx, sy, (sx + ex) / 2 - 40, (sy + ey) / 2 + 60, ex, ey), fill=(70, 70, 80, 255), width=8, joint='curve')
        d.rounded_rectangle((ex - 10, ey - 30, ex + 70, ey + 30), 8, fill=(190, 190, 200, 255))
        if k >= 1:
            ph = (t * 2) % 1; r = 50 + 40 * ph
            d.ellipse((bx - r, by - r, bx + r, by + r), outline=GREEN + (int(230 * (1 - ph)),), width=6)
            check(d, bx + 110, by - 110, 36, fade(t, 5.4, 5.6))
        d.rounded_rectangle((SAFE_CX - 340, 1160, SAFE_CX + 340, 1260), 30, fill=(8, 10, 18, int(200 * fade(t, 5.1, 5.35))))
        text_c(d, 1180, 'a tu cámara o switcher', f_t2, WHITE, fade(t, 5.1, 5.35))
    elif t < 9.7:   # 2. presiona el botón -> magia
        chip(d, SAFE_CX, 330, '2. PRESIONA EL BOTÓN', RED, fade(t, 6.7, 6.9))
        bx, by, z = view_xy(546, 1326, t)
        press = 7.4
        if t < press + 0.25:   # dedo (círculo) que baja
            k = ease((t - 6.8) / 0.6)
            fy = by - 220 * (1 - k)
            d.ellipse((bx - 55, fy - 55, bx + 55, fy + 55), fill=(240, 205, 175, 235), outline=(180, 140, 110, 255), width=4)
        else:
            u = min(1, (t - press - 0.25) / 0.9)
            for k2 in range(3):
                r = 60 + 420 * min(1, u + k2 * 0.15)
                d.ellipse((bx - r, by - r, bx + r, by + r), outline=(255, 255, 255, int(220 * (1 - u))), width=10)
            for k2 in range(14):   # chispas
                ang = k2 / 14 * 2 * math.pi + t
                rr = 120 + 380 * u
                x, y = bx + rr * math.cos(ang), by + rr * math.sin(ang)
                s = 10 * (1 - u) + 3
                d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 230, 120, int(255 * (1 - u * 0.6))))
        if t > 8.3:
            text_scaled(ov, 520, '¡Y EMPIEZA', 110, WHITE, pop(t, 8.3, 0.3), 1)
            text_scaled(ov, 650, 'LA MAGIA!', 130, RED, pop(t, 8.6, 0.3), 1)
    elif t < 28.6:   # caminos -> nube -> bonding -> falla
        fail = fade(t, 25.3, 25.6) if t > 24.5 else 0
        diagram(ov, t, 1.0, fail)
        d = ImageDraw.Draw(ov)
        if t < 13.0:
            text_c(d, 640, 'Se conecta solo', f_t1, WHITE, fade(t, 10.6, 10.9))
            text_c(d, 750, 'por todos los caminos', f_t2, WHITE, fade(t, 11.4, 11.7))
        bm = fade(t, 21.0, 21.8)
        beam(d, t, bm)
        if t > 20.9:
            text_c(d, CL[1] - 130, 'UNA SOLA CONEXIÓN', f_lab, WHITE, fade(t, 21.3, 21.6) * (1 - fade(t, 23.5, 23.7)), cx=700)
        if t > 23.5:
            text_scaled(ov, CL[1] - 160, 'BONDING', 100, RED, pop(t, 23.6, 0.3), 1)
        if t > 24.5:
            d.rounded_rectangle((SAFE_CX - 360, 740, SAFE_CX + 360, 960), 30, fill=(8, 10, 18, int(200 * fade(t, 24.55, 24.8))))
            text_c(d, 760, 'Si un camino falla…', f_t2, WHITE, fade(t, 24.6, 24.85))
            text_c(d, 860, 'tu directo sigue estable', f_t2, GREEN, fade(t, 27.3, 27.6))
    elif t < CTA0:   # SRT -> canal, vMix, redes
        d = ImageDraw.Draw(ov)
        cloud(d, CL[0], CL[1], 0.95, CYAN, 1, fill=(30, 50, 80))
        text_c(d, CL[1] - 2, 'MOVILIVE', f_lab, WHITE, 1, cx=CL[0])
        beam(d, t, 1)
        text_scaled(ov, 610, 'SRT', 170, CYAN, pop(t, 29.07, 0.3), 1)
        outs = [('CANAL DE TV', 30.87), ('vMix', 31.75), ('REDES', 32.91)]
        for k, (name, tt) in enumerate(outs):
            y = 900 + k * 150
            packet_line(d, (860, CL[1] + 50), (SAFE_CX + 230, y), t, RED, fade(t, tt - 0.25, tt), phase=k * 0.3, width=6)
            sc = pop(t, tt, 0.3)
            if sc > 0:
                bw, bh = 460 * sc, 110 * sc
                d.rounded_rectangle((SAFE_CX - bw / 2, y - bh / 2, SAFE_CX + bw / 2, y + bh / 2), 24, fill=(30, 36, 54, 245), outline=RED + (255,), width=4)
                text_c(d, y - 36 * sc, name, font('InterDisplay-Black.otf', max(8, int(62 * sc))), WHITE, 1)
    elif t < END0:   # comenta DIRECTO + síguenos
        text_c(d, 340, 'Si quieres más como este', f_t2, WHITE, fade(t, 33.7, 33.95) * (1 - fade(t, 36.75, 36.9)))
        a = fade(t, 35.0, 35.2) * (1 - fade(t, 36.75, 36.9))
        bubble(d, 190, 450, 600, 210, a)
        n = int(7 * fade(t, 35.99, 36.55)) if t >= 35.99 else 0
        cur = '|' if (t * 3) % 1 < 0.5 and n < 7 else ''
        if a > 0:
            d.text((240, 475), 'Comenta', font=f_lab, fill=(110, 115, 130, int(255 * a)))
            d.text((240, 520), 'DIRECTO'[:n] + cur, font=f_mid, fill=RED + (int(255 * a),))
        a5 = fade(t, 36.8, 37.0)
        if a5 > 0:
            text_c(d, 400, 'Síguenos', f_t1, WHITE, a5)
            pressed = t > 37.45
            sc = pop(t, 36.9, 0.3) * (0.94 if 37.4 < t < 37.5 else 1)
            if sc > 0:
                bw, bh = 420 * sc, 120 * sc
                d.rounded_rectangle((SAFE_CX - bw / 2, 620 - bh / 2, SAFE_CX + bw / 2, 620 + bh / 2), 26, fill=((60, 62, 74) if pressed else RED) + (255,))
                text_c(d, 620 - 38 * sc, 'Siguiendo' if pressed else 'Seguir', font('InterDisplay-Black.otf', max(8, int(64 * sc))), WHITE, 1)
            text_c(d, 740, '@movilive.global', f_mid, RED, fade(t, 37.1, 37.3))
    else:   # cierre
        lw = 820; lg = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
        sc = pop(t, 38.0, 0.4)
        if sc > 0:
            lw2 = max(4, int(lw * sc)); lg2 = lg.resize((lw2, max(2, int(lg.height * lw2 / lw))), Image.LANCZOS)
            ov.alpha_composite(lg2, (SAFE_CX - lw2 // 2, 640 + (lg.height - lg2.height) // 2))
        d = ImageDraw.Draw(ov)
        yb = 640 + lg.height + 60
        text_c(d, yb, 'Inteligencia creativa para el', f_sm, WHITE, fade(t, 39.1, 39.5))
        text_c(d, yb + 58, 'mundo audiovisual y digital', f_sm, WHITE, fade(t, 40.95, 41.35))
        text_c(d, 1250, '@movilive.global', f_mid, RED, fade(t, 42.4, 42.8))
        text_c(d, 400, 'Síguenos y compártelo', f_t2, WHITE, fade(t, 38.2, 38.5))

R.WORDS = json.load(open('/home/claude/movilive-reels/src/reel5_words.json'))
R.CHUNKS[:] = R.chunks(R.WORDS)

def frame(t, caps=True):
    img = R.background(t)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); graphics(ov, t); img.alpha_composite(ov)
    top = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dt = ImageDraw.Draw(top)
    if caps and 2.2 <= t < END0: R.draw_caps(dt, t)
    ka = 1 - fade(t, END0 - 0.25, END0)
    if ka > 0 and t > 2.2:
        lg = LOGO_SMALL.copy(); lg.putalpha(LOGO_SMALL.split()[3].point(lambda v: int(v * ka * fade(t, 2.2, 2.55))))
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
