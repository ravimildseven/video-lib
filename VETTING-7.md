# "The 7 Best GitHub Repos for Claude": vet (Dec 2026)

The seven repos from the screenshot, checked against the same bar as [VETTING.md](VETTING.md): licence, network
calls and telemetry, install scripts, dependencies, and what each one really does when run. Everything below
was run in this cloud container (Linux, 4 CPUs, no GPU, ffmpeg 6.1, Node 22, Playwright Chromium) unless it
says otherwise. Nothing here is adopted: this is input for the user's decision.

## The short version

| # | Repo (commit vetted) | Licence | Animates here? | Verdict |
|---|---|---|---|---|
| 1 | Lemo Opuscar `lemomo-ai/lemo-opuscar` (439b98a) | code MIT, docs CC BY-NC + permission for your own films | Yes | **USE** (already vetted in VETTING.md) |
| 2 | Manim CE `ManimCommunity/manim` 0.22.1 (637c86f) | MIT | Yes: 8.4 s 1080×1920 in ~8 s | **USE** for charts and explainer motion |
| 2b | ManimGL `3b1b/manim` (fafa083) | MIT | Yes, after adding `av` | SKIP: use Manim CE instead |
| 3 | pixelfx `patch-gg/pixelfx` 0.3.1 (5294518) | MIT, except the "Patch Pixel" font | Yes: 90-frame effect in 4.7 s | **USE** for pixel-art effects; never run its publish step |
| 4 | librosa `librosa/librosa` 1.0.1 (68fab98) | ISC | n/a (audio analysis) | **USE** for beat sync, bass band only |
| 5 | Video ShotCraft `Vincentwei1021/video-shotcraft` (4f563b9) | Apache-2.0 | Yes: 36 s 1080p promo in 1 min 50 s | **TRY**: built for software product promos |
| 6 | MCP for Blender `ahujasid/mcp-for-blender` 2.5.0 (69efd71) | GPL-3.0-or-later (MIT up to 2.3.4) | Yes, under a virtual display | **CAUTION**: telemetry on by default, paid add-ons |
| 7 | React Three Rapier `pmndrs/react-three-rapier` 2.2.0 (ae5c3fe) | MIT | Yes: 6 s physics, bit-identical re-render | **USE** for physics shots |

So yes: all seven make animation in this container, with no GPU. The surprises are below.

## What was learned that the screenshot doesn't say

1. **Blender does not need the MCP to work from Claude.** Headless Blender 4.0.2 (`apt install blender`) rendered
   a keyframed bounce in Cycles and EEVEE from a plain Python script. The MCP only adds value when you want
   Claude to drive a Blender window you are looking at, on the Mac. For renders, a bpy script is simpler and
   sends nothing anywhere.
2. **librosa's default beat tracker can be half a beat late.** On a 92 BPM test track with off-beat hi-hats, the
   tempo was right (92.3) but every beat landed on the hats. Tracking only the kick and bass (below 150 Hz) put
   beats within 20–45 ms of the true grid. `tools/beats/beats.py` does this.
3. **Manim needs LaTeX for any number on an axis**, by default. Without LaTeX, set
   `label_constructor: Text` (see `tools/manim/compound_growth.py`). Equations still need a TeX install.
4. **React Three Rapier can be made frame-exact.** Pause the physics, step it at a fixed 1/60 s inside
   `window.renderFrame(t)`, and two renders came out bit-identical (PSNR infinite). See `tools/physics/`.
5. **ShotCraft is for promoting a web app**, not a general animation library. Its 124 "shot cards" are still a
   useful motion vocabulary. Its SKILL.md is in Chinese.

## Per repo

### 1. Lemo Opuscar

Already vetted: see VETTING.md. Pinned in `setup/vetted.tsv`. Its setup.sh force-updates to `main` unless
`LEMO_OPUSCAR_HOME` points at a pinned clone.

### 2. Manim (Community Edition) and ManimGL

- **Manim CE 0.22.1** (MIT). `pip install manim` builds `manimpango`, which needs Pango and Cairo headers
  (`libpango1.0-dev libcairo2-dev pkg-config` here; `brew install pango cairo pkg-config` on a Mac).
- Rendered `tools/manim/compound_growth.py`: "₹1,000 at 12% a year", a growing curve, a live counter, a closing
  line. 1080×1920 at 30 fps, 8.4 s, rendered in about 8 s. The ₹ glyph rendered correctly.
- `MathTex`, `Tex` and default axis numbers call `latex`. LaTeX is not installed here; on a Mac, BasicTeX or
  MacTeX gives it.
- No network calls at render time, no telemetry found.
- **ManimGL** (3b1b, MIT): the original. Renders headless with `-w`, but its package metadata misses `av`
  (install it by hand), its docs are thinner, and it changes without releases. Manim CE covers the same need.

Sample: `docs/samples/manim-compound.jpg`.

### 3. pixelfx

- MIT, Node only, no runtime dependencies to speak of. 244 pixel-art effects (fire, weather, magic, melee,
  impacts), plus an "act" mode that plays a full attack with wind-up, hit-flash, hit-stop and recovery.
- Campfire: 90 frames to MP4 in 4.7 s. `act.mjs melee/sword-slash --mp4`: 113 frames. `--sheet` writes a
  transparent sprite sheet and JSON, so effects can be put over other footage.
- The quality is high and consistent.
- NOTICE: parts are adapted from Sprite Fusion and Hollow Crown (both MIT, credited). The **"Patch Pixel" font is
  not MIT**: don't ship it.
- The skill's last step offers to publish the effect on patch.gg, by installing their `pch` CLI (from npm or by
  `curl patch.gg/install.sh | sh`). It asks first, but publishing makes the effect public. Answer no.

Samples: `docs/samples/pixelfx-campfire.jpg`, `docs/samples/pixelfx-sword-slash.jpg`.

### 4. librosa

- ISC licence. A library, not an animation tool: it finds tempo, beats, onsets and loud moments, so cuts and
  motion can land on the music.
- Tested on synthetic tracks of known tempo: 92 BPM read as 92.3, 128 as 129.2. Real track (the what-if rewind
  music): 110 BPM.
- Default `beat_track` (full band) followed the off-beat hats: beats half a beat late. It also drops leading
  beats unless `trim=False`. Fix in `tools/beats/beats.py`.
- Clips under ~15 s give nonsense tempos (an 8 s clip read 244.6 BPM).
- No network, no telemetry.

### 5. Video ShotCraft

- Apache-2.0. Repo is ~100 MB (demo videos, audio, gallery).
- A Remotion skill for **product promos built from a real web app**: capture the app's pages, then animate them
  with a library of 124 shot cards (3D card tilts, focus pulls, typed searches, panel flips). Ships one complete
  template ("Ink Press", 36 s).
- Rendered the template here: `npm ci --ignore-scripts`, then Remotion 4.0.484 with the local Chromium. 1085
  frames at 1920×1080 in 1 min 50 s. It uses system fonts, so the Google Fonts problem from VETTING.md did not
  come up.
- Network: `assets/scripts/sfx-source.py` searches freesound.org and only accepts CC0 or CC-BY clips (no
  non-commercial ones). `publish/upload_post.py` posts to social accounts through the Upload-Post API, with an
  API key, and the skill says to run it only when asked and after a dry run. Don't give it a key.
- Music: Mixkit tracks (free licence, commercial use allowed); one, `bgm-tech-house.mp3`, is marked "verify
  before commercial use" by the repo itself.
- The README carries a sponsor referral (apinebula.ai with a promo code). Not used by the code.
- Fit: weak for story and explainer channels as a whole. The shot cards can be lifted one at a time.

Sample: `docs/samples/shotcraft-promo.jpg`.

### 6. MCP for Blender (formerly blender-mcp)

- **Licence changed**: GPL-3.0-or-later from 2.4.0, MIT up to 2.3.4. Using it to make videos is fine; the GPL
  only matters if you distribute modified copies of it.
- **Install**: the README's one-liner is `curl -LsSf https://www.mcp-for-blender.com/install.sh | sh`. The repo's
  own install.sh installs uv (another `curl | sh`, from astral.sh) and then runs setup, but the script served
  from the website may differ from the one in the repo. Install from a pinned clone instead:
  `uv run --frozen mcp-for-blender` from the clone.
- **Telemetry, on by default**: an anonymous usage record per tool call (install ID, session, tool name,
  success, duration, versions, OS). Content (prompts, code, screenshots, scene data) is opt-in only. Turn all of
  it off with `DISABLE_TELEMETRY=true` (also `BLENDER_MCP_DISABLE_TELEMETRY`, `MCP_DISABLE_TELEMETRY`). The
  server also has a `disable_telemetry` tool.
- **Update check**: the add-on checks raw.githubusercontent.com for a newer `addon.py` when Blender's window opens
  (installing needs a click). Turn it off with `BLENDERMCP_NO_UPDATE_CHECK=1`.
- **Paid tools**: `generate_3d`, `generate_image`, `generate_video`, `generate_gaussian_world` and some asset
  searches go to paid services (Tripo, Meshy, fal, WorldLabs, Sketchfab, Hunyuan…), each with its own key. Poly
  Haven assets are free. There is a "premium" upsell in the code. Under the standing rule, any paid generation
  needs an estimate and the user's yes first.
- `execute_blender_code` runs any Python inside Blender: expected for this tool, but it means full access to the
  machine Blender runs on.
- **Tested**: the add-on refuses `blender -b`, so it ran under `xvfb-run`. Driven over its socket (port 9876):
  `get_scene_info` worked, and `execute_code` built and rendered a 36-frame EEVEE spinning coin with extruded
  "RUPEE TALES" text in 38.6 s. The MCP server from the pinned clone started and listed 12 tools.
- Blender itself: Cycles on CPU ran about 3.3 s per frame at 540×960 with 32 samples. Ubuntu's build has no
  denoiser. Use the "Standard" view transform for flat brand colours.

Samples: `docs/samples/blender-cycles-bounce.jpg`, `docs/samples/blender-mcp-coin.jpg`. Helpers:
`tools/blender/`.

### 7. React Three Rapier

- MIT, from pmndrs (the react-three-fiber team). Rapier physics (WASM) for React Three Fiber scenes. Last commit
  November 2025, about a year ago: stable rather than abandoned.
- Installed with `--ignore-scripts` (its only install script, `preconstruct dev`, is for its own repo).
- Built a 36-coin pour onto a ramp, bundled with esbuild, and rendered 180 frames at 1080×1920 through
  `tools/render-html` in 34 s (WebGL in software, 186 ms per frame). A second render was bit-identical.
- Needed one change to `tools/render-html`: it now waits for `window.__ready` so pages that load WASM or textures
  are not captured early.

Sample: `docs/samples/r3r-physics-coins.jpg`. Example: `tools/physics/`.

## On the Mac

Nothing here is Linux-only. Manim needs `brew install pango cairo pkg-config ffmpeg` (and a TeX for equations).
Blender MCP is designed for the Mac with Blender's window open; set the two environment variables above in the
MCP client config. Remotion, pixelfx and React Three Rapier run the same on both. Blender renders on Apple
Silicon will be much faster than the CPU numbers above.

## Channel fit (suggestions only)

- **Rupee Tales**: Manim for growth curves and compounding; React Three Rapier for coin pours; librosa beats for
  cut timing. Blender for a 3D coin or logo sting.
- **Know Your India**: photo-first, so mainly librosa for timing; Manim for a map or number reveal.
- **HasthiPeel / SanatanaKatha**: pixelfx effects only if a pixel-art look is wanted; Lemo Opuscar for the shadow
  puppet look.
- **Why People Do That**: Manim for simple diagrams, now that the stick-figure look is retired.

## Not done

- No paid generation was run (Blender MCP's generators, ShotCraft's publish step, pixelfx's patch.gg publish).
- Devanagari text was not tested in Manim or Blender.
- The MCP server was only listed, not connected to a Claude client.
