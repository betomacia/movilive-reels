"""Reel 7 — ¿Por qué en un concierto no te funciona el móvil? → Cell Hunter de Movilive.
Gráficos propios (estilo reel6). Tiempos de escena anclados a palabras de la voz (Bobby).
Cierre corto de James: "Movilaiv. Video e internet, allá donde vayas."
Uso: python3 reel7_cellhunter_v1.py words.json salida.mp4 | prev words.json base 1,5 | portada words.json ruta.jpg
"""
import json, math, sys, subprocess
from PIL import Image, ImageDraw
import reel6_sdi_v2 as B
from reel6_sdi_v2 import (W, H, FPS, RED, WHITE, GREEN, CYAN, YEL, CX, font, ease, fade, win, pop,
                          text_c, text_scaled, chip, panel, cross, check, logo, LOGO_SMALL, BG,
                          f_t1, f_t2, f_lab, f_mid, f_sm, f_cap, chunks)

MODE = sys.argv[1]
WORDS = [w for w in json.load(open(sys.argv[2])) if not (w[0].startswith('[') or w[0].endswith(']'))]
def at(word, after=0.0, nth=1):
    """Inicio de la n-ésima palabra que empieza por `word` (sin tildes ni signos) desde el segundo `after`."""
    import unicodedata
    def norm(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if c.isalnum())
    k = 0
    for w in WORDS:
        if w[1] >= after and norm(w[0]).startswith(norm(word)):
            k += 1
            if k == nth: return w[1]
    raise KeyError(word)
T_MILES = at('miles'); T_SATURA = at('satura'); T_TIENES = at('tienes', T_SATURA)
T_PERO = at('pero', T_TIENES); T_CURIOSO = at('curioso'); T_NADIE = at('nadie')
T_CON = at('con', T_NADIE); T_DEJA = at('deja', T_CON); T_CONECTA = at('conecta', T_DEJA)
T_3G = at('3g', T_CONECTA); T_MENOS = at('menos', T_CONECTA); T_PORQUE = at('porque', T_MENOS)
T_RAYITAS = at('rayitas'); T_DATOS = at('datos', T_RAYITAS); T_MANDA = at('mandaselo')
T_COMENTA = at('comenta', T_MANDA); T_DIRECTO = at('directo', T_COMENTA)
VOICE_END = WORDS[-1][2]
CL0 = VOICE_END + 0.30
CL_LEN = 3.70                      # "Movilaiv. Video e internet, allá donde vayas."
TOTAL = CL0 + CL_LEN + 0.45
CHUNKS = chunks(WORDS)

# ---------- dibujos ----------
def person(d, x, y, s, col, a, phone=True, t=0.0, k=0):
    A = int(255 * a)
    d.ellipse((x - 16 * s, y - 70 * s, x + 16 * s, y - 38 * s), fill=col + (A,))
    d.rounded_rectangle((x - 26 * s, y - 36 * s, x + 26 * s, y + 30 * s), int(14 * s), fill=col + (A,))
    if phone:
        up = 6 * s * math.sin(t * 3 + k)
        d.line((x + 18 * s, y - 20 * s, x + 30 * s, y - 62 * s + up), fill=col + (A,), width=max(2, int(9 * s)))
        d.rounded_rectangle((x + 22 * s, y - 92 * s + up, x + 42 * s, y - 60 * s + up), int(4 * s), fill=(255, 230, 140, A))

CROWD = []
import random
_r = random.Random(3)
for row in range(5):
    for i in range(9):
        x = 90 + i * 100 + (50 if row % 2 else 0) + _r.uniform(-14, 14)
        CROWD.append((x, 1080 + row * 70, 0.85 + row * 0.08, _r.random() * 6))
def crowd(d, t, a, col=(46, 54, 82)):
    for k, (x, y, s, ph) in enumerate(CROWD):
        if x > 900: continue
        person(d, x, y, s, col, a, True, t, ph)

def tower(d, x, y, s, col, a, label=None, load=None):
    A = int(255 * a)
    c = col + (A,)
    d.line((x, y - 160 * s, x - 50 * s, y), fill=c, width=max(3, int(7 * s)))
    d.line((x, y - 160 * s, x + 50 * s, y), fill=c, width=max(3, int(7 * s)))
    for k in range(1, 4):
        yy = y - 160 * s + k * 40 * s; dx = 50 * s * k / 4
        d.line((x - dx, yy, x + dx, yy), fill=c, width=max(2, int(4 * s)))
    d.ellipse((x - 12 * s, y - 178 * s, x + 12 * s, y - 154 * s), fill=c)
    for r in (34, 58):
        d.arc((x - r * s, y - 166 * s - r * s, x + r * s, y - 166 * s + r * s), 200, 340, fill=c, width=max(2, int(5 * s)))
    if label:
        f = font('InterDisplay-Black.otf', int(40 * s))
        w = d.textlength(label, font=f)
        d.rounded_rectangle((x - w / 2 - 14, y + 14, x + w / 2 + 14, y + 14 + 56 * s), 14, fill=col + (int(235 * a),))
        d.text((x - w / 2, y + 18), label, font=f, fill=(255, 255, 255, A))
    if load is not None:   # barra de carga
        bw = 150 * s; by = y + 90 * s
        d.rounded_rectangle((x - bw / 2, by, x + bw / 2, by + 22 * s), 10, fill=(40, 44, 60, A))
        lc = RED if load > .8 else (YEL if load > .5 else GREEN)
        if load > 0.04: d.rounded_rectangle((x - bw / 2, by, x - bw / 2 + bw * min(1, load), by + 22 * s), 10, fill=lc + (A,))

def bars_icon(d, x, y, n, col, a, s=1.0):
    for k in range(4):
        h = (18 + k * 16) * s; c = col if k < n else (70, 74, 90)
        d.rounded_rectangle((x + k * 24 * s, y - h, x + k * 24 * s + 16 * s, y), 4, fill=c + (int(255 * a),))

def phone_big(d, x, y, t, a, kbps, ok):
    A = int(255 * a)
    d.rounded_rectangle((x - 150, y - 260, x + 150, y + 260), 40, fill=(24, 27, 38, A), outline=(150, 156, 172, A), width=6)
    bars_icon(d, x - 120, y - 200, 4, WHITE, a, 0.9)
    d.text((x + 30, y - 236), '5G', font=f_lab, fill=WHITE + (A,))
    if ok:
        d.text((x - d.textlength('Datos', font=f_t2) / 2, y - 120), 'Datos', font=f_t2, fill=GREEN + (A,))
    else:   # spinner de carga
        for k in range(10):
            ang = k / 10 * 2 * math.pi + t * 6
            al = (k + 1) / 10
            d.ellipse((x + 60 * math.cos(ang) - 9, y - 40 + 60 * math.sin(ang) - 9, x + 60 * math.cos(ang) + 9, y - 40 + 60 * math.sin(ang) + 9),
                      fill=(220, 225, 235, int(A * al)))
    s = f'{kbps} KB/s'
    f = font('InterDisplay-Black.otf', 64)
    d.text((x - d.textlength(s, font=f) / 2, y + 90), s, font=f, fill=(GREEN if ok else RED) + (A,))

def backpack(d, x, y, a, s=1.0):
    A = int(255 * a)
    d.rounded_rectangle((x - 70 * s, y - 90 * s, x + 70 * s, y + 90 * s), int(30 * s), fill=(26, 28, 36, A), outline=(90, 96, 112, A), width=5)
    d.rounded_rectangle((x - 50 * s, y + 10 * s, x + 50 * s, y + 70 * s), int(12 * s), fill=(40, 42, 52, A))
    d.arc((x - 40 * s, y - 120 * s, x + 40 * s, y - 60 * s), 180, 360, fill=(90, 96, 112, A), width=6)
    lw = int(110 * s); lg = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    return lg

ANT = [(160, 760, 'NADA', 0.92), (330, 660, '3G', 0.25), (650, 640, '5G', 0.35), (820, 760, '4G', 0.2)]   # (x, y, red, carga)

def graphics(ov, t):
    d = ImageDraw.Draw(ov)
    if t < T_MILES:   # gancho
        chip(d, 320, 'CONSEJO DE DIRECTO', RED, fade(t, 0, .2))
        text_scaled(ov, 430, '¿POR QUÉ EN UN', 84, WHITE, pop(t, 0.05, .3))
        text_scaled(ov, 535, 'CONCIERTO NO TE', 84, WHITE, pop(t, 0.45, .3))
        text_scaled(ov, 640, 'FUNCIONA EL MÓVIL?', 84, RED, pop(t, 0.9, .3))
        d = ImageDraw.Draw(ov)
        crowd(d, t, 1, (52, 60, 92))
        for k in range(8):   # destellos de flashes
            x, y, s, ph = CROWD[(k * 5 + int(t * 4)) % len(CROWD)]
            if x < 900:
                r = 10 + 8 * abs(math.sin(t * 7 + k))
                d.ellipse((x + 32 * s - r, y - 76 * s - r, x + 32 * s + r, y - 76 * s + r), fill=(255, 250, 220, 160))
    elif t < T_CURIOSO:   # una antena saturada
        a = win(t, T_MILES, T_CURIOSO - 0.05)
        crowd(d, t, a)
        tx, ty = CX, 720
        load = fade(t, T_MILES + 0.3, T_SATURA + 0.4)
        sat = t > T_SATURA
        col = RED if load > .8 else (YEL if load > .5 else GREEN)
        # líneas de cada móvil a la antena
        for k, (x, y, s, ph) in enumerate(CROWD):
            if x > 900 or k % 2: continue
            if k / len(CROWD) > load + 0.05: continue
            px, py = x + 32 * s, y - 80 * s
            d.line((px, py, tx, ty - 150), fill=col + (int(110 * a),), width=2)
        tower(d, tx, ty, 1.25, col, a, None, load)
        if sat:
            ph = (t * 3) % 1
            r = 120 + 80 * ph
            d.ellipse((tx - r, ty - 200 - r, tx + r, ty - 200 + r), outline=RED + (int(200 * (1 - ph) * a),), width=6)
            text_scaled(ov, 300, 'SATURADA', 120, RED, pop(t, T_SATURA, .3), a)
            d = ImageDraw.Draw(ov)
        if t > T_TIENES:   # cobertura sí, datos no
            b = fade(t, T_TIENES, T_TIENES + .25) * a
            panel(d, (150, 860, 830, 1000), b)
            bars_icon(d, 190, 960, 4, GREEN, b, 1.1)
            d.text((320, 893), 'Cobertura', font=f_mid, fill=WHITE + (int(255 * b),))
            check(d, 770, 930, 34, b)
            if t > T_PERO:
                c = fade(t, T_PERO, T_PERO + .25) * a
                panel(d, (150, 1020, 830, 1160), c)
                d.text((190, 1053), 'Datos', font=f_mid, fill=WHITE + (int(255 * c),))
                d.text((420, 1053), '0 KB/s', font=f_mid, fill=RED + (int(255 * c),))
                cross(d, 770, 1090, 30, c, 12)
    elif t < T_CON:   # hay otras antenas libres
        a = win(t, T_CURIOSO, T_CON - 0.05)
        z = fade(t, T_CURIOSO, T_CURIOSO + 0.6)
        crowd(d, t, a * (1 - 0.6 * z))
        for k, (x, y, lab, load) in enumerate(ANT):
            if k == 0:
                tower(d, x, y, 0.9, RED, a, None, 0.98)
            else:
                b = fade(t, T_CURIOSO + 0.3 + k * 0.25, T_CURIOSO + 0.6 + k * 0.25) * a
                tower(d, x, y, 0.8, (120, 126, 146), b, None, None)
                if t > T_NADIE:
                    f = font('InterDisplay-Black.otf', 70)
                    d.text((x - 16, y - 240), '?', font=f, fill=YEL + (int(255 * b * fade(t, T_NADIE, T_NADIE + .2)),))
        text_c(d, 300, 'Hay otras antenas cerca…', f_t2, WHITE, fade(t, T_CURIOSO + 0.2, T_CURIOSO + 0.5) * a)
        if t > T_NADIE: text_scaled(ov, 1250, 'QUE NADIE USA', 100, YEL, pop(t, T_NADIE, .3), a)
    elif t < T_PORQUE:   # Cell Hunter
        a = win(t, T_CON, T_PORQUE - 0.05)
        sc = pop(t, T_CON, .35)
        if sc > 0:
            f = font('InterDisplay-Black.otf', max(8, int(110 * sc)))
            s = 'CELL HUNTER'; w = d.textlength(s, font=f)
            d.rounded_rectangle((CX - w / 2 - 34, 290, CX + w / 2 + 34, 290 + 140 * sc), 34, fill=RED + (int(240 * a),))
            d.text((CX - w / 2, 300), s, font=f, fill=(255, 255, 255, int(255 * a)))
        text_c(d, 445, 'de Movilive', f_t2, WHITE, fade(t, T_CON + .3, T_CON + .6) * a)
        mx, my = CX, 1180
        # radar
        sweep = (t - T_CON) * 2.2
        for r in (180, 340, 500):
            d.ellipse((mx - r, my - r, mx + r, my + r), outline=(60, 190, 255, int(60 * a)), width=3)
        ang = sweep % (2 * math.pi)
        for k in range(16):
            aa = ang - k * 0.05
            d.line((mx, my, mx + 520 * math.cos(aa), my + 520 * math.sin(aa)), fill=(60, 190, 255, int(110 * a * (1 - k / 16))), width=6)
        lg = backpack(d, mx, my, a, 1.0)
        lg2 = lg.copy(); lg2.putalpha(lg.split()[3].point(lambda v: int(v * a)))
        ov.alpha_composite(lg2, (int(mx - lg.width / 2), int(my - 50)))
        d = ImageDraw.Draw(ov)
        for k, (x, y, lab, load) in enumerate(ANT):
            yy = y + 40
            if k == 0:   # la saturada queda descartada
                tower(d, x, yy, 0.8, RED, a, None, 0.98)
                cross(d, x, yy - 90, 44, fade(t, T_DEJA, T_DEJA + .2) * a, 12)
            else:
                found = fade(t, T_CON + 0.4 + k * 0.35, T_CON + 0.7 + k * 0.35)
                col = GREEN if t > T_CONECTA else CYAN
                tower(d, x, yy, 0.75, col if found > 0.5 else (120, 126, 146), a, lab if t > T_3G - 0.1 else None, load if found > 0.5 else None)
                if t > T_CONECTA:   # enlace de datos
                    c = fade(t, T_CONECTA + k * 0.15, T_CONECTA + 0.3 + k * 0.15) * a
                    d.line((mx, my - 90, x, yy - 160), fill=GREEN + (int(230 * c),), width=8)
                    u = (t * 1.4 + k * .3) % 1
                    px, py = mx + (x - mx) * (1 - u), my - 90 + (yy - 160 - my + 90) * (1 - u)
                    d.ellipse((px - 10, py - 10, px + 10, py + 10), fill=(255, 255, 255, int(240 * c)))
        if t > T_MENOS:
            text_c(d, 1295, 'aunque tengan menos señal', f_t2, YEL, fade(t, T_MENOS, T_MENOS + .25) * a)
    elif t < T_MANDA:   # no son las rayitas, son los datos
        a = win(t, T_PORQUE, T_MANDA - 0.05)
        phone_big(d, 290, 820, t, a * fade(t, T_PORQUE, T_PORQUE + .2), 0, False)
        cross(d, 290, 820, 120, fade(t, T_RAYITAS, T_RAYITAS + .2) * a, 18)
        if t > T_DATOS - 0.2:
            b = fade(t, T_DATOS - 0.2, T_DATOS + .1) * a
            phone_big(d, 690, 820, t, b, 4800, True)
            check(d, 690, 520, 50, pop(t, T_DATOS, .3) * a)
        text_c(d, 300, 'Lo importante no son', f_t2, WHITE, fade(t, T_PORQUE + .1, T_PORQUE + .35) * a)
        if t > T_RAYITAS: text_scaled(ov, 1140, 'LAS RAYITAS:', 96, WHITE, pop(t, T_RAYITAS, .3), a)
        if t > T_DATOS: text_scaled(ov, 1250, 'SON LOS DATOS', 110, GREEN, pop(t, T_DATOS, .3), a)
    elif t < CL0:   # mándaselo + comenta DIRECTO
        a = 1 - fade(t, CL0 - .25, CL0)
        # avión de papel
        sc = pop(t, T_MANDA, .35)
        if sc > 0:
            x, y, r = CX, 560, 150 * sc
            d.polygon([(x - r, y), (x + r, y - r * .8), (x + r * .2, y + r * .8)], fill=CYAN + (int(255 * a),))
            d.polygon([(x - r * .1, y + r * .1), (x + r, y - r * .8), (x + r * .05, y + r * .45)], fill=(30, 120, 200, int(255 * a)))
        text_c(d, 780, 'Mándaselo a quien', f_t1, WHITE, fade(t, T_MANDA, T_MANDA + .25) * a)
        text_c(d, 890, 'hace directos en eventos', f_t2, WHITE, fade(t, T_MANDA + .4, T_MANDA + .65) * a)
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
    if caps and T_MILES - 0.1 <= t < VOICE_END + 0.3: draw_caps(dt, t)
    if t < CL0 - 0.1: top.alpha_composite(LOGO_SMALL, (CX - LOGO_SMALL.width // 2, 226))
    img.alpha_composite(top)
    return img.convert('RGB')

def cover():
    img = BG.copy(); ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    ov.alpha_composite(LOGO_SMALL, (CX - LOGO_SMALL.width // 2, 226))
    chip(d, 330, 'CONSEJO DE DIRECTO', RED, 1)
    fh = font('InterDisplay-Black.otf', 80)
    text_c(d, 450, '¿POR QUÉ EN UN', fh, WHITE)
    text_c(d, 560, 'CONCIERTO NO TE', fh, WHITE)
    text_c(d, 670, 'FUNCIONA EL MÓVIL?', fh, RED)
    crowd(d, 1.3, 1, (52, 60, 92))
    tower(d, CX, 980, 1.0, RED, 1, None, 0.98)
    img.alpha_composite(ov)
    return img.convert('RGB')

if __name__ == '__main__':
    if MODE == 'portada':
        cover().save(sys.argv[3], quality=93); sys.exit()
    if MODE == 'prev':
        for tt in [float(x) for x in sys.argv[4].split(',')]: frame(tt).save(f'{sys.argv[3]}_{tt:05.1f}.jpg', quality=85)
        sys.exit()
    if MODE == 'info':
        print({k: round(v, 2) for k, v in globals().items() if k.startswith('T_')}, 'VOICE_END', VOICE_END, 'TOTAL', TOTAL); sys.exit()
    out = sys.argv[3]
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for n in range(int(round(TOTAL * FPS))): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
