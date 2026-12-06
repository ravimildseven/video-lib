# First Rain (make-the-film test, Dec 6, 2026)

*Rain finally reaches a seed buried in cracked, sun-baked soil. It drinks, splits, and pushes a shoot up through
the mud that opens two leaves just as the clouds part.*

12 s, 1080×1920, 30 fps, stereo. Made with the make-the-film method: no AI generation, no templates. The
picture is drawn by `film.py` with pycairo, the sound is synthesised in NumPy from the same timeline, and ffmpeg
encodes both. Not attached to any channel. Output: `samples/first-rain.mp4` (a 2.5 MB copy at CRF 24; the CRF 17 master was 110 MB, too big for GitHub, because of the moving grain).

```bash
pip install pycairo numpy scipy pillow        # needs Cairo (brew install cairo pkg-config on a Mac)
python film.py frames 0,4.5,8.3,11.33 sheet.png 0.25   # look at moments
python film.py film workprint.mp4 0.5                    # 540x960 rough cut, ~10 s to render here
python film.py film first-rain.mp4 1.0                   # master, ~35 s to render here
```

## What the method changed

1. **Two-sentence film** first; one picture from the machine in the first minutes.
2. **Biggest doubt, tested:** "will a shoot pushing up through soil read on a phone?" It read, but at a tenth of
   the frame. That changed the staging, not the idea: a camera that drops to the seed as the water arrives,
   follows the shoot up and ends close on the sprout. The soak was also made to reach the seed sooner.
3. **Workprint** at 540×960 with sound, rendered in 10 s.
4. **Looked where films break**: the first drop's landing was invisible (no splash, no wet mark), and the last
   drop off the leaf was a faint dot on a pale sky. Both were fixed and looked at again. Also fixed: a black band
   below the world in the wide shot, and the sky turning back to dry orange as the clouds left.
5. **Delivered file checked**:
   - decodes clean (`ffmpeg -xerror`), 12.000 s, 360 frames, audio 12.000 s;
   - loudness −19.8 LUFS integrated, true peak −6.1 dBTP;
   - sync, measured on the decoded audio: first drop 0 ms, shoot breaking the surface 0 ms, last drop 0 ms;
   - frames decoded from the master at the moments above: `docs/samples/first-rain-frames.png`.
   - **Not heard.** The sound (cicadas, first drop, thunder, rain, seed cracking, a creak under the soil, the
     breach, birds, a warm chord, the last drop) was measured, not listened to. Balance and feel are unchecked.
