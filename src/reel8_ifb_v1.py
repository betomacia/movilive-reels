"""Reel 8 — En un directo hablan todos a la vez… ¿cómo no se vuelven locos? → IFB de Movilive.
Canales: director↔camarógrafo, productor↔periodista, productor↔productor del móvil. Estilo reel6/reel7.
Uso: python3 reel8_ifb_v1.py render words.json salida.mp4 | prev words.json base 1,5 | portada words.json ruta.jpg | info words.json
"""
import json, math, sys, subprocess, unicodedata
from PIL import Image, ImageDraw
from reel6_sdi_v2 import (W, H, FPS, RED, WHITE, GREEN, CYAN, YEL, CX, font, fade, win, pop,
                          text_c, text_scaled, chip, panel, cross, check, logo, LOGO_SMALL, BG,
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
T_POR = at('por', 2.0); T_DIRECTOR = at('director'); T_CAMARO = at('camarografo')
T_PRODUCTOR = at('productor'); T_PERIODISTA = at('periodista'); T_MOVIL = at('movil', T_PERIODISTA)
T_CANAL = at('canal'); T_PERO = at('pero', T_CANAL); T_KM = at('kilometros')
T_CON = at('con', T_KM); T_INTERNET = at('internet'); T_INSTANTE = at('instante'); T_PC = at('pc')
T_CADA = at('cada', T_PC); T_SIN = at('sin', T_CADA); T_CUALQ = at('cualquiera'); T_RETORNO = at('retorno'); T_BOTON = at('boton')
T_MANDA = at('mandaselo'); T_COMENTA = at('comenta', T_MANDA); T_DIRECTO = at('directo', T_COMENTA)
VOICE_END = WORDS[-1][2]
CL0 = VOICE_END + 0.30
CL_LEN = 3.70
TOTAL = CL0 + CL_LEN + 0.45
CHUNKS = chunks(WORDS)

BLUE = (70, 150, 255); ORANGE = (255, 150, 40)
# puestos: nombre, x, y
NODES = {'DIRECTOR': (230, 640), 'PRODUCTOR': (730, 640), 'CÁMARA': (200, 1110),
         'PERIODISTA': (520, 1180), 'PROD. MÓVIL': (800, 1050)}
CH = [('DIRECTOR', 'CÁMARA', BLUE, '"Cámara 2, abre plano"'),
      ('PRODUCTOR', 'PERIODISTA', GREEN, '"Entras en 5"'),
      ('PRODUCTOR', 'PROD. MÓVIL', ORANGE, '"Preparad el enlace"')]

def node(d, name, x, y, a, lit=None, s=1.0):
    if a <= 0: return
    A = int(255 * a)
    col = lit or (90, 98, 122)
    r = 62 * s
    d.ellipse((x - r, y - r, x + r, y + r), fill=(22, 26, 40, A), outline=col + (A,), width=6)
    # icono de auricular
    d.arc((x - 30 * s, y - 34 * s, x + 30 * s, y + 26 * s), 180, 360, fill=WHITE + (A,), width=max(3, int(7 * s)))
    d.rounded_rectangle((x - 36 * s, y - 6 * s, x - 22 * s, y + 24 * s), 5, fill=WHITE + (A,))
    d.rounded_rectangle((x + 22 * s, y - 6 * s, x + 36 * s, y + 24 * s), 5, fill=WHITE + (A,))
    d.line((x - 26 * s, y + 22 * s, x - 8 * s, y + 34 * s), fill=WHITE + (A,), width=max(2, int(4 * s)))
    f = font('InterDisplay-Black.otf', int(32 * s))
    w = d.textlength(name, font=f)
    d.rounded_rectangle((x - w / 2 - 12, y + r + 8, x + w / 2 + 12, y + r + 52 * s), 12, fill=(col if lit else (40, 44, 60)) + (A,))
    d.text((x - w / 2, y + r + 12), name, font=f, fill=(255, 255, 255, A))

def channel(d, n1, n2, col, a, t, lw=10, dash=False):
    if a <= 0: return
    (x1, y1), (x2, y2) = NODES[n1], NODES[n2]
    if dash:
        n = 18
        for k in range(n):
            if k % 2: continue
            u0, u1 = k / n, (k + 1) / n
            d.line((x1 + (x2 - x1) * u0, y1 + (y2 - y1) * u0, x1 + (x2 - x1) * u1, y1 + (y2 - y1) * u1), fill=col + (int(255 * a),), width=lw)
        return
    d.line((x1, y1, x2, y2), fill=col + (int(255 * a),), width=lw)
    for k in range(2):   # pulsos de voz
        u = (t * 0.9 + k * 0.5) % 1
        px, py = x1 + (x2 - x1) * u, y1 + (y2 - y1) * u
        d.ellipse((px - 11, py - 11, px + 11, py + 11), fill=(255, 255, 255, int(235 * a)))

def bubble_txt(d, x, y, txt, col, a):
    if a <= 0: return
    f = font('InterDisplay-Bold.otf', 38)
    w = d.textlength(txt, font=f)
    x = min(max(x, 95 + w / 2 + 20), 900 - w / 2 - 20)
    d.rounded_rectangle((x - w / 2 - 20, y - 34, x + w / 2 + 20, y + 34), 22, fill=(250, 250, 252, int(245 * a)), outline=col + (int(255 * a),), width=4)
    d.polygon([(x - 12, y + 32), (x, y + 54), (x + 12, y + 32)], fill=(250, 250, 252, int(245 * a)))
    d.text((x - w / 2, y - 24), txt, font=f, fill=(20, 22, 30, int(255 * a)))

def cloud(d, cx, cy, s, col, a):
    A = int(255 * a)
    for dx, dy, r in ((-60, 10, 55), (0, -25, 70), (65, 5, 58), (0, 30, 60)):
        d.ellipse((cx + (dx - r) * s, cy + (dy - r) * s, cx + (dx + r) * s, cy + (dy + r) * s), fill=(30, 50, 80, A), outline=col + (A,), width=5)
    for dx, dy, r in ((-60, 10, 50), (0, -25, 65), (65, 5, 53), (0, 30, 55)):
        d.ellipse((cx + (dx - r) * s, cy + (dy - r) * s, cx + (dx + r) * s, cy + (dy + r) * s), fill=(30, 50, 80, A))

def graphics(ov, t):
    d = ImageDraw.Draw(ov)
    if t < T_POR:   # gancho: caos de voces
        chip(d, 320, 'CONSEJO DE DIRECTO', RED, fade(t, 0, .2))
        text_scaled(ov, 430, 'EN UN DIRECTO', 92, WHITE, pop(t, 0.05, .3))
        text_scaled(ov, 535, 'HABLAN TODOS…', 92, WHITE, pop(t, 0.5, .3))
        d = ImageDraw.Draw(ov)
        msgs = ['¡Cámara 3!', 'Entras en 5', '¿Me oyes?', '¡Corta!', 'Abre plano', 'Silencio', '¿Quién habla?', '¡Ya!']
        for k, m in enumerate(msgs):
            tt = 0.9 + k * 0.16
            if t < tt: continue
            x = 160 + (k * 233) % 680; y = 760 + (k * 137) % 520
            jit = 6 * math.sin(t * 20 + k)
            bubble_txt(d, x + jit, y, m, RED if k % 3 == 0 else (120, 128, 150), fade(t, tt, tt + .12))
        if t > T_POR - 1.3:
            text_scaled(ov, 640, '¿CÓMO NO SE VUELVEN LOCOS?', 56, RED, pop(t, T_POR - 1.3, .3))
    elif t < T_PERO:   # cada uno por su canal
        a = win(t, T_POR, T_PERO - 0.05)
        text_c(d, 330, 'IFB: las comunicaciones', f_t2, WHITE, fade(t, T_POR, T_POR + .3) * a)
        text_c(d, 400, 'del equipo', f_t2, WHITE, fade(t, T_POR + .2, T_POR + .5) * a)
        starts = [T_DIRECTOR, T_PRODUCTOR, T_MOVIL - 0.4]
        for (n1, n2, col, msg), ts in zip(CH, starts):
            on = t > ts
            c = fade(t, ts, ts + .3) * a
            channel(d, n1, n2, col, c, t)
        for name, (x, y) in NODES.items():
            lit = None
            for (n1, n2, col, msg), ts in zip(CH, starts):
                if t > ts and name in (n1, n2): lit = col
            node(d, name, x, y, fade(t, T_POR + 0.2, T_POR + 0.5) * a, lit, 0.9)
        # burbuja del canal activo
        for i, ((n1, n2, col, msg), ts) in enumerate(zip(CH, starts)):
            te = starts[i + 1] if i + 1 < len(starts) else T_CANAL
            if ts <= t < te:
                x1, y1 = NODES[n1]
                bubble_txt(d, x1 + 60, y1 - 120, msg, col, fade(t, ts + .2, ts + .4) * a)
        if t > T_CANAL:
            text_scaled(ov, 1300, 'CADA UNO, SU CANAL', 80, YEL, pop(t, T_CANAL, .3), a)
    elif t < T_CON:   # el equipo repartido a cientos de km
        a = win(t, T_PERO, T_CON - 0.05)
        k = fade(t, T_PERO, T_PERO + 1.0)
        for (n1, n2, col, msg) in CH:
            channel(d, n1, n2, col, a * (1 - 0.6 * k), t, 6, dash=True)
        for name, (x, y) in NODES.items():
            dx = (x - CX) * 0.35 * k; dy = (y - 880) * 0.25 * k
            node(d, name, x + dx * 0.4, y + dy * 0.4, a, None, 0.8)
        text_scaled(ov, 330, '¿Y SI ESTÁN A', 84, WHITE, pop(t, T_PERO, .3), a)
        if t > T_KM - 0.6: text_scaled(ov, 440, 'CIENTOS DE KM?', 96, RED, pop(t, T_KM - 0.6, .3), a)
    elif t < T_CADA:   # IFB de Movilive: todo por internet
        a = win(t, T_CON, T_CADA - 0.05)
        sc = pop(t, T_CON, .35)
        if sc > 0:
            f = font('InterDisplay-Black.otf', max(8, int(100 * sc)))
            s = 'IFB DE MOVILIVE'; w = d.textlength(s, font=f)
            d.rounded_rectangle((CX - w / 2 - 30, 300, CX + w / 2 + 30, 300 + 128 * sc), 32, fill=RED + (int(240 * a),))
            d.text((CX - w / 2, 310), s, font=f, fill=(255, 255, 255, int(255 * a)))
        ccx, ccy = CX, 880
        cloud(d, ccx, ccy, 1.0, CYAN, a * fade(t, T_CON + .2, T_CON + .5))
        text_c(d, ccy - 22, 'INTERNET', f_lab, WHITE, fade(t, T_INTERNET - .1, T_INTERNET + .2) * a)
        cols = {'DIRECTOR': BLUE, 'CÁMARA': BLUE, 'PRODUCTOR': GREEN, 'PERIODISTA': GREEN, 'PROD. MÓVIL': ORANGE}
        for k2, (name, (x, y)) in enumerate(NODES.items()):
            c = fade(t, T_CON + 0.5 + k2 * 0.15, T_CON + 0.8 + k2 * 0.15) * a
            d.line((x, y, ccx, ccy), fill=cols[name] + (int(220 * c),), width=8)
            u = (t * 1.2 + k2 * .2) % 1
            px, py = x + (ccx - x) * u, y + (ccy - y) * u
            d.ellipse((px - 10, py - 10, px + 10, py + 10), fill=(255, 255, 255, int(235 * c)))
        cloud(d, ccx, ccy, 1.0, CYAN, a * fade(t, T_CON + .2, T_CON + .5))
        text_c(d, ccy - 22, 'INTERNET', f_lab, WHITE, fade(t, T_INTERNET - .1, T_INTERNET + .2) * a)
        for name, (x, y) in NODES.items(): node(d, name, x, y, a, cols[name], 0.85)
        if t > T_INSTANTE: text_scaled(ov, 435, 'AL INSTANTE', 70, GREEN, pop(t, T_INSTANTE, .3), a)
        if t > T_PC: text_c(d, 512, 'desde el PC o el móvil', f_t2, WHITE, fade(t, T_PC, T_PC + .25) * a)
    elif t < T_CUALQ:   # cada uno oye solo a quien le toca
        a = win(t, T_CADA, T_CUALQ - 0.05)
        text_c(d, 330, 'Cada uno oye solo', f_t2, WHITE, fade(t, T_CADA, T_CADA + .25) * a)
        text_c(d, 400, 'a quien le toca', f_t2, WHITE, fade(t, T_CADA + .2, T_CADA + .45) * a)
        for (n1, n2, col, msg) in CH: channel(d, n1, n2, col, a, t)
        # cruce prohibido cámara ↔ periodista
        (x1, y1), (x2, y2) = NODES['CÁMARA'], NODES['PERIODISTA']
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - 90
        d.line((x1, y1, mx, my, x2, y2), fill=(120, 126, 146, int(200 * a)), width=5, joint='curve')
        cross(d, mx, my, 34, fade(t, T_SIN - .2, T_SIN) * a, 10)
        for name, (x, y) in NODES.items():
            lit = next((col for (n1, n2, col, m) in CH if name in (n1, n2)), None)
            node(d, name, x, y, a, lit, 0.9)
        if t > T_SIN: text_scaled(ov, 1300, 'SIN CRUCES Y SIN RUIDO', 70, YEL, pop(t, T_SIN, .3), a)
    elif t < T_MANDA:   # retorno del aire
        a = win(t, T_CUALQ, T_MANDA - 0.05)
        text_c(d, 330, 'Y cualquiera escucha', f_t2, WHITE, fade(t, T_CUALQ, T_CUALQ + .3) * a)
        sc = pop(t, T_RETORNO, .35)
        pressed = t > T_BOTON
        bx, by = CX, 720
        if sc > 0:
            bw, bh = 640 * sc, 170 * sc
            d.rounded_rectangle((bx - bw / 2, by - bh / 2, bx + bw / 2, by + bh / 2), 40,
                                fill=(RED if pressed else (50, 54, 70)) + (int(255 * a),), outline=WHITE + (int(200 * a),), width=4)
            f = font('InterDisplay-Black.otf', max(8, int(60 * sc)))
            s = 'RETORNO DEL AIRE'; w = d.textlength(s, font=f)
            d.text((bx - w / 2, by - 36 * sc), s, font=f, fill=(255, 255, 255, int(255 * a)))
        if pressed:   # onda de audio
            b = fade(t, T_BOTON, T_BOTON + .3) * a
            for k in range(28):
                x = 140 + k * 26
                hh = 20 + 90 * abs(math.sin(t * 6 + k * 0.7)) * (0.6 + 0.4 * math.sin(k))
                d.rounded_rectangle((x, 1000 - hh, x + 14, 1000 + hh), 6, fill=RED + (int(230 * b),))
            text_c(d, 1180, 'con un solo botón', f_t2, WHITE, b)
    elif t < CL0:   # mándaselo + comenta DIRECTO
        a = 1 - fade(t, CL0 - .25, CL0)
        sc = pop(t, T_MANDA, .35)
        if sc > 0:
            x, y, r = CX, 560, 150 * sc
            d.polygon([(x - r, y), (x + r, y - r * .8), (x + r * .2, y + r * .8)], fill=CYAN + (int(255 * a),))
            d.polygon([(x - r * .1, y + r * .1), (x + r, y - r * .8), (x + r * .05, y + r * .45)], fill=(30, 120, 200, int(255 * a)))
        text_c(d, 780, 'Mándaselo a tu', f_t1, WHITE, fade(t, T_MANDA, T_MANDA + .25) * a)
        text_c(d, 890, 'equipo de directo', f_t1, WHITE, fade(t, T_MANDA + .3, T_MANDA + .55) * a)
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
    if caps and T_POR - 0.1 <= t < VOICE_END + 0.3: draw_caps(dt, t)
    if t < CL0 - 0.1: top.alpha_composite(LOGO_SMALL, (CX - LOGO_SMALL.width // 2, 226))
    img.alpha_composite(top)
    return img.convert('RGB')

def cover():
    img = BG.copy(); ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    ov.alpha_composite(LOGO_SMALL, (CX - LOGO_SMALL.width // 2, 226))
    chip(d, 330, 'CONSEJO DE DIRECTO', RED, 1)
    fh = font('InterDisplay-Black.otf', 84)
    text_c(d, 450, 'EN UN DIRECTO', fh, WHITE)
    text_c(d, 555, 'HABLAN TODOS…', fh, WHITE)
    text_c(d, 660, '¿CÓMO NO SE', fh, RED)
    text_c(d, 765, 'VUELVEN LOCOS?', fh, RED)
    for (n1, n2, col, msg) in CH:
        (x1, y1), (x2, y2) = NODES[n1], NODES[n2]
        d.line((x1, y1 + 280, x2, y2 + 280), fill=col + (255,), width=10)
    for name, (x, y) in NODES.items():
        lit = next((col for (a1, a2, col, m) in CH if name in (a1, a2)), None)
        node(d, name, x, y + 280, 1, lit, 0.85)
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
