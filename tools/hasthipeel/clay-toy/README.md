# HasthiPeel mascot as a soft 3D clay toy (Blender, free)

The little elephant built from code: big round head, large glossy eyes, tiny tusks, small floppy ears with
pink insides, chubby body, white apron with an orange star, in a matte clay material with a fingerprint-like
surface. 10 s scene: he sniffs a Christmas plum cake, turns to camera, blinks, gives a happy bounce and waves
his trunk, under a swaying star lantern. Output: `samples/hasthipeel-clay-sample.mp4`.

```bash
# one still to check the look (frame 150, half size)
blender -b -P clay_elephant.py -- still out.png 150 50
# every 2nd frame ("on twos", the stop-motion rate: 120 renders for 10 s); re-run to resume
blender -b -P clay_elephant.py -- anim frames/f_ 50 2
ffmpeg -framerate 12 -pattern_type glob -i 'frames/f_*.png' -vf "scale=1080:1920:flags=lanczos,fps=24" \
  -c:v libx264 -crf 17 -pix_fmt yuv420p clay.mp4
node ../end-card.cjs clay-with-sound.mp4 final.mp4
```

Speed: EEVEE on a 4-CPU cloud container with no GPU took ~47 s per full-size frame and ~22 s at half size, so the
sample was rendered at half size (540×960), on twos, and upscaled (about 45 minutes). On a Mac with Blender 4.x the same script renders full size far
faster. Tested with Blender 4.0.2.

Changing him: colours are hex values at the top (`skin`, `inner_ear`, `apron`...); the trunk poses are
`REST`, `SNIFF` and `WAVE`; the timing is in the per-frame loop near the end.
