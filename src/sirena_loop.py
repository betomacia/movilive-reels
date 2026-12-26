"""Sirena constante a partir de la sirena real del comienzo (3 s).
Toma ciclos completos del tramo estable, los encadena con fundido y
aplana el nivel para que no se aleje ni se acerque.
Uso: python3 sirena_loop.py entrada.wav salida.wav duracion_s
"""
import sys, numpy as np
from scipy.io import wavfile
inp, out, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
sr, x = wavfile.read(inp); x = x.astype(np.float64)
a, b = int(1.58 * sr), int(2.60 * sr)
seg = x[a:b]
# periodo exacto por autocorrelación de la envolvente (0.25-0.45 s)
env = np.abs(seg); k = int(0.01 * sr)
env = np.convolve(env, np.ones(k) / k, 'same')
env -= env.mean()
ac = np.correlate(env, env, 'full')[len(env) - 1:]
lo, hi = int(0.25 * sr), int(0.45 * sr)
P = lo + int(np.argmax(ac[lo:hi]))
nc = len(seg) // P
cyc = seg[:nc * P]
# nivel igual en cada ciclo
for i in range(nc):
    c = cyc[i * P:(i + 1) * P]; c *= 1.0 / (np.sqrt((c ** 2).mean()) + 1e-9)
xf = int(0.02 * sr)
n = int(dur * sr); y = np.zeros(n + len(cyc)); pos = 0
fin = np.linspace(0, 1, xf); fout = 1 - fin
while pos < n:
    blk = np.concatenate([cyc, cyc[:xf]]).copy()
    blk[:xf] *= fin if pos else 1; blk[-xf:] *= fout
    y[pos:pos + len(blk)] += blk; pos += len(cyc)
y = y[:n]
y /= np.abs(y).max(); y *= 0.9
wavfile.write(out, sr, y.astype(np.float32))
print('periodo %.3f s, ciclos %d' % (P / sr, nc))
