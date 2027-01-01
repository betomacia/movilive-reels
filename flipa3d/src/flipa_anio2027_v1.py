"""Flipa3D — saludo de Año Nuevo 2027 (1080x1920, 30 fps).
Uso: python3 flipa_anio2027_v1.py render salida.mp4 | prev 1,5,9 | portada salida.jpg
"""
import json, math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter
import flipa_comedero_v1 as C
from flipa_comedero_v1 import (W, H, FPS, YEL, COR, COR2, NAVY, TURQ, WHITE, font, clamp, ease, fade, pop,
                               back_out, paste_center, draw_cube, text_w)

BASE = C.BASE
VOFF = 4.81          # la frase empieza tras el saludo
INTRO = [['¡Hoooola!', 0.38, 1.30], ['Soy', 1.98, 2.14], ['Flipa…', 2.22, 2.94], ['¡de', 2.97, 3.02], ['Flipa3D!', 3.18, 4.46]]
INTRO_END = 4.6
NOS_DUR = 0.82

# ---------- palabras (quita etiquetas [..]) ----------
raw = json.load(open(BASE + 'words_anio_v1.json'))
WORDS, inb = [list(w) for w in INTRO], False
for w in raw:
    tx = w['text']
    if tx.startswith('['): inb = True
    if not inb:
        WORDS.append([tx, w['start'] + VOFF, w['end'] + VOFF])
    if tx.endswith(']'): inb = False
# 'dos mil veintisiete' -> '2027!'
for i in range(len(WORDS) - 2):
    if WORDS[i][0].lower() == 'dos' and WORDS[i + 1][0].lower() == 'mil':
        WORDS[i:i + 3] = [['2027!', WORDS[i][1], WORDS[i + 2][2]]]; break
VOICE_END = WORDS[-1][2]
T_NOS = 23.60   # medido en la mezcla final
WORDS.append(['¡Nos', T_NOS, T_NOS + NOS_DUR * 0.45])
WORDS.append(['vemos!', T_NOS + NOS_DUR * 0.45, T_NOS + NOS_DUR])
TOTAL = T_NOS + NOS_DUR + 1.9

def at(word, n=1):
    k = 0
    for w in WORDS:
        if w[0].lower().strip('¡!.,…¿?') == word:
            k += 1
            if k == n: return w[1]
    raise KeyError(word)

T_LOQUE = at('lo'); T_YATE = at('ya'); T_VIENE = at('viene'); T_TODAVIA = at('todavía')
T_CADA = at('cada'); T_PAGINA = at('página'); T_VIVELA = at('vívela')
T_FELIZ = at('feliz'); T_QUE = at('que', 4); T_SALUD = at('salud'); T_AMOR = at('amor')
T_PROSP = at('prosperidad'); T_JUNTOS = at('juntos'); T_CREANDO = at('creando')
T_BRINDO = at('brindo')

F_HUGE = font(300); F_MID = font(120); F_T2 = font(84); F_T3 = font(62, 'SemiBold')
F_CAP = font(66, 'SemiBold'); F_PAGE = font(54, 'SemiBold'); F_CHIP = font(64)
GOLD = (255, 214, 102); PINK = (255, 110, 160); SKY1 = (10, 12, 38); SKY2 = (40, 26, 80)

# ---------- cielo nocturno ----------
def make_sky():
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        u = y / H
        c = tuple(int(SKY1[i] + (SKY2[i] - SKY1[i]) * u) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    # ciudad abajo
    rng = random.Random(7)
    x = 0
    while x < W:
        bw = rng.randint(60, 140); bh = rng.randint(140, 420)
        d.rectangle((x, H - bh, x + bw, H), fill=(14, 14, 34))
        for wy in range(H - bh + 20, H - 20, 38):
            for wx in range(x + 12, x + bw - 14, 30):
                if rng.random() < 0.35:
                    d.rectangle((wx, wy, wx + 12, wy + 18), fill=(255, 205, 110))
        x += bw + rng.randint(0, 10)
    return im.convert('RGBA')
SKY = make_sky()
rs = random.Random(3)
STARS = [(rs.uniform(0, W), rs.uniform(0, H * 0.7), rs.uniform(1, 3), rs.uniform(0, 6.28)) for _ in range(140)]

# ---------- fuegos artificiales ----------
PAL = [YEL, COR, TURQ, PINK, GOLD, (140, 180, 255), WHITE]
def make_bursts():
    rng = random.Random(11); out = []
    t = -0.6
    while t < TOTAL:
        out.append((t, rng.uniform(120, 960), rng.uniform(260, 900), rng.uniform(170, 280), rng.choice(PAL), rng.randint(40, 64)))
        t += rng.uniform(0.45, 0.9)
    # ráfagas grandes en ¡Feliz 2027! y en el brindis
    for k in range(7):
        out.append((T_FELIZ - 0.05 + k * 0.12, 540 + math.cos(k * 0.9) * 360, 620 + math.sin(k * 1.7) * 260,
                    rng.uniform(260, 360), PAL[k % len(PAL)], 70))
    for k in range(4):
        out.append((T_BRINDO + 0.35 + k * 0.15, 540 + (k - 1.5) * 240, 520 + (k % 2) * 160, 260, PAL[(k + 2) % len(PAL)], 60))
    return out
BURSTS = make_bursts()
BOOMS = [b[0] for b in BURSTS]

def fireworks(ov, t):
    d = ImageDraw.Draw(ov)
    for (t0, x, y, R, col, n) in BURSTS:
        age = t - t0
        if age < -0.5 or age > 1.9: continue
        if age < 0:  # cohete subiendo
            u = 1 + age / 0.5
            yy = H - 200 + (y - (H - 200)) * ease(u)
            d.ellipse((x - 5, yy - 5, x + 5, yy + 5), fill=col + (255,))
            d.line([(x, yy), (x, yy + 60)], fill=col + (120,), width=3)
            continue
        u = age / 1.9
        r = R * (1 - (1 - min(1, age / 0.8)) ** 3)
        fall = 90 * age * age
        a = int(255 * (1 - u) ** 1.4)
        if age < 0.12:
            d.ellipse((x - 40, y - 40, x + 40, y + 40), fill=(255, 255, 255, int(200 * (1 - age / 0.12))))
        for i in range(n):
            ang = i / n * 6.283 + t0
            px = x + math.cos(ang) * r; py = y + math.sin(ang) * r + fall
            px2 = x + math.cos(ang) * r * 0.82; py2 = y + math.sin(ang) * r * 0.82 + fall * 0.9
            d.line([(px2, py2), (px, py)], fill=col + (a,), width=6)
            if (i + int(age * 20)) % 3 == 0:
                d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=(255, 255, 255, a))

def background(t):
    img = SKY.copy(); d = ImageDraw.Draw(img)
    for (x, y, s, ph) in STARS:
        a = int(120 + 120 * math.sin(t * 2 + ph))
        d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 255, 255, max(0, a)))
    return img

# ---------- elementos ----------
def glow_text(ov, s, f, cx, cy, fill, glow, sc=1.0, a=1.0):
    if sc <= 0.01 or a <= 0.01: return
    d0 = ImageDraw.Draw(ov)
    tw = int(text_w(d0, s, f)) + 80; th = f.size + 100
    im = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((tw / 2, th / 2), s, font=f, fill=glow + (255,), anchor='mm', stroke_width=14, stroke_fill=glow + (255,))
    im = im.filter(ImageFilter.GaussianBlur(18))
    d = ImageDraw.Draw(im)
    d.text((tw / 2, th / 2), s, font=f, fill=fill + (255,), anchor='mm', stroke_width=6, stroke_fill=NAVY + (255,))
    paste_center(ov, im, cx, cy, sc, 0, a)

def pill(ov, s, f, cx, cy, fg, bg, sc=1.0, rot=0.0, a=1.0):
    if sc <= 0.01: return
    d0 = ImageDraw.Draw(ov); tw = int(text_w(d0, s, f))
    im = Image.new('RGBA', (tw + 90, f.size + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 999, fill=bg + (255,))
    d.text((im.width / 2, im.height / 2), s, font=f, fill=fg + (255,), anchor='mm')
    paste_center(ov, im, cx, cy, sc, rot, a)

def page(ov, t):
    """Hoja que se abre: 'Lo que pasó / ya te enseñó ...'"""
    t0, t1 = T_LOQUE - 0.2, T_FELIZ - 0.15
    if not (t0 <= t < t1 + 0.3): return
    a = fade(t, t0, t0 + 0.35) * (1 - fade(t, t1, t1 + 0.3))
    im = Image.new('RGBA', (760, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 759, 639), 36, fill=(255, 248, 235, 245))
    for yy in range(150, 600, 70):
        d.line([(50, yy), (710, yy)], fill=(210, 225, 245), width=3)
    d.line([(95, 20), (95, 620)], fill=(255, 150, 150), width=3)
    rows = [(T_LOQUE, 'Lo que pasó…', NAVY), (T_YATE, '¡ya te enseñó!', COR2),
            (T_VIENE - 0.15, 'Lo que viene…', NAVY), (T_TODAVIA, '¡aún no está escrito!', COR2)]
    y = 70
    for (tt, s, col) in rows:
        if t >= tt:
            u = clamp((t - tt) / 0.35)
            n = max(1, int(len(s) * u))
            d.text((120, y), s[:n], font=F_PAGE, fill=col)
        y += 105
    if t >= T_CADA - 0.1:
        u = ease((t - T_CADA + 0.1) / 0.4)
        d.rounded_rectangle((90, 500, 670, 600), 24, fill=(255, 201, 60, int(255 * u)))
        d.text((380, 550), 'Cada día, una página nueva', font=font(44), fill=NAVY + (int(255 * u),), anchor='mm')
    sc = 0.85 + 0.15 * back_out(clamp((t - t0) / 0.4))
    rot = -2 + 2 * math.sin(t * 1.3)
    paste_center(ov, im, 540, 820, sc, rot, a)
    # ¡VÍVELA! sello
    if T_VIVELA - 0.05 <= t < t1 + 0.3:
        s = pop(t, T_VIVELA - 0.05, 0.5)
        pill(ov, '¡VÍVELA!', font(120), 560, 1180, WHITE, COR, s, -8, a)

def big2027(ov, t):
    # 2027 arriba desde el inicio (pequeño), gigante en ¡Feliz 2027!
    if t < T_FELIZ - 0.1:
        sc = 0.55 + 0.03 * math.sin(t * 3)
        glow_text(ov, '2027', F_HUGE, 540, 390, GOLD, COR, sc * fade(t, 0, 0.3) + 0.001 if t > 0 else 0.55)
    elif t < T_QUE - 0.1:
        u = back_out(clamp((t - T_FELIZ + 0.1) / 0.5))
        sc = 0.55 + 0.75 * u
        y = 390 + (820 - 390) * ease(clamp((t - T_FELIZ + 0.1) / 0.4))
        glow_text(ov, '¡FELIZ', F_MID, 540, y - 250 * sc / 1.3, WHITE, PINK, min(1.0, u * 1.1))
        glow_text(ov, '2027', F_HUGE, 540, y, GOLD, COR, sc)
        glow_text(ov, '!', F_MID, 540, y + 250 * sc / 1.3, WHITE, PINK, 0.001)
    else:
        u = ease(clamp((t - T_QUE + 0.1) / 0.4))
        sc = 1.3 - 0.75 * u; y = 820 + (390 - 820) * u
        glow_text(ov, '2027', F_HUGE, 540, y, GOLD, COR, sc)

def intro(ov, t):
    if t >= INTRO_END + 0.2: return
    a = 1 - fade(t, INTRO_END - 0.1, INTRO_END + 0.2)
    pill(ov, '¡HOOOLA!', font(130), 540, 700, NAVY, YEL, pop(t, 0.38, 0.5), -6, a)
    if t >= 1.98:
        pill(ov, 'Soy FLIPA', F_T2, 540, 1400, WHITE, COR, pop(t, 1.98, 0.5), 3, a)

def wishes(ov, t):
    if not (T_SALUD - 0.2 <= t < T_BRINDO - 0.1): return
    out = 1 - fade(t, T_BRINDO - 0.5, T_BRINDO - 0.1)
    items = [(T_SALUD, 'SALUD', TURQ, 330, 760, -5), (T_AMOR, 'AMOR', PINK, 760, 860, 4),
             (T_PROSP, 'PROSPERIDAD', YEL, 540, 990, -2)]
    for (tt, s, col, x, y, r) in items:
        s_ = pop(t, tt - 0.05, 0.5)
        fy = y + 8 * math.sin(t * 2.2 + x)
        pill(ov, s, F_CHIP, x, fy, NAVY, col, s_ * out, r)
    if t >= T_JUNTOS - 0.1:
        s_ = pop(t, T_JUNTOS - 0.1, 0.5) * out
        # dos cubitos juntos con corazón
        paste_center(ov, draw_cube(150, wink=True), 450, 1170, s_, 6)
        paste_center(ov, draw_cube(150, mouth=0.3), 630, 1170, s_, -6)
        hd = Image.new('RGBA', (120, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(hd)
        d.ellipse((0, 0, 64, 64), fill=PINK); d.ellipse((56, 0, 120, 64), fill=PINK)
        d.polygon([(4, 44), (116, 44), (60, 108)], fill=PINK)
        paste_center(ov, hd, 540, 1060 + 6 * math.sin(t * 6), s_ * (0.9 + 0.1 * math.sin(t * 8)))

def glass(size):
    im = Image.new('RGBA', (size, int(size * 1.6)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w = size
    d.polygon([(w * .15, 0), (w * .85, 0), (w * .6, w * .8), (w * .4, w * .8)], fill=(255, 230, 150, 230), outline=WHITE, width=4)
    d.polygon([(w * .22, w * .12), (w * .78, w * .12), (w * .58, w * .72), (w * .42, w * .72)], fill=GOLD)
    for k in range(4):
        d.ellipse((w * (.35 + .08 * k), w * (.25 + .11 * k), w * (.40 + .08 * k), w * (.30 + .11 * k)), fill=WHITE)
    d.rectangle((w * .46, w * .8, w * .54, w * 1.35), fill=WHITE)
    d.ellipse((w * .22, w * 1.3, w * .78, w * 1.45), fill=WHITE)
    return im

GLASS = glass(150)
def talking(t):
    for w, s, e in WORDS:
        if s - 0.02 <= t <= e + 0.02: return True
    return False

def cube(ov, t):
    # cubo Flipa abajo a la derecha hablando; en el brindis va al centro con copa
    mouth = 0.5 + 0.5 * abs(math.sin(t * 18)) if talking(t) else 0.0
    blink = (t % 3.1) < 0.12
    wink = (T_FELIZ <= t < T_FELIZ + 0.6) or t >= T_NOS
    if t < INTRO_END + 0.4:
        u = ease(clamp((t - INTRO_END) / 0.4))
        x = 540 + (830 - 540) * u; y = 1080 + (1330 - 1080) * u; s = int(420 + (250 - 420) * u)
        jump = abs(math.sin(t * 5)) * 40 * (1 - u)
        sc = pop(t, 0.3, 0.6) if t < 0.9 else 1.0
        paste_center(ov, draw_cube(s, mouth, wink or (1.4 <= t < 1.9), 0.0, False), x, y - jump, sc, 6 * math.sin(t * 4) * (1 - u))
        return
    if t < T_BRINDO - 0.3:
        x, y, s = 830, 1330, 250
        if T_SALUD - 0.2 <= t < T_BRINDO - 0.3: x, y = 870, 1380
        bob = 10 * math.sin(t * 3)
        sc = pop(t, 0.0, 0.6) if t < 0.6 else 1.0
        paste_center(ov, draw_cube(s, mouth, wink, 0.0, blink and not wink), x, y + bob, sc, 4 * math.sin(t * 2))
    else:
        u = ease(clamp((t - T_BRINDO + 0.3) / 0.4))
        x = 830 + (540 - 830) * u; y = 1330 + (1020 - 1330) * u; s = 250 + 150 * u
        bob = 8 * math.sin(t * 3)
        paste_center(ov, draw_cube(int(s), mouth, wink, 0.0, False), x, y + bob, 1.0, 0)
        # copa que se levanta y choca
        lift = ease(clamp((t - T_BRINDO) / 0.4))
        clink = math.sin(clamp((t - T_BRINDO - 0.45) / 0.3) * math.pi) * 14
        paste_center(ov, GLASS, x + 230, y + 80 - 140 * lift, 1.0, -15 * lift + clink)
        if t >= T_BRINDO + 0.5:
            d = ImageDraw.Draw(ov); a = int(255 * (1 - clamp((t - T_BRINDO - 0.5) / 0.6)))
            cx, cy = x + 250, y - 110
            for k in range(8):
                ang = k / 8 * 6.283
                d.line([(cx + math.cos(ang) * 30, cy + math.sin(ang) * 30), (cx + math.cos(ang) * 70, cy + math.sin(ang) * 70)],
                       fill=GOLD + (a,), width=6)

rc = random.Random(5)
CONF = [(rc.uniform(0, W), rc.uniform(-400, 0), rc.uniform(90, 260), rc.choice(PAL), rc.uniform(0, 6.28), rc.uniform(10, 22)) for _ in range(160)]
def confetti(ov, t):
    t0 = T_BRINDO + 0.3
    if t < t0: return
    d = ImageDraw.Draw(ov); age = t - t0
    for (x, y0, v, col, ph, s) in CONF:
        y = y0 + v * age * 2.2
        if y > H + 20: continue
        xx = x + 40 * math.sin(age * 3 + ph)
        w = s * abs(math.cos(age * 6 + ph))
        d.rectangle((xx - w / 2, y - s / 3, xx + w / 2, y + s / 3), fill=col + (255,))

def ending(ov, t):
    if t < T_NOS - 0.1: return
    s = pop(t, T_NOS - 0.1, 0.5)
    pill(ov, '¡Nos vemos!', F_T2, 540, 1390, NAVY, YEL, s, -3)
    if t >= T_NOS + NOS_DUR + 0.2:
        a = fade(t, T_NOS + NOS_DUR + 0.2, T_NOS + NOS_DUR + 0.6)
        pill(ov, 'Diseñamos lo que te flipa', F_T3, 540, 1560, WHITE, COR, a, 0)

def small_logo_white(ov, a=1.0):
    im = Image.new('RGBA', (360, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    im.alpha_composite(C.LOGO_CUBE, (0, 4))
    d.text((92, 55), 'flipa', font=font(64), fill=WHITE, anchor='lm')
    w = d.textlength('flipa', font=font(64))
    d.text((92 + w + 4, 55), '3D', font=font(64), fill=COR, anchor='lm')
    paste_center(ov, im, 540, 160, 1.0, 0, a)

# ---------- subtítulos ----------
CH = C.chunks(WORDS)
CAP_Y = 1640
def captions(ov, t):
    d = ImageDraw.Draw(ov)
    for ci, ch in enumerate(CH):
        t0 = ch[0][1] - 0.06
        nxt = CH[ci + 1][0][1] - 0.06 if ci + 1 < len(CH) else 1e9
        t1 = min(ch[-1][2] + 0.4, nxt)
        if not (t0 <= t < t1): continue
        ws = [w[0].replace('…', '').replace('...', '…') for w in ch]
        sp = text_w(d, ' ', F_CAP); wd = [text_w(d, w, F_CAP) for w in ws]
        tw = sum(wd) + sp * (len(ws) - 1); x = 540 - tw / 2
        d.rounded_rectangle((x - 30, CAP_Y - 14, x + tw + 30, CAP_Y + 84), 26, fill=(20, 20, 50, 225))
        for w, ww, wt in zip(ws, wd, ch):
            act = wt[1] - 0.03 <= t < wt[2] + 0.1
            d.text((x, CAP_Y), w, font=F_CAP, fill=(YEL if act else WHITE) + (255,))
            x += ww + sp
        return

# ---------- portada ----------
def cover_layer(ov):
    glow_text(ov, '¡FELIZ', font(170), 540, 560, WHITE, PINK, 1.0)
    glow_text(ov, '2027!', font(330), 540, 830, GOLD, COR, 1.0)
    pill(ov, 'Un mensaje de Flipa', F_T3, 540, 1090, NAVY, YEL, 1.0, -2)
    paste_center(ov, draw_cube(300, 0.3, True), 540, 1370, 1.0, 0)
    paste_center(ov, GLASS, 760, 1330, 1.0, -15)

def frame(t, cover=False):
    img = background(t)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    fireworks(ov, t if not cover else 2.2)
    if cover or t < 0.35:
        cover_layer(ov); small_logo_white(ov)
        img.alpha_composite(ov); return img.convert('RGB')
    big2027(ov, t); intro(ov, t); page(ov, t); wishes(ov, t); confetti(ov, t); cube(ov, t); ending(ov, t)
    small_logo_white(ov); captions(ov, t)
    img.alpha_composite(ov)
    return img.convert('RGB')

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'info':
        print('VOICE_END', VOICE_END, 'T_NOS', T_NOS, 'TOTAL', TOTAL); print(json.dumps(BOOMS)); sys.exit()
    if cmd == 'prev':
        for tt in [float(x) for x in sys.argv[2].split(',')]:
            frame(tt).save(BASE + f'aprev_{tt:05.2f}.jpg', quality=85)
        sys.exit()
    if cmd == 'portada':
        frame(2.2, cover=True).save(sys.argv[2], quality=92); sys.exit()
    out = sys.argv[2]
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out],
                         stdin=subprocess.PIPE)
    for n in range(int(TOTAL * FPS)):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
