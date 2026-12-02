# Video techniques library: Claude's vet

Vetted 2 Dec 2026, from the Dec 1 list of 32 entries. Every repo was cloned and read, scanned for network
calls, keys, telemetry and remote install steps, and **where it could run, its smallest real example was
rendered and the output looked at**. Each repo is pinned to the exact commit that was read
(`setup/vetted.tsv`). This is input for the user's decision, not a decision.

## Where this ran (read this before the verdicts)

This was **not the Mac and not the old VM**. It ran in a Linux cloud container with Chromium + Playwright 1.63,
ffmpeg 6.1, Node 22, uv, bun and 4 CPUs, **no GPU**. Blocked hosts: cdn.jsdelivr.net, youtube.com,
huggingface.co, astral.sh. Added with apt for the tests: `libegl1`, `libgles2`, `espeak-ng`.

So:
- **"Ran here"** means it really rendered on a CPU-only Linux box. The Mac has more (Metal GPU, Apple Vision OCR,
  system fonts incl. CJK), so these runs should be at least as good there. But **nothing was run on the Mac**:
  every Mac verdict is reasoned from these runs.
- The old VM verdicts are **not** repeated here. Where this run contradicts them, it says so.

## The short version

| Use it for | Tool | Verdict | Proof |
|---|---|---|---|
| Heritage stories in a period art style (SanatanaKatha) | **lemo-opuscar** (99 styles: shadow puppet, ink wash, ukiyo-e, gilded manuscript, papercut, stained glass, watercolour …) | **USE** | full 54 s shadow-puppet film rendered here |
| Painted-era reels, art-history looks | **huashu-art-motion** | **USE** | 4 stills of its film rendered here, high quality |
| Paper-art / riso / math explainers with sound (Know Your India, Rupee Tales) | **animate** | **USE** (as a tool, not as the pipeline) | 2 full 1080×1920 demos with score, own checks PASS |
| Measuring a reference video | **dissect** | **USE, with caveats** | cut detection frame-exact, but `check` score unreliable on morphs |
| Matching motion from a web/UI reference | **reanimate** | **USE** | recovered exact delay/duration/easing of a test animation |
| Stat cards, maps, kinetic type | **HyperFrames** | **USE, telemetry off** | 10 s example rendered in 19 s |
| The character-rig problem | **what-if-animation**'s `rig.tsx` | **BORROW the rig** (MIT, Remotion-native) | code read; render blocked here by font fetch only |
| Documentary photo-wall films | cinematic-skill | optional | 25 s template rendered in 48 s |
| Face-to-camera effects | claude-video-effects | optional (PolyForm Shield) | 2 effects rendered |
| GSAP explainer starters | bang-motion | optional, now unblocked | rendered to MP4 with local GSAP |
| Ink-wash / painted stills, draw-on GIFs | claude-drawing-skill | optional | 2 examples rendered |

Sample frames from every render are in [`docs/samples/`](docs/samples/).

## Corrections to the dashboard

1. **lemo-opuscar is not plain MIT.** Code is MIT; every Markdown doc and image prompt is **CC BY-NC 4.0**, with
   an extra written permission to read, follow and adapt the docs **to make your own films, commercial films
   included**. "Films you make with the library are yours, commercial films included, and need no credit."
   Not licensed: Clawd, six demo narration tracks, third-party marks. For making videos it's fine; for
   redistributing the docs it's not.
2. **claude-video-effects** is **PolyForm Shield 1.0.0** since 28 Nov (dashboard: "not stated"). Use in your
   own and paid client videos is allowed; building a competing product or pack is not.
3. **HyperFrames sends telemetry by default** (PostHog, an anonymous machine UUID; `cli/src/telemetry`). Turn it
   off: `export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1` or `npx hyperframes telemetry disable`.
   `hyperframes init` also installs AI skills into your agent folders unless `--skip-skills`.
4. **dissect's "iterate until 80+" gate is not trustworthy on morph/wipe transitions.** On an animate riso clip
   (two scenes joined by a shape morph), `dissect check` scored **the identical file 45/100** against its own
   dissection, and **a different video 57/100**. On a plain hard-cut clip it behaved (cuts matched to the frame,
   identical file 86/100). Before trusting a score, check the reference against itself.
5. **bang-motion is unblocked.** With GSAP served locally (`tools/render-html`), its starter becomes ready and
   renders a full 18 s MP4 in 32 s. The Dec 1 FAILED-ATTEMPT was only the CDN.
6. **huashu-art-motion's render path does not need cv2.** It is Python + Playwright (the Playwright version must
   match the installed browser). It rendered here in seconds. Licence is **MIT** (dashboard: "not stated").
7. **vox-director costs more than the borrowed estimate.** Its own docs (prices of 30 Jul 2026): B-roll about
   **$0.16/s**, host clips about **$0.36/s**, images $0.08–0.12 each. A 60 s B-roll film is about **$10–15
   before retries**, not $3–8. Licence is **MIT** (dashboard: "not stated").
8. **Hallmark and Replica are not animation tools.** Hallmark designs web landing pages; Replica clones apps.
   Drop them from the video library.
9. **No licence at all** on MengTo/sketchbook and princejain756/Higgsfield-Open: all rights reserved. Study,
   don't copy.
10. Licences the dashboard left blank: vox-explainer-skill **MIT**, hairline **MIT**, huashu **MIT**,
    vox-director **MIT**, stickman-video-director **MIT**, claude-drawing-skill **MIT**.
11. All "URL to confirm" repos exist at the printed owner/repo. **make-an-anime was not found**
    (`makevoid/make-an-anime`, `makeananime` and `make-anime` don't exist); the full link is needed.

## Per-repo results

Format: what it really is · licence · network/installs · what ran here · verdict.

### Useful grid

**1. cth9191/animate** @ `7e5eb56` · MIT
- One `<canvas>` per piece, drawn and scored in code, exported with Playwright + ffmpeg. Seven styles + "match
  my references".
- Network: none in `kit/` or `tools/` (only example URLs). Voice-over timing uses faster-whisper (downloads a
  model from huggingface.co once); the voice itself comes from the ElevenLabs connector or your recording.
- Ran here: built and exported the **cut-paper** demo (8 s, 1080×1920, 192 frames + music + SFX stems) in
  **29 s**, and **riso** (6 s) in **40 s**. `review.mjs`: story arc, text, dead beats PASS; −14.5 LUFS. The
  frames look finished (`docs/samples/animate-*.jpg`). The score is a code synth, fine as a bed, not music.
- Verdict: **USE as a tool** for paper-art/riso/math pieces. The Dec 1 Mac verdict stands: it doesn't solve the
  character rig, so it isn't the whole pipeline.

**2. NiazMorshed2007/reanimate** @ `3f7a55a` · MIT
- Records a reference (page, video, gif, Lottie), dumps its animations, keyframes and per-frame tracks, then the
  agent rebuilds and compares.
- Installs: needs **bun**; pins `playwright 1.64.1`, which downloads its own Chromium (~250 MB) unless the
  version matches one you have; `ffmpeg-static` downloads an ffmpeg binary from GitHub on install. The `site/`
  folder (its website) has a Cloudflare deploy token reference; the skill doesn't.
- Ran here (Playwright pinned to the local 1.63 to reuse the browser): captured a test CSS animation in 5 s. It
  recovered **delay 300 ms, duration 1200 ms, `cubic-bezier(0.22, 1, 0.36, 1)`, the from/to transforms**,
  exactly. 78 frames + webm. The rebuild loop is agent-driven and wasn't run.
- Verdict: **USE** for matching UI/web motion. The Dec 1 shim question is answered: it runs headless here.

**3. 0xpratzyy/dissect** @ `66993ef` · MIT · URL confirmed
- Video → measured blueprint (shots in frames, camera, palette, brightness, beat grid, loudness, sheets,
  timeline.json) + `check` scoring.
- Network: `yt-dlp` runs as `uvx yt-dlp@latest`, so **unpinned, fetched fresh every run**; faster-whisper model
  from huggingface.co; `doctor.py` *suggests* `curl | sh` installers for uv/deno (prints, doesn't run). First
  run installs numpy, opencv, librosa, faster-whisper, parselmouth… (the ~600 MB is plausible).
- Ran here on local files (no URL downloads; whisper stubbed because huggingface.co is blocked: unguarded,
  **it crashes instead of skipping the transcript**, see `tools/dissect/`):
  - synthetic 3-shot clip: hard cuts found at **frames 48 and 96, exact**. `check` against itself: **86/100**
    (loudness is an absolute −16 LUFS target, not "match the reference"; motion 0.58 on an identical file).
  - animate riso clip (scene → shape morph → scene): the morph became a 0.58 s "shot" between two "cuts".
    `check` of the same file: **45/100, 0 of 2 cuts matched**. An unrelated clip scored **57**.
  - No OCR here (Apple Vision on the Mac, or tesseract).
- Verdict: **USE for measuring**; don't treat the 80+ score as the gate for morph-heavy styles. Run
  `dissect check <reference> --ref <its own dissection>` first: if that isn't ~90+, the score can't judge that
  kind of film.

**4. JohnHeibel/ClaudeAnimationBase** @ `0ac8bf2` · MIT (but **Clawd is Anthropic's**, no licence for it)
- p5.js + p5.brush character kit, puppeteer-core render.
- Ran here: a 4-frame sheet rendered, at **21–53 s per frame** in software WebGL. Its 11 s demo would take
  ~1.5 h on this box; a Mac GPU will be far faster.
- Verdict: **reference only** (`ANIMATION_GUIDE.md`). The mascot can't be published, as already noted.

**5. Moh4696/cinematic-skill** @ `bf43556` · MIT · URL confirmed
- Narrated documentary films drawn in Skia (Python): one continuous camera over a designed world, stamps,
  counters, photos from Wikimedia Commons with their licences.
- Installs: the README's `curl … install.sh | bash` clones **main** (unpinned) and symlinks the skill into
  **every** agent folder it finds (Claude, Codex, Cursor, Gemini, OpenCode). The script itself is benign. Use
  the pinned installer instead. Python: skia-python (needs `libEGL` on Linux), numpy, pillow, scipy.
- Network: `fetch_commons.py` (Wikimedia), `make_map.py` (map data from cdn.jsdelivr.net).
- Ran here: the starter explainer "From Cherry to Cup" with an espeak scratch voice: **25 s at 720p in 48 s**
  (3 workers). Bug: when a worker fails (here, a skipped asset-prep step) the render **hangs forever at 0% CPU**
  instead of exiting. `--audio` is relative to the project folder.
- Verdict: **optional**, for photo-led documentary pieces. Overlaps Know Your India's photo-first format; try
  it on one real subject before adopting.

**6. heygen-com/hyperframes** @ `d1b98a9` (CLI 0.10.7) · Apache-2.0
- HTML compositions + GSAP, rendered by its own producer.
- Network/telemetry: **telemetry on by default** (see corrections). Many integrations take paid keys (HeyGen,
  ElevenLabs, Gemini); none are needed to render.
- Ran here (telemetry off): `init --example warm-grain`, render **10 s in 19 s**. Its templates load GSAP from
  cdn.jsdelivr.net, which is blocked here, yet the render animated, so the Dec 1 "vendor GSAP" quirk did **not**
  reproduce on 0.10.7. Forcing `--resolution portrait` on a landscape example doesn't re-lay it out (elements
  sit off the edge).
- Verdict: **USE, with telemetry off**.

**7. lemomo-ai/lemo-opuscar** @ `439b98a` · code MIT, docs CC BY-NC 4.0 + permission for your own films (see corrections)
- 99 film styles, each a STYLE.md + a demo film in code (WebGL/canvas), on a shared toolkit (render, TTS, music,
  SFX, subtitles, contact sheets).
- Network: demo fonts are fetched from fonts.gstatic.com / a **pinned** google/fonts commit; `tools/fetch.sh`
  downloads optional asset packs from its GitHub release **with sha256 checks** (Kokoro voice 354 MB; sample
  instruments up to 1.4 GB). Optional Doubao TTS key. **The skill's `setup.sh` force-updates its own clone to
  main on every run** (`fetch` + `reset --hard`). Point `LEMO_OPUSCAR_HOME` at the pinned clone; the installer
  says how.
- Ran here: shadow-puppet still at **0.7 s/frame** (software WebGL), then the **full 54 s film, 1,306 frames, in
  8.5 min** with 3 workers. Quirk: `--size` below the demo's native size **crops** rather than scales.
- Verdict: **USE**, the strongest find for SanatanaKatha. The shadow-puppet style is close to Indian leather
  puppetry (Tholu Bommalata); ink-wash, gilded illumination, papercut and stained glass also fit.

**8. Vibha-Ramprakash/claude-video-effects** @ `8db3d94` · **PolyForm Shield 1.0.0**
- 51 effects for face-to-camera clips (Python: OpenCV, MediaPipe, Pillow); bundled YuNet (MIT) and MediaPipe
  selfie segmenter (Apache-2.0).
- Network: none at render. Captions use mlx-whisper on a Mac, faster-whisper elsewhere (model download).
  README upsells the paid Hop Studio.
- Ran here: `setup.sh` READY in 3.5 min (needs `libGLESv2` on Linux). `reject-stamp` and `backdrop-word` on an
  8 s clip, **~16 s each**. MediaPipe prints a harmless error at exit. **Face effects untested**: no
  face-to-camera footage was available.
- Verdict: **optional**, only for face-to-camera channels.

**9. Nutlope/hallmark** @ `04977e1` · MIT · **web landing-page design skill**, not video. Drop it.

**10. Jakeschincariol/replica-skill** @ `77c9436` · MIT · **app-cloning skills**, not video. Drop it.

**11. MengTo/sketchbook** @ `c1e4778` · **no licence** · a single static page-flip website (watercolour
Singapore), built on matthewyuart/personalportfolio. Study the page-curl idea; don't copy code.

**12. acamposuribe/p5.brush** @ `df7e4a4` · MIT · a drawing library; no network at runtime (the token is in its
publish workflow). Keep as a library.

**13. FujiwaraChoki/supoclip** @ `8474cd4` · SupoClip Noncommercial Source License 1.1
- The licence lets an **individual creator** self-host a **single-user** instance and monetise output on channels
  they personally own and publish "under their own name or persona". **Whether a brand channel (Know Your India,
  Rupee Tales) counts is unclear: ask support@supoclip.com before relying on it.** Companies, agencies and
  client work need permission.
- The frontend has **PostHog** (it sends the signed-in user's email as a person property), but it stays off
  unless a `NEXT_PUBLIC_POSTHOG_KEY` is built in, so a self-hosted instance sends nothing by default. Keys:
  AssemblyAI or Soniox, an LLM key, Apify, YouTube Data, Giphy. Dockerfiles run `curl | sh` for
  deno/uv at image build.
- Not run (Docker stack + paid keys). Verdict: **hold** until the licence question is answered.

**14. Motion-video playbook sources**
- **edenfunf/reelmimic** @ `0c3bfa1` · MIT: "show it a video, get a new one in that style", built on the
  HyperFrames producer (it switches HyperFrames telemetry off itself). Runs on your Claude/Codex plan; 1–3.5 h
  per 30–60 s video by its own README; mostly tested on Windows. Overlaps dissect + animate.
- **jakubantalik/thinking-orbs** @ `de85557` · MIT: canvas loading-indicator UI. Not video.
- **mikenevermiss/motionpromptgallery** @ `19ba3f6` · MIT: a static gallery site of motion prompts. Reference
  only.

**15. make-an-anime**: **not found**; need the full link. Not vetted.

### Parked

**16. ersinkoc/AI-Video-Factory** @ `4460b0f` · MIT: not re-vetted (parked). Scan only: fal.ai, ElevenLabs,
Gemini, Anthropic keys; its skill installer pins `skills@1.9.0` and a commit.

**17. Open Generative AI**: no repo identified; not vetted.

### Declined (re-checked only for the reasons on record)

- **18. JuneYaooo/rea-video** @ `966fe40` · Apache-2.0: confirmed, `references/chatcut.md` tells the agent to
  install ChatCut via `curl … install.sh?source=rea_video | sh`. Declined stands.
- **19. CK42BB/vox-explainer-skill** @ `7003225` · MIT · Atlas Cloud key only. Declined stands.
- **20. feitangyuan/onetake** @ `4e024be`: confirmed "free for noncommercial use only" (PolyForm
  Noncommercial). Declined.
- **21. debpalash/VoiceStudio** @ `a28e421`: AGPL-3.0-only confirmed. The per-model licences weren't re-counted.
- **22. princejain756/Higgsfield-Open** @ `c847937`: **no licence file**; a Next.js front-end to the paid
  Higgsfield API. Declined.
- **23. pyang5166/gbro-collage-broll** @ `a1a4ee2` · MIT · generates pieces with the Gemini API. Declined stands.
- **24. bangtutorial/bang-motion** @ `c1aa65e` · MIT: now **renders** (see corrections). Starters are
  Indonesian placeholder templates ("GANTI" = replace). Still duplicates the in-house stack: optional.
- **25. alchaincyf/huashu-art-motion** @ `9febcec` · MIT
  - Python + Playwright render of a canvas film engine. Optional Volcengine TTS token.
  - Ran here: 4 stills of its default film (Egyptian wall painting, Art Nouveau poster, flat vector) in **~9 s**.
    High quality.
  - Some bundled clips are named after real channels (3b1b, Kurzgesagt, Vox) as style studies. Don't publish
    look-alikes.
  - Verdict: moved up to **USE** for painted/heritage looks.
- **26. cloveric/claude-drawing-skill** @ `6af36dc` · MIT
  - numpy + Pillow only; no network.
  - Ran here: `moon_river` ink wash in 9 s, `morph_water_cycle` in 1.8 s. Titles need a CJK font (boxes on
    Linux; the Mac has them).
  - It makes stills and draw-on GIFs, not video. Optional.
- **27. lucasmarkes/hairline** @ `034f4bf` · MIT: an npm UI library (`@lucasmarkes/hairline`) of 33 isometric
  line figures that follow the pointer. Its helper npm-installs playwright-core at run time. Not video.
  Declined stands.

### Pending

**28. Alisa0808/vox-director** @ `6a85a7c` · MIT · Atlas Cloud only (nano-banana-2 posters, gemini-omni-flash
motion, xai/tts-v1, minimax/music-2.6). About **$10–15 per 60 s film** by its own prices (see corrections). Not
run: paid. AI posters still cut against Know Your India's photo-first rule.

**29. kelano86/what-if-animation** @ `8092fb5` · MIT · URL confirmed
- Remotion 4.0.530 + SVG drawn in code; ElevenLabs voice and SFX (README: the sample episode used 152 credits).
- The render failed here **only** because headless Chrome loads Google Fonts during the render and this sandbox
  can't reach them; it should render on the Mac.
- **Why it matters:** `studio/src/engine/rig.tsx` (480 lines) is a single code rig. It has limb-angle poses,
  keyframed `poseAt`, expressions with blinks, a yaw turn that narrows the body, and reach-to-target. It's
  **Remotion-native and MIT**, the most direct answer seen to the Appendix B character-rig problem.
- The stick-figure look itself is retired on WPD.
- Verdict: **borrow the rig**, not the skill.

**30. kaomei/stickman-video-director** @ `9a9d8c4` · MIT · a **1.7 GB** repo (373 MB assets, 556 MB skills)
- Bundles third-party art and music: OpenGameArt, Kenney, incompetech (CC BY), freesound. Each item keeps its
  own licence.
- Optional Gemini adapter, gated behind an explicit `--allow-network`.
- One style is labelled "Studio Ghibli" (a trademark name on an imitation style).
- Not run. Not for WPD.

**31. nilbuild/stick-scene** @ `ca84311` · MIT · web-widget stick figures
- The runtime loads Balsamiq Sans from Google Fonts. Google Analytics is only on its landing page (`site/`), not
  in the skill.
- Not run. A web widget, not video.

**32. 3D stack**: no repos given; not vetted.

## What this repo adds (built from the vet)

- `setup/install-vetted.sh` + `setup/vetted.tsv`: install any USE/optional tool **at the commit that was
  vetted**, link its skill into `~/.claude/skills`, no remote scripts. Replaces `curl | sh` and
  `npx skills add` (both take today's main).
- `tools/render-html/`: render any seekable GSAP / Three.js / canvas page (bang-motion starters, huashu,
  hand-built pieces) to MP4 with the CDN libraries served from local npm copies. That's the generalised
  "vendor GSAP locally" fix.
- `tools/dissect/dissect-no-transcript.py`: run dissect where huggingface.co is unreachable (firewalled VM,
  sandbox); everything but the transcript still works.

## Not done, and why

- Nothing was run on the Mac. Mac verdicts are reasoned from these Linux runs.
- No paid service was called (vox-director, SupoClip, ElevenLabs, Atlas Cloud, fal.ai). No estimate was
  approved for any.
- Face-to-camera effects and the URL/YouTube download paths (dissect, ReelMimic) weren't tested: no footage, and
  YouTube is blocked here.
- what-if, stickman-video-director, stick-scene, SupoClip, ReelMimic and the parked/declined repos were not
  rendered.
- make-an-anime, Open Generative AI and the 3D stack have no repo to vet.
