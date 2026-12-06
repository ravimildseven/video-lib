#!/usr/bin/env python3
"""HasthiPeel rough cut: approved stills + a shot list -> a playable episode with sound, before any video credits.

    python roughcut.py episode.json out.mp4              # 540x960 rough cut (the default in episode.json)
    python roughcut.py episode.json out.mp4 --size 1080x1920

What it does, all free and local:
  * each still gets one gentle camera move that stays INSIDE the image (zoom never below 1.0, the crop never
    leaves the picture), so nothing is "revealed" beyond the frame you approved
  * scenes cross-fade; scene 1 starts moving on frame one (no fade from black)
  * ambient sound beds and spot effects synthesised from the same timeline (no downloads, no licences)
  * optional music file of your own, mixed under
  * the "Follow for more 🐘" end card via end-card.cjs (real font, real emoji)
  * checks on the delivered file: decodes, length, loudness and true peak, and a review sheet of the
    first and last frames, both sides of every join, and the end card. Written to <out>.report.md

Optional episode keys: "loudness" (target LUFS, default -18), "music" + "music_db", "crossfade", "fps", "size".

Needs: Python 3 with numpy, pillow, scipy; ffmpeg/ffprobe; for the end card, Node + Playwright.
"""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000

# ---------------------------------------------------------------- camera
MOVES = {  # (zoom start, zoom end, centre start, centre end); centres are fractions of the image
    "push_in":    (1.00, 1.12, None, "focus"),
    "pull_back":  (1.12, 1.00, "focus", None),
    "pan_left":   (1.12, 1.12, (0.62, 0.5), (0.38, 0.5)),
    "pan_right":  (1.12, 1.12, (0.38, 0.5), (0.62, 0.5)),
    "drift_up":   (1.10, 1.10, (0.5, 0.60), (0.5, 0.40)),
    "drift_down": (1.10, 1.10, (0.5, 0.40), (0.5, 0.60)),
    "arc":        (1.04, 1.12, (0.44, 0.52), "focus"),
    "hold":       (1.00, 1.03, None, None),
}

def ease(u): return 0.5 - 0.5 * math.cos(math.pi * min(1, max(0, u)))

def cover(img, w, h):
    """Scale and centre-crop the still to fill w x h (no letterbox)."""
    s = max(w / img.width, h / img.height)
    im = img.resize((math.ceil(img.width * s), math.ceil(img.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))

def view(base, w, h, zoom, cx, cy):
    """Crop a 1/zoom window centred at (cx, cy), clamped inside the image, and scale it to w x h."""
    bw, bh = base.width / zoom, base.height / zoom
    x0 = min(max(cx * base.width - bw / 2, 0), base.width - bw)
    y0 = min(max(cy * base.height - bh / 2, 0), base.height - bh)
    return base.transform((w, h), Image.EXTENT, (x0, y0, x0 + bw, y0 + bh), Image.BICUBIC)

def camera(scene, u):
    z0, z1, c0, c1 = MOVES[scene.get("move", "push_in")]
    f = tuple(scene.get("focus", (0.5, 0.5)))
    c0 = f if c0 == "focus" else (c0 or (0.5, 0.5))
    c1 = f if c1 == "focus" else (c1 or (0.5, 0.5))
    k = ease(u)
    return z0 + (z1 - z0) * k, c0[0] + (c1[0] - c0[0]) * k, c0[1] + (c1[1] - c0[1]) * k

# ---------------------------------------------------------------- sound
rng = np.random.default_rng(11)
def _b(kind, f, order=2):
    return signal.butter(order, [x / (SR / 2) for x in f] if isinstance(f, (list, tuple)) else f / (SR / 2), kind)
def lp(x, f, o=2): b, a = _b("low", f, o); return signal.lfilter(b, a, x)
def hp(x, f, o=2): b, a = _b("high", f, o); return signal.lfilter(b, a, x)
def bp(x, lo, hi, o=2): b, a = _b("band", (lo, hi), o); return signal.lfilter(b, a, x)
def noise(n): return rng.standard_normal(n)
def tone(freq, dur, decay, gain, partials=((1, 1.0),)):
    k = np.arange(int(dur * SR)) / SR
    return sum(g * np.sin(2 * np.pi * freq * p * k) for p, g in partials) * np.exp(-k * decay) * gain

def events(n, rate, make):
    """Scatter short sounds at a Poisson rate (per second) over n samples, each panned at random."""
    L, R = np.zeros(n), np.zeros(n)
    t = rng.exponential(1 / rate)
    while t < n / SR:
        s = make(); i = int(t * SR); j = min(n, i + len(s)); p = rng.uniform(-0.7, 0.7)
        L[i:j] += s[: j - i] * math.sqrt((1 - p) / 2); R[i:j] += s[: j - i] * math.sqrt((1 + p) / 2)
        t += rng.exponential(1 / rate)
    return L, R

def bed(kind, n):
    """A stereo ambient bed. Kinds: room kitchen rain night birds water wind fire temple none."""
    k = np.arange(n) / SR
    room = lambda g=1.0: (lp(noise(n), 260) * 0.05 * g, lp(noise(n), 260) * 0.05 * g)
    if kind == "none": return np.zeros(n), np.zeros(n)
    if kind == "room": return room()
    if kind == "kitchen":
        L, R = room()
        sim = bp(noise(n), 300, 2500) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 1.7 * k))) * 0.02
        cl, cr = events(n, 0.35, lambda: tone(rng.uniform(1800, 3200), 0.4, 18, 0.05, ((1, 1), (2.7, 0.4))))
        return L + sim + cl, R + sim * 0.9 + cr
    if kind == "rain":
        h = 0.07
        L, R = bp(noise(n), 700, 7000) * h, bp(noise(n), 700, 7000) * h
        dl, dr = events(n, 40, lambda: hp(noise(int(0.01 * SR)), 2000) * np.exp(-np.arange(int(0.01 * SR)) / SR * 500) * 0.04)
        return L + dl, R + dr
    if kind == "night":
        L, R = room(0.8)
        cri = np.sin(2 * np.pi * 4700 * k) * (np.sin(2 * np.pi * 30 * k) > 0) * ((k + 0.4) % 1.2 < 0.22) * 0.02
        return L + cri, R + np.roll(cri, int(0.37 * SR)) * 0.8
    if kind == "birds":
        L, R = room(0.6)
        def chirp():
            d = rng.uniform(0.08, 0.18); m = np.arange(int(d * SR)) / SR; f0 = rng.uniform(2600, 4200)
            return np.sin(2 * np.pi * (f0 * m + rng.uniform(4000, 12000) * m * m)) * np.sin(np.pi * m / d) * 0.06
        bl, br = events(n, 1.2, chirp)
        return L + bl, R + br
    if kind == "water":
        mod = 0.6 + 0.4 * np.sin(2 * np.pi * 0.23 * k) * np.sin(2 * np.pi * 0.07 * k + 1)
        return bp(noise(n), 250, 2500) * 0.06 * mod, bp(noise(n), 250, 2500) * 0.06 * mod[::-1]
    if kind == "wind":
        sw = 0.5 + 0.5 * np.sin(2 * np.pi * 0.11 * k) ** 2
        return lp(noise(n), 700) * 0.08 * sw, lp(noise(n), 650) * 0.08 * sw
    if kind == "fire":
        L, R = lp(noise(n), 180) * 0.06, lp(noise(n), 180) * 0.06
        cl, cr = events(n, 9, lambda: hp(noise(int(0.004 * SR)), 1500) * rng.uniform(0.02, 0.08))
        return L + cl, R + cr
    if kind == "temple":
        L, R = room(0.7)
        b = sfx("bell")
        L[: len(b)] += b * 0.5; R[: len(b)] += b * 0.5
        return L, R
    raise SystemExit(f"unknown ambient: {kind}")

def sfx(kind):
    """Spot effects. Kinds: chime plink pop whoosh bell clink sparkle thud."""
    if kind == "chime": return tone(1318.5, 2.0, 2.2, 0.12, ((1, 1), (1.5, 0.5), (2, 0.35)))
    if kind == "plink":
        m = np.arange(int(0.3 * SR)) / SR; return np.sin(2 * np.pi * (1700 * m - 1800 * m * m)) * np.exp(-m * 24) * 0.3
    if kind == "pop":
        m = np.arange(int(0.2 * SR)) / SR; return np.sin(2 * np.pi * (240 * m - 320 * m * m)) * np.exp(-m * 30) * 0.4
    if kind == "whoosh":
        m = np.arange(int(0.7 * SR)) / SR; return bp(noise(len(m)), 400, 3500) * np.sin(np.pi * m / 0.7) ** 2 * 0.18
    if kind == "bell": return tone(392, 4.0, 0.9, 0.16, ((1, 1), (2.76, 0.45), (5.4, 0.25), (8.9, 0.12)))
    if kind == "clink": return tone(2900, 0.6, 14, 0.12, ((1, 1), (2.4, 0.5)))
    if kind == "sparkle":
        out = np.zeros(int(1.2 * SR))
        for i, f in enumerate((1568, 1976, 2349, 3136)):
            s = tone(f, 0.8, 5, 0.06); j = int(i * 0.09 * SR); out[j:j + len(s)] += s
        return out
    if kind == "thud":
        m = np.arange(int(0.3 * SR)) / SR; return np.sin(2 * np.pi * (90 * m - 60 * m * m)) * np.exp(-m * 18) * 0.5
    raise SystemExit(f"unknown sfx: {kind}")

# ---------------------------------------------------------------- loudness
def write_wav(path, L, R):
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(np.stack([L, R], 1), -1, 1) * 32767).astype(np.int16).tobytes())

def loudness(path):
    """Integrated loudness (LUFS) by ffmpeg's EBU R128 meter."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float([l for l in err.splitlines() if l.strip().startswith("I:")][-1].split(":")[1].split()[0])

def limit(x, ceiling=0.79, knee=0.6):
    """Soft limiter: untouched below the knee, eased into the ceiling above it."""
    a = np.abs(x); over = a > knee
    y = x.copy(); r = ceiling - knee
    y[over] = np.sign(x[over]) * (knee + r * np.tanh((a[over] - knee) / r))
    return y

# ---------------------------------------------------------------- build
def plan(ep):
    xf = float(ep.get("crossfade", 0.5)); t = 0.0; out = []
    for i, s in enumerate(ep["scenes"]):
        d = float(s["seconds"]); out.append((t, t + d)); t += d - xf
    return out, xf, out[-1][1]

def build(ep_path, out, size=None):
    ep = json.load(open(ep_path)); root = os.path.dirname(os.path.abspath(ep_path))
    W, H = map(int, (size or ep.get("size", "540x960")).split("x")); fps = int(ep.get("fps", 30))
    spans, xf, total = plan(ep)
    n_frames = round(total * fps)
    # stills are cover-fitted at 1.15x the output so the deepest zoom (1.12) stays sharp
    bases = [cover(Image.open(os.path.join(root, s["image"])).convert("RGB"), int(W * 1.15), int(H * 1.15)) for s in ep["scenes"]]

    # sound
    n = int(total * SR); L, R = np.zeros(n), np.zeros(n)
    for (a, b), s in zip(spans, ep["scenes"]):
        i, j = int(a * SR), min(n, int(b * SR)); m = j - i
        bl, br = bed(s.get("ambient", "room"), m)
        env = np.ones(m); fade = int(xf * SR)
        if fade and m > 2 * fade:
            env[:fade] = np.linspace(0, 1, fade) if a > 0 else 1; env[-fade:] = np.linspace(1, 0, fade) if b < total else 1
        L[i:j] += bl * env; R[i:j] += br * env
        for e in s.get("sfx", []):
            x = sfx(e["sound"]) * float(e.get("gain", 1.0)); p = float(e.get("pan", 0.0))
            k = int((a + float(e["at"])) * SR); kk = min(n, k + len(x))
            L[k:kk] += x[: kk - k] * math.sqrt((1 - p) / 2); R[k:kk] += x[: kk - k] * math.sqrt((1 + p) / 2)
    if ep.get("music"):
        mus = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(root, ep["music"]), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        mm = np.frombuffer(mus, np.float32).reshape(-1, 2)[:n]; g = 10 ** (float(ep.get("music_db", -14)) / 20)
        L[: len(mm)] += mm[:, 0] * g; R[: len(mm)] += mm[:, 1] * g
    t = np.arange(n) / SR
    fade = np.minimum(1, t / 0.08) * np.minimum(1, (total - t) / 0.8)
    L *= fade; R *= fade
    wav = out.rsplit(".", 1)[0] + ".wav"
    pk = max(np.abs(L).max(), np.abs(R).max(), 1e-9); L *= 0.5 / pk; R *= 0.5 / pk
    write_wav(wav, L, R)
    # bring it to the target loudness (default -18 LUFS), then a soft limiter keeps peaks under about -2 dBFS
    gain = 10 ** ((float(ep.get("loudness", -18)) - loudness(wav)) / 20)
    L, R = limit(L * gain), limit(R * gain)
    write_wav(wav, L, R)

    # picture
    body = out.rsplit(".", 1)[0] + ".body.mp4" if ep.get("end_card") else out
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                          "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", body], stdin=subprocess.PIPE)
    for f in range(n_frames):
        tt = f / fps; layers = []
        for (a, b), s, base in zip(spans, ep["scenes"], bases):
            if a <= tt < b:
                z, cx, cy = camera(s, (tt - a) / (b - a))
                alpha = 1.0 if a == 0 else min(1.0, (tt - a) / xf) if xf else 1.0
                layers.append((view(base, W, H, z, cx, cy), alpha))
        img = layers[0][0]
        for im, al in layers[1:]: img = Image.blend(img, im, al)
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait()

    if ep.get("end_card"):
        ec = ep["end_card"]
        cmd = ["node", os.path.join(HERE, "end-card.cjs"), body, out, "--text", ec.get("text", "Follow for more 🐘"),
               "--seconds", str(ec.get("seconds", 2.5)), "--y", str(ec.get("y", 0.8))]
        r = subprocess.run(cmd)
        if r.returncode: print("end card failed; delivering without it"); os.replace(body, out)
        else: os.remove(body)
    check(out, ep, spans, xf, total, fps)

# ---------------------------------------------------------------- checks
def check(out, ep, spans, xf, total, fps):
    rep = [f"# Rough cut check: {os.path.basename(out)}", ""]
    dec = subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", out, "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"], capture_output=True, text=True)
    rep.append(f"- Decodes cleanly: {'yes' if not dec.stderr.strip() and dec.returncode == 0 else 'NO: ' + dec.stderr.strip()[:300]}")
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration,width,height", "-of", "json", out], capture_output=True, text=True).stdout)
    v = [s for s in pr["streams"] if s["codec_type"] == "video"][0]; a = [s for s in pr["streams"] if s["codec_type"] == "audio"]
    rep.append(f"- Length: video {float(v['duration']):.2f} s, audio {float(a[0]['duration']):.2f} s (planned {total:.2f} s), {v['width']}x{v['height']}")
    lo = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", out, "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = [l.split(":")[1].strip() for l in lo.splitlines() if l.strip().startswith("I:")][-1]
    P = [l.split(":")[1].strip() for l in lo.splitlines() if l.strip().startswith("Peak:")][-1]
    rep.append(f"- Loudness {I}, true peak {P} (aim: about -16 to -20 LUFS for Shorts/Reels, true peak below -1)")
    # review sheet: first, last, both sides of every join, the end card
    marks = [("first frame", 0.0)]
    for i, (a, b) in enumerate(spans[1:], 1):
        marks += [(f"join {i} before", max(0, a - 1 / fps)), (f"join {i} after", a + xf)]
    ec = ep.get("end_card")
    if ec: marks.append(("end card", total - float(ec.get("seconds", 2.5)) + 0.6))
    marks.append(("last frame", total - 1.5 / fps))
    sheet = out.rsplit(".", 1)[0] + ".review.jpg"
    ims = []
    for label, tt in marks:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{tt:.3f}", "-i", out, "-frames:v", "1", "-vf", "scale=240:-2", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        h = len(raw) // (240 * 3); ims.append(Image.frombytes("RGB", (240, h), raw[: 240 * 3 * h]))
    cols = min(6, len(ims)); rows = math.ceil(len(ims) / cols); ch = ims[0].height + 24
    sh = Image.new("RGB", (cols * 246, rows * ch), "white"); d = ImageDraw.Draw(sh)
    for i, (im, (label, tt)) in enumerate(zip(ims, marks)):
        x, y = (i % cols) * 246, (i // cols) * ch
        sh.paste(im, (x, y)); d.text((x + 4, y + im.height + 5), f"{label}  {tt:.2f}s", fill="black")
    sh.save(sheet, quality=88)
    rep.append(f"- Review sheet ({', '.join(l for l, _ in marks)}): {os.path.basename(sheet)}")
    rep += ["", "Not checked: how it sounds. The sound was measured, not heard; listen before judging the mix.",
            "Look at the sheet for: the elephant looking the same in every scene, nothing important cut off by the",
            "camera moves, and the end card clear of the elephant's face and trunk."]
    open(out.rsplit(".", 1)[0] + ".report.md", "w").write("\n".join(rep) + "\n")
    print("\n".join(rep))

if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] in ("-h", "--help"): print(__doc__); sys.exit(0)
    size = sys.argv[sys.argv.index("--size") + 1] if "--size" in sys.argv else None
    build(sys.argv[1], sys.argv[2], size)
