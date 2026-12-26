"""Apertura IRIS v4: llamada de apoyo de otro móvil con efecto de radio real
(paso de banda de radio, saturación, estática, chasquidos de apertura y cierre),
seguida de la mezcla aprobada desplazada SH segundos.
Uso: python3 apertura_radio.py apoyo.mp3 mezcla_aprobada.wav salida.wav [muestra.wav]
"""
import sys, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 48000; SH = 1.6; OFF = 0.15
ap, mix, out = sys.argv[1], sys.argv[2], sys.argv[3]
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', ap, '-ac', '1', '-ar', str(SR), '/tmp/apoyo.wav'], check=True)
_, v = wavfile.read('/tmp/apoyo.wav'); v = v.astype(np.float64) / 32768
sr, m = wavfile.read(mix); m = m.astype(np.float64) / 32768
assert sr == SR
rng = np.random.default_rng(5)
band = butter(4, [450, 2800], 'band', fs=SR, output='sos')
# voz de radio: banda estrecha, saturada, con ligera modulación de amplitud (portadora inestable)
r = sosfilt(band, v)
r = np.tanh(r / (np.abs(r).max() + 1e-9) * 3.0)
t = np.arange(len(r)) / SR
r *= 0.85 + 0.15 * np.sin(2 * np.pi * 7.3 * t)
r = sosfilt(band, r)
r = r / np.abs(r).max() * 0.75
n = int((OFF + len(v) / SR + 0.35) * SR)
g = np.zeros(n)
def burst(t0, d, lvl):
    i0, k = int(t0 * SR), int(d * SR)
    nz = sosfilt(band, rng.standard_normal(k)); env = np.exp(-np.linspace(0, 6, k))
    g[i0:i0 + k] += nz / np.abs(nz).max() * env * lvl
burst(0.0, 0.14, 0.6)                                   # abre canal
st = sosfilt(band, rng.standard_normal(n)); g += st / np.abs(st).max() * 0.10   # estática
i0 = int(OFF * SR); g[i0:i0 + len(r)] += r
burst(OFF + len(v) / SR + 0.02, 0.16, 0.55)             # cierra canal ("roger beep" seco)
fo = int(0.06 * SR); g[-fo:] *= np.linspace(1, 0, fo)
# mezcla final: apertura + mezcla aprobada desplazada SH
L = int(SH * SR) + len(m)
y = np.zeros((L, 2))
y[int(SH * SR):] += m
y[:n] += g[:, None]
y = np.clip(y, -1, 1)
wavfile.write(out, SR, (y * 32767).astype(np.int16))
if len(sys.argv) > 4:
    wavfile.write(sys.argv[4], SR, (y[:int(9.0 * SR)] * 32767).astype(np.int16))
print('ok', L / SR)
