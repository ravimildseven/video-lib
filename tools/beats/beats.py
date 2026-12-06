"""Beat times for cutting to music, with librosa (ISC).

    python beats.py music.mp3                 # tempo + first beats, full band vs bass band
    python beats.py music.mp3 --json beats.json   # also write the bass-band beat times

Why two bands: on a track with off-beat hi-hats, librosa's default full-band beat_track gets the tempo right but
can lock onto the hats, so every beat lands half a beat late. Tracking the onset envelope below 150 Hz (kick and
bass) put beats within 20–45 ms of the true grid (full band: half a beat out) on the test tracks. trim=False keeps the first beats, which
beat_track drops by default. Clips shorter than ~15 s give unreliable tempos (an 8 s clip read 244.6 BPM).
"""
import argparse, json, warnings
import librosa, numpy as np

warnings.filterwarnings("ignore", message="Empty filters")
ap = argparse.ArgumentParser()
ap.add_argument("audio"); ap.add_argument("--json")
a = ap.parse_args()
y, sr = librosa.load(a.audio, sr=None, mono=True)
out = {}
for name, kw in [("full", {}), ("bass", {"fmax": 150, "n_mels": 32})]:
    env = librosa.onset.onset_strength(y=y, sr=sr, **kw)
    tempo, beats = librosa.beat.beat_track(onset_envelope=env, sr=sr, units="time", trim=False)
    out[name] = {"tempo": round(float(np.atleast_1d(tempo)[0]), 2), "beats": [round(float(b), 3) for b in beats]}
    print(f"{name:4s} band  tempo {out[name]['tempo']:6.1f}  first beats {out[name]['beats'][:6]}")
rms = librosa.feature.rms(y=y)[0]
loud = float(librosa.frames_to_time(int(np.argmax(rms)), sr=sr))
print(f"loudest moment {loud:.2f} s   duration {len(y) / sr:.2f} s")
if a.json:
    json.dump({"tempo": out["bass"]["tempo"], "beats": out["bass"]["beats"], "loudest": round(loud, 3)}, open(a.json, "w"))
    print("wrote", a.json)
