# 30 s test track at a known tempo: kick on every beat, hats on off-beats, a bass note per bar, light noise.
import sys, numpy as np, soundfile as sf
bpm, sr, dur = float(sys.argv[2]), 44100, 30.0
t = np.arange(int(sr * dur)) / sr; y = 0.01 * np.random.default_rng(1).standard_normal(t.size)
beat = 60 / bpm
for i in range(int(dur / beat)):
    s = int(i * beat * sr); n = int(0.25 * sr); tt = np.arange(n) / sr
    kick = np.sin(2 * np.pi * (50 + 80 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 12)
    y[s:s + n] += 0.8 * kick[: len(y[s:s + n])]
    h = int((i + 0.5) * beat * sr); hn = int(0.05 * sr)
    y[h:h + hn] += 0.15 * np.random.default_rng(i).standard_normal(len(y[h:h + hn])) * np.exp(-np.arange(len(y[h:h + hn])) / sr * 60)
    if i % 4 == 0:
        bn = int(4 * beat * sr); bt = np.arange(bn) / sr
        y[s:s + bn] += (0.2 * np.sin(2 * np.pi * [55, 65.4, 49, 73.4][(i // 4) % 4] * bt) * np.exp(-bt))[: len(y[s:s + bn])]
sf.write(sys.argv[1], y / np.abs(y).max() * 0.9, sr)
