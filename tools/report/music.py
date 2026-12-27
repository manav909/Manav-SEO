"""Music bed for the report video, one mood per edition (python3 music.py out.wav seconds [mood]):
calm (pad Am F C G, 90 bpm), warm (C G Am F, 96 bpm, softer pulse), bright (D A Bm G, 112 bpm, a pluck on the off-beat),
cinematic (Dm Bb F C, 72 bpm, deep bass), lofi (Fmaj7 Em7 Dm7 Cmaj7, 82 bpm, swung hats)."""
import sys, numpy as np, soundfile as sf
out, T = sys.argv[1], float(sys.argv[2]); mood = sys.argv[3] if len(sys.argv) > 3 else 'calm'
MOODS = {'calm': ([[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]], 90, 0.10, 0.0, 0.0),
         'warm': ([[48, 55, 60, 64], [55, 59, 62, 67], [57, 60, 64, 69], [53, 57, 60, 65]], 96, 0.07, 0.0, 0.0),
         'bright': ([[50, 57, 62, 66], [57, 61, 64, 69], [59, 62, 66, 71], [55, 59, 62, 67]], 112, 0.08, 0.05, 0.0),
         'cinematic': ([[50, 57, 62, 65], [46, 53, 58, 62], [53, 57, 60, 65], [48, 55, 60, 64]], 72, 0.12, 0.0, 0.0),
         'lofi': ([[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]], 82, 0.08, 0.0, 0.035)}
CH, BPM, KICK, PLUCK, HAT = MOODS.get(mood, MOODS['calm'])
sr = 48000; n = int(T * sr)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
ch = CH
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
beat = 60 / BPM
rng = np.random.default_rng(7)
for bi, bt in enumerate(np.arange(0, T, beat)):
    s0 = int(bt * sr); m = min(n - s0, int(0.35 * sr)); tt = np.arange(m) / sr
    k = (np.sin(2 * np.pi * (55 + 40 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9) * KICK).astype(np.float32); L[s0:s0 + m] += k; R[s0:s0 + m] += k
    c = ch[int(bt / seg) % 4]
    if PLUCK:  # a soft pluck on the off-beat, walking the chord
        o = int((bt + beat / 2) * sr); m2 = min(n - o, int(0.4 * sr))
        if m2 > 0:
            t2 = np.arange(m2) / sr; f = hz(c[bi % 4] + 12)
            p = (np.sin(2 * np.pi * f * t2) * np.exp(-t2 * 7) * PLUCK).astype(np.float32); L[o:o + m2] += p * 0.8; R[o:o + m2] += p
    if HAT:  # swung noise hats
        o = int((bt + beat * 0.62) * sr); m2 = min(n - o, int(0.06 * sr))
        if m2 > 0:
            h = (rng.standard_normal(m2) * np.exp(-np.arange(m2) / sr * 60) * HAT).astype(np.float32); L[o:o + m2] += h; R[o:o + m2] += h
x = np.stack([L, R], 1); x /= np.max(np.abs(x)) * 1.1
sf.write(out, x, sr)
