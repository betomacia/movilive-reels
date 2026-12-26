"""Mezcla final IRIS: voces+música (de ElevenLabs) + sirena constante.
La sirena entra justo cuando termina "En camino" y sigue a nivel fijo hasta el cierre.
Uso: python3 mezcla_iris.py voces_musica.mp3 sirena_loop.wav inicio_sirena_s salida.mp3
"""
import sys, subprocess, numpy as np
from scipy.io import wavfile
vm, sir, t0, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
SR = 48000
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', vm, '-ac', '2', '-ar', str(SR), '/tmp/vm.wav'], check=True)
_, a = wavfile.read('/tmp/vm.wav'); a = a.astype(np.float64) / 32768.0
_, s = wavfile.read(sir); s = s.astype(np.float64)
n = len(a); i0 = int(t0 * SR)
siren = np.zeros(n)
L = min(len(s), n - i0); siren[i0:i0 + L] = s[:L]
# entrada corta (80 ms) y salida en los últimos 1,5 s
fi = int(0.08 * SR); siren[i0:i0 + fi] *= np.linspace(0, 1, fi)
fo = int(1.5 * SR); siren[n - fo:] *= np.linspace(1, 0, fo)
# nivel de sirena: 10 dB por debajo del nivel medio de la voz
rms_v = np.sqrt((a[a.any(1)] ** 2).mean())
siren *= rms_v * 10 ** (-10 / 20) / (np.sqrt((s ** 2).mean()) + 1e-9)
mix = a + siren[:, None]
mix /= max(1.0, np.abs(mix).max() / 0.95)
wavfile.write('/tmp/mix.wav', SR, (mix * 32767).astype(np.int16))
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', '/tmp/mix.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
                '-ar', '48000', '-b:a', '192k', out], check=True)
print('ok', out)
