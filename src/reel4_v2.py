"""Reel 4 v2 — voz nueva con "comenta DIRECTO y síguenos". Reubica los gráficos de reel4_v1
con un mapa de tiempos (nuevo -> viejo) y agrega la escena de llamada a la acción y el cierre."""
import json, math, sys, subprocess
from PIL import Image, ImageDraw
import reel4_v1 as F
import reel2_v4 as R
from reel2_v4 import (W, H, FPS, RED, WHITE, SAFE_CX, font, fade, pop, text_c, bubble, logo, LOGO_SMALL, LOGO_POS,
                      f_t1, f_t2, f_mid, f_sm, f_lab)

TOTAL = 46.2
CTA0, END0 = 34.45, 38.62
ANCH = [(0, 0), (3.32, 3.29), (5.15, 5.12), (8.13, 8.1), (10.80, 10.93), (13.29, 13.5), (14.45, 14.66), (15.65, 15.78),
        (17.97, 18.1), (19.56, 19.8), (20.93, 21.06), (23.89, 23.94), (24.61, 24.66), (25.89, 26.02), (26.85, 26.98),
        (27.45, 27.7), (28.29, 28.5), (29.25, 29.67), (30.93, 31.18), (32.28, 32.65), (34.45, 34.9)]
def warp(t):
    for (a, oa), (b, ob) in zip(ANCH, ANCH[1:]):
        if a <= t <= b: return oa + (t - a) * (ob - oa) / (b - a)
    return t
# planos extra para la llamada a la acción y el cierre (tiempo 100+ en la lista de planos)
R.SHOTS[:] = [s for s in R.SHOTS if s[0] < 35.0] + [
    (100.0, 100.0 + END0 - CTA0, 'esp2', 1.0, 1.12, .45, .45, .42),
    (100.0 + END0 - CTA0, 200.0, 'circuit', 1.0, 1.0, .5, .5, 1.0)]
def bg(t):
    return R.background(warp(t) if t < CTA0 else 100.0 + (t - CTA0))

def graphics(ov, t):
    if t < CTA0:
        F.graphics(ov, warp(t)); return
    d = ImageDraw.Draw(ov)
    if t < END0:   # comenta DIRECTO + síguenos
        text_c(d, 340, 'Si quieres más como este', f_t2, WHITE, fade(t, 34.5, 34.75) * (1 - fade(t, 37.45, 37.6)))
        a = fade(t, 35.9, 36.1) * (1 - fade(t, 37.45, 37.6))
        bubble(d, 190, 450, 600, 210, a)
        n = int(7 * fade(t, 36.75, 37.3)) if t >= 36.75 else 0
        cur = '|' if (t * 3) % 1 < 0.5 and n < 7 else ''
        if a > 0:
            d.text((240, 475), 'Comenta', font=f_lab, fill=(110, 115, 130, int(255 * a)))
            d.text((240, 520), 'DIRECTO'[:n] + cur, font=f_mid, fill=RED + (int(255 * a),))
        a5 = fade(t, 37.5, 37.7)
        if a5 > 0:
            text_c(d, 400, 'Síguenos', f_t1, WHITE, a5)
            pressed = t > 38.15
            sc = pop(t, 37.6, 0.3) * (0.94 if 38.1 < t < 38.2 else 1)
            if sc > 0:
                bw, bh = 420 * sc, 120 * sc
                d.rounded_rectangle((SAFE_CX - bw / 2, 620 - bh / 2, SAFE_CX + bw / 2, 620 + bh / 2), 26, fill=((60, 62, 74) if pressed else RED) + (255,))
                text_c(d, 620 - 38 * sc, 'Siguiendo' if pressed else 'Seguir', font('InterDisplay-Black.otf', max(8, int(64 * sc))), WHITE, 1)
            text_c(d, 740, '@movilive.global', f_mid, RED, fade(t, 37.8, 38.0))
        return
    # cierre de marca
    lw = 820; lg = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    sc = pop(t, 38.75, 0.4)
    if sc > 0:
        lw2 = max(4, int(lw * sc)); lg2 = lg.resize((lw2, max(2, int(lg.height * lw2 / lw))), Image.LANCZOS)
        ov.alpha_composite(lg2, (SAFE_CX - lw2 // 2, 640 + (lg.height - lg2.height) // 2))
    d = ImageDraw.Draw(ov)
    yb = 640 + lg.height + 60
    text_c(d, yb, 'Inteligencia creativa para el', f_sm, WHITE, fade(t, 39.85, 40.25))
    text_c(d, yb + 58, 'mundo audiovisual y digital', f_sm, WHITE, fade(t, 41.1, 41.5))
    text_c(d, 1250, '@movilive.global', f_mid, RED, fade(t, 43.0, 43.4))
    text_c(d, 400, 'Síguenos y compártelo', f_t2, WHITE, fade(t, 39.0, 39.3))

R.WORDS = [[w, max(0, a), max(0, b)] for w, a, b in json.load(open('/home/claude/movilive-reels/src/reel4_words_v2.json'))]
R.CHUNKS[:] = R.chunks(R.WORDS)

def frame(t, caps=True):
    img = bg(t)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); graphics(ov, t); img.alpha_composite(ov)
    top = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dt = ImageDraw.Draw(top)
    if caps and 2.85 <= t < END0: R.draw_caps(dt, t)
    ka = 1 - fade(t, END0 - 0.25, END0)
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
