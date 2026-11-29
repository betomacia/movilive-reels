"""Reel 3 v2 — voz completa nueva ("Con Movilive, las tres" / "Con las tres y con Movilive").
Reutiliza los gráficos de reel3_v1 reubicando cada bloque en la línea de tiempo nueva."""
import json, sys, subprocess
from PIL import Image, ImageDraw
import reel3_v1 as V
import reel2_v4 as R
from reel2_v4 import W, H, FPS, RED, WHITE, SAFE_CX, fade, pop, text_c, text_scaled, logo, LOGO_SMALL, LOGO_POS, f_t1
TOTAL = 36.2
R.SHOTS[:] = [
    (0.00, 2.10, 'circuit', 1.0, 1.0, .5, .5, 1.0),
    (2.10, 4.50, 'esp1', 1.05, 1.18, .50, .42, .45),
    (4.50, 7.00, 'dark', 1.0, 1.0, .5, .5, 1.0),
    (7.00, 13.60, 'dark', 1.0, 1.0, .5, .5, 1.0),
    (13.60, 17.60, 'dark', 1.0, 1.0, .5, .5, 1.0),
    (17.60, 21.80, 'esp2', 1.10, 1.02, .45, .45, .32),
    (21.80, 26.20, 'estudio', 1.0, 1.10, .50, .55, .55),
    (26.20, 29.40, 'esp3', 1.0, 1.12, .50, .45, .42),
    (29.40, TOTAL, 'circuit', 1.0, 1.0, .5, .5, 1.0),
]
# (inicio nuevo, fin nuevo, desplazamiento, límite en la línea vieja)
SEG = [(0, 2.10, 0, (0, 2.14)), (2.10, 4.50, 0, (2.15, 4.34)), (7.0, 13.6, 1.45, (5.55, 12.09)),
       (13.6, 17.6, 1.5, (12.10, 16.09)), (17.6, 21.8, 1.5, (16.10, 20.04)), (21.8, 26.2, 1.75, (20.05, 23.54)),
       (26.2, 29.4, 2.65, (23.55, 26.59)), (29.4, 99, 2.9, (26.60, 99))]
def graphics(ov, t):
    if 4.5 <= t < 7.0:   # "Con Movilive… las tres"
        d = ImageDraw.Draw(ov)
        text_c(d, 380, 'Con', f_t1, WHITE, fade(t, 4.8, 5.0))
        sc = pop(t, 4.98, 0.35)
        if sc > 0:
            lw = max(4, int(620 * sc)); lg = logo.resize((lw, max(2, int(logo.height * lw / logo.width))), Image.LANCZOS)
            ov.alpha_composite(lg, (SAFE_CX - lw // 2, 560 - lg.height // 2))
        text_scaled(ov, 700, 'LAS TRES', 170, WHITE, pop(t, 5.85, 0.3), 1)
        V.antenna_trio(d, t, 1180, 0.85, [6.0, 6.15, 6.3])
        return
    for a, b, off, (lo, hi) in SEG:
        if a <= t < b:
            V.graphics(ov, min(max(t - off, lo), hi) if (lo, hi) != (0, 2.14) else min(t, 2.14))
            break
    if t >= 29.9:   # cierre: síguenos y compártelo
        d = ImageDraw.Draw(ov)
        a1 = fade(t, 29.9, 30.2)
        text_c(d, 330, 'Síguenos y compártelo', R.f_t2, WHITE, a1)
        sc = pop(t, 30.1, 0.3)
        if sc > 0:
            bw, bh = 300 * sc, 96 * sc; cx, cy = SAFE_CX - 110, 480
            pressed = t > 31.2
            d.rounded_rectangle((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), 24, fill=((60, 62, 74) if pressed else RED) + (255,))
            text_c(d, cy - 30 * sc, 'Siguiendo' if pressed else 'Seguir', R.font('InterDisplay-Black.otf', max(8, int(50 * sc))), WHITE, 1, cx=cx)
            r = 54 * sc; px = SAFE_CX + 170
            d.ellipse((px - r, cy - r, px + r, cy + r), fill=RED + (255,))
            R.plane(d, px, cy, 30 * sc, 1)
    if 21.8 <= t < 26.2 and t > 22.82:   # logo de Movilive donde se unen las señales
        sc = pop(t, 22.82, 0.35)
        lw = max(4, int(300 * sc)); lg = logo.resize((lw, max(2, int(logo.height * lw / logo.width))), Image.LANCZOS)
        ov.alpha_composite(lg, (SAFE_CX - lw // 2, 1010 - lg.height // 2 - 70))
V.graphics_orig = V.graphics
_g = V.graphics
def V_graphics(ov, t): _g(ov, t)
V.graphics = V_graphics
R.WORDS = json.load(open('/home/claude/movilive-reels/src/reel3_words_v2.json'))
R.CHUNKS[:] = R.chunks(R.WORDS)
def frame(t, caps=True):
    img = R.background(t)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); graphics(ov, t); img.alpha_composite(ov)
    top = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dt = ImageDraw.Draw(top)
    if caps and 2.10 <= t < 29.4: R.draw_caps(dt, t)
    ka = 1 - fade(t, 29.2, 29.45)
    if ka > 0 and t > 2.1:
        lg = LOGO_SMALL.copy(); lg.putalpha(LOGO_SMALL.split()[3].point(lambda v: int(v * ka * fade(t, 2.1, 2.45))))
        top.alpha_composite(lg, LOGO_POS)
    img.alpha_composite(top)
    return img.convert('RGB')
if __name__ == '__main__':
    out = sys.argv[1]
    if len(sys.argv) > 2:
        for tt in [float(x) for x in sys.argv[2].split(',')]: frame(tt).save(f'{out}_{tt:05.1f}.png')
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for n in range(int(round(TOTAL * FPS))): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
