"""Soft music bed for the report video: a calm pad (Am F C G), gentle bass and a light pulse. python3 music.py out.wav seconds"""
import sys, numpy as np, soundfile as sf
out, T = sys.argv[1], float(sys.argv[2])
sr = 48000; n = int(T * sr)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
ch = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]]
L = np.zeros(n, np.float32); R = np.zeros(n, np.float32); seg = 8.0
for i in range(int(T / seg) + 1):
    c = ch[i % 4]; s0 = int(i * seg * sr); s1 = min(n, int((i + 1) * seg * sr + 2 * sr))
    if s0 >= n: break
    tt = np.arange(s1 - s0) / sr; env = np.minimum(1, tt / 2.0) * np.minimum(1, np.maximum(0, (seg + 2 - tt) / 2.5))
    for j, m in enumerate(c):
        f = hz(m); d = 1.003 if j % 2 else 0.997
        L[s0:s1] += ((np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt + 1) + 0.12 * np.sin(6 * np.pi * f * tt)) * env * 0.05).astype(np.float32)
        R[s0:s1] += ((np.sin(2 * np.pi * f * d * tt) + 0.3 * np.sin(4 * np.pi * f * d * tt + 1)) * env * 0.05).astype(np.float32)
    bass = (np.sin(2 * np.pi * hz(c[0] - 12) * tt) * env * 0.07).astype(np.float32); L[s0:s1] += bass; R[s0:s1] += bass
beat = 60 / 90
for bt in np.arange(0, T, beat):
    s0 = int(bt * sr); m = min(n - s0, int(0.35 * sr)); tt = np.arange(m) / sr
    k = (np.sin(2 * np.pi * (55 + 40 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9) * 0.10).astype(np.float32); L[s0:s0 + m] += k; R[s0:s0 + m] += k
x = np.stack([L, R], 1); x /= np.max(np.abs(x)) * 1.1
sf.write(out, x, sr)
