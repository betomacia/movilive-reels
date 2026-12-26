"""Gancho sonoro de apertura (0-1,4 s): chasquido de radio, estática y tono de alerta
de despacho policial, para que el video no empiece en silencio. Mezcla sobre el audio.
Uso: python3 gancho_radio.py entrada.wav salida.wav
"""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
sr, a = wavfile.read(sys.argv[1]); a = a.astype(np.float64) / 32768
rng = np.random.default_rng(3)
n = int(1.40 * sr); t = np.arange(n) / sr; g = np.zeros(n)
band = butter(4, [400, 3200], 'band', fs=sr, output='sos')
def burst(t0, d, lvl):
    i0, k = int(t0 * sr), int(d * sr)
    nz = sosfilt(band, rng.standard_normal(k)); env = np.exp(-np.linspace(0, 5, k))
    g[i0:i0 + k] += nz / np.abs(nz).max() * env * lvl
burst(0.00, 0.22, 0.55)            # chasquido al abrir canal
# tono de alerta: dos tonos alternados rápidos (despacho prioritario)
for i in range(6):
    t0 = 0.22 + i * 0.14; f = 1050 if i % 2 == 0 else 1400
    i0, k = int(t0 * sr), int(0.12 * sr); tt = np.arange(k) / sr
    tone = np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 + np.sin(2 * np.pi * f * tt) * 0.5
    env = np.minimum(1, np.minimum(tt / 0.005, (0.12 - tt) / 0.01))
    g[i0:i0 + k] += sosfilt(band, tone) * env * 0.35
# estática de fondo hasta que entra la central
st = sosfilt(band, rng.standard_normal(n)); g += st / np.abs(st).max() * 0.06
burst(1.18, 0.18, 0.45)            # chasquido antes de la voz
g = np.tanh(g * 1.4) / np.tanh(1.4) * 0.6
fo = int(0.08 * sr); g[-fo:] *= np.linspace(1, 0, fo)
a[:n] += g[:, None]
a = np.clip(a, -1, 1)
wavfile.write(sys.argv[2], sr, (a * 32767).astype(np.int16))
