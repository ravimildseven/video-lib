# HasthiPeel episode: context for a new Claude session

Paste this whole message into the new session. It holds everything needed; no other file is required.

## Who you are working for and the channel

HasthiPeel is a wordless, Ghibli-style cozy animation channel (YouTube Shorts and Instagram Reels) starring a
recurring baby elephant mascot. The look is made by **image generation first, then image-to-video**. Code
animation tools (Manim, Blender, Remotion, pixel-art effects) were tested and do not make this look: don't use
them for HasthiPeel.

## Standing rules (non-negotiable)

- **Paid generation needs a price estimate and my yes first.** Every image batch and every video batch.
- **Do not upload, post or attach anything to any channel.** I post it myself.
- No dialogue. No text baked into AI images or video. The only text is the closing line, added in post.
- No real named people, no brand logos or trademarked characters. Real public landmarks are fine; branded
  attractions (theme parks) are not.
- Devotional content stays small and quiet: a small idol, a single diya, a quiet gesture.
- Never dramatize real, ongoing tragedies or current disasters.

## The mascot (copy into every image prompt, word for word)

> a small round baby elephant with soft grey-blue skin with warm undertones, large expressive round eyes, tiny
> tusks just starting to show, small floppy ears, chubby huggable proportions

Add "wearing a small white apron" for cooking scenes. There is no character lock in the generators, so this
repeated description is the only thing that keeps him consistent.

## What the channel data says

- Best video (8.08% CTR): a flood-and-grace story with an emotional payoff. Problem → resolution hooks well.
- Tying an episode to a real festival date spiked views on the day (Janmashtami).
- CTR (6.16% avg) is fine; the weak spot is subscribers (~1% of viewers). Retention and the ending matter most.
- Instagram found reach faster than YouTube Shorts on the same content.
- The niche's top videos run 33–178 s with a real arc, not 10 s loops.

## Structure rules for every episode

1. **Open on movement.** A still establishing shot was the #1 reason viewers skipped, on both platforms.
2. **A real arc:** setup → process → build → emotional peak → close. Each scene tonally different.
3. **One gentle camera move per scene** (push-in, pan or arc).
4. **Compose the full final frame in the image.** The video step must never reveal anything beyond the
   image's edges (a pull-back once grew a building out of nowhere). Restrained motion inside the frame only.
5. **Do QA on the stills**, where a redo costs about 150 credits, never on the video (2,600+ credits).
6. **Closing signature:** in the last scene the elephant turns to camera and gives a small warm wave. Then
   "Follow for more 🐘" is added in post (not by AI).

## The job

Make this episode, stopping where it says STOP:

```text
Idea: ____________________________  (one line: what the little elephant does, and where)
Real date it ties to: ____________  (festival or day; "none" is fine)
Length: about 40 s, 5 scenes, 9:16

1. Write the shot list: 5 scenes (setup, process, playful build, emotional peak, closing wave). Scene 1
   opens on movement. Each scene has one gentle camera move that stays inside the frame. STOP for my OK.
2. Write one image prompt per scene with the mascot description word for word. Full final frame, no text,
   no logos, no real named people. Tell me the price of the 5 images. STOP for my yes.
3. Generate the 5 stills and show them side by side. STOP: I approve or ask for redos.
4. Free rough cut (see "Rough cut" below): play the approved stills in order with gentle camera moves,
   cross-fades, placeholder ambient sound and the closing line, so I can judge pacing before paying for
   video. STOP: I watch it and say what to change.
5. Write restrained motion prompts for the approved stills (small movement inside the frame, ambient sound
   only, no dialogue). Tell me the exact total video price. STOP for my yes. Start no video before it.
6. Animate each still as its own clip, join them in order, and add the closing line (see Post-production).
7. Write the title, description and tags (formulas below). Check the tags have no empty entries between
   commas: a stray ",," has broken YouTube's tag field before.
Do not upload or post anything.
```

## A ready idea if I don't give one: Christmas plum cake (post 20–24 Dec)

Kerala and Goa bake rich plum cake for Christmas, and Kerala homes hang paper star lanterns. Real date, reads
in India and the US.

| # | Beat | Image (full frame) | Motion (inside the frame) |
|---|---|---|---|
| 1 | Setup, moving | Warm Kerala-style kitchen at dusk, wooden table, a paper star lantern glowing in the window; the elephant (apron) mid-step, trunk tipping a woven basket so cashews, raisins and dates tumble onto the table | Fruit rolls and settles, ears flap, slow push-in |
| 2 | Process | Close on a clay bowl of dark fruit soaking; trunk holds a wooden spoon; warm lamp light | Slow stirring, a little steam, gentle pan right |
| 3 | Playful build | Flour mid-puff around his face, eyes squeezed shut, sieve in trunk; window light catches the dust | Flour drifts down, a soft sneeze and blink, small arc |
| 4 | Emotional peak | Night. Elephant on a low stool by the window with the finished cake, a small sparrow on the sill, star lantern lit outside | He breaks off a crumb and offers it; the sparrow hops closer; lantern sways; slow push-in |
| 5 | Closing wave | Same window, fully composed: elephant, cake, sparrow, lantern | He turns to camera and gives a small warm wave with his trunk; hold |

Title: `🐘 A Little Elephant Bakes Christmas Plum Cake 🎄 (Cozy Ghibli ASMR) #elephant #christmas`

## Formulas

**Title:** `[emoji] A Little Elephant [does specific thing] [emoji] ([genre tag]) #keyword1 #keyword2`
(worked before: "🐘 A Little Elephant's Quiet Janmashtami 🪔 (Cozy ASMR) #elephant #krishna")

**Description:**
```text
[emoji] One-line emotional hook.

[1-2 sentences describing the scene/journey, present tense, warm tone]

No dialogue — just [ambient sound elements], and a little elephant's [wonder/joy/calm].

Part of HasthiPeel [Explores, if travel] — [one line on the channel's ongoing premise].

Follow for more 🐘

#HasthiPeel [#HasthiPeelExplores if travel] [+ 6-8 specific hashtags]
```

**Tags:** always `hasthipeel`, the sub-series tag if any (`hasthipeel explores`), the subject or place,
`ghibli style`, `ghibli asmr`, `cozy animation`, `baby elephant`, `slow living`, `wordless animation`, plus 3–5
tags for the episode's theme.

**Cadence:** 2–3 a week on a steady pattern. Give any new format 3–4 videos before judging it.

## Rough cut

If you can reach the `ravimildseven/video-lib` repo, use its tool (free, about a minute for 40 s):

```bash
pip install numpy pillow scipy
python tools/hasthipeel/roughcut.py episode.json roughcut.mp4   # see tools/hasthipeel/README.md, section 5
```

Start `episode.json` from `tools/hasthipeel/plum-cake.episode.json`. Per scene, give the image, seconds, one
camera move (`push_in`, `pull_back`, `pan_left`, `pan_right`, `drift_up`, `drift_down`, `arc`, `hold`), an
ambient bed (`kitchen`, `night`, `birds`, `rain`…) and optional spot effects. It writes the MP4, a review
sheet of every join and the end card, and a report with length, loudness and true peak.

Without the repo, do the same with ffmpeg: a slow `zoompan` push-in per still (zoom between 1.0 and 1.12, so
the frame never shows past the image edge), `xfade` 0.5 s between stills, and the end card on top. Either way:

- The rough cut's sound is a timing stand-in; the video model makes the real ambient sound.
- Check the end card is clear of the elephant's face and trunk in the last still. If not, move it with `--y`.

## Post-production

```bash
# join the clips in order
printf "file '%s'\n" scene1.mp4 scene2.mp4 scene3.mp4 scene4.mp4 scene5.mp4 > list.txt
ffmpeg -f concat -safe 0 -i list.txt -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac episode.mp4

# add "Follow for more 🐘" for the last 2.5 s (real font and emoji, not AI text); needs Node, Playwright, ffmpeg
node end-card.cjs episode.mp4 episode-final.mp4
```

`end-card.cjs` (save next to the clips; tested on a 1080×1920 clip, keeps the audio):

```js
#!/usr/bin/env node
// Add HasthiPeel's closing "Follow for more 🐘" line to the last seconds of a finished episode.
// The text is drawn by the browser (real font, real colour emoji), never by the AI video model.
//
//   node end-card.cjs episode.mp4 episode-final.mp4
//   node end-card.cjs episode.mp4 out.mp4 --text "Follow for more 🐘" --seconds 2.5 --y 0.78
//
// --seconds  how long before the end the line fades in (default 2.5)
// --y        vertical centre of the line as a fraction of the height (default 0.80, clear of the
//            Shorts/Reels caption and button area on the right and bottom)
// Needs: ffmpeg/ffprobe on PATH, and Playwright (`npm i playwright` or the one tools/render-html uses).
'use strict';
const { execFileSync, spawnSync } = require('child_process');
const fs = require('fs'), os = require('os'), path = require('path');

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const [inp, out] = args.filter((a, i) => !a.startsWith('--') && !(i > 0 && args[i - 1].startsWith('--')));
if (!inp || !out) { console.error('usage: node end-card.cjs in.mp4 out.mp4 [--text "Follow for more 🐘"] [--seconds 2.5] [--y 0.80]'); process.exit(2); }
const TEXT = opt('--text', 'Follow for more 🐘'), SECS = +opt('--seconds', 2.5), Y = +opt('--y', 0.8);

const probe = JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries',
  'stream=width,height:format=duration', '-of', 'json', inp]).toString());
const W = probe.streams[0].width, H = probe.streams[0].height, DUR = +probe.format.duration;
const start = Math.max(0, DUR - SECS);

let chromium;
try { ({ chromium } = require('playwright')); }
catch { ({ chromium } = require(path.join(__dirname, '../render-html/node_modules/playwright'))); }

(async () => {
  const card = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'endcard-')), 'card.png');
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H } });
  const fs_ = Math.round(W * 0.062);
  await p.setContent(`<html><body style="margin:0;background:transparent">
    <div style="position:absolute;left:0;right:0;top:${Y * 100}%;transform:translateY(-50%);text-align:center">
      <span style="display:inline-block;padding:${fs_ * 0.35}px ${fs_ * 0.8}px;border-radius:${fs_}px;
        background:rgba(255,250,240,.88);color:#3d3a36;font:700 ${fs_}px 'Nunito','Avenir Next Rounded',
        'Arial Rounded MT Bold','Avenir Next',system-ui,sans-serif;box-shadow:0 ${fs_ * 0.1}px ${fs_ * 0.4}px rgba(0,0,0,.18)">
        ${TEXT.replace(/</g, '&lt;')}</span></div></body></html>`);
  await p.screenshot({ path: card, omitBackground: true });
  await b.close();

  const r = spawnSync('ffmpeg', ['-v', 'error', '-y', '-i', inp, '-loop', '1', '-i', card, '-filter_complex',
    `[1]format=rgba,fade=in:st=${start.toFixed(3)}:d=0.45:alpha=1[c];[0][c]overlay=0:0:shortest=1:enable='gte(t,${start.toFixed(3)})'[v]`,
    '-map', '[v]', '-map', '0:a?', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p',
    '-c:a', 'copy', '-movflags', '+faststart', out], { stdio: 'inherit' });
  if (r.status) process.exit(r.status);
  console.log(`wrote ${out}: "${TEXT}" from ${start.toFixed(2)} s to the end (${DUR.toFixed(2)} s)`);
})();
```
