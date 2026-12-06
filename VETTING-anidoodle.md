# anidoodle: vet (Dec 6, 2026)

`alexgreensh/anidoodle` at commit `4ae27d2c281fcfd01bce87ab13dc5ad4df81a795` (Nov 5, 2026). Vetted because the
Know Your India template notes (Dec 5) asked for its cut-paper collage style to be vetted before any other new
repo. Run in this cloud container (Linux, 4 CPUs, no GPU, Node 22, Playwright 1.63 Chromium). This is input for
the user's decision: nothing was installed into the library or linked as a skill.

## Verdict: TRY, for KYI paper-art beats (user decides)

| Check | Result |
|---|---|
| Licence | Apache-2.0 (code). One bundled image: van Gogh's *Almond Blossom*, public domain. |
| Telemetry | None found. PRIVACY.md: "collects nothing"; the code scan agrees (no analytics libraries or hosts). |
| Install scripts | No `curl \| sh`, no lifecycle scripts of its own. Installed with `npm ci --ignore-scripts`. |
| Dependencies | esbuild 0.25.12, three 0.170.0, playwright-core 1.63.0 (pinned). Optional: Remotion 4.0.522 + React (Remotion's licence is free for individuals and teams of up to 3). |
| Network at render time | None. All renders below ran offline from the pinned copy. |
| Network, opt-in only | Narration via ElevenLabs, OpenAI or Gemini (your own key, paid); the sound pack download from raw.githubusercontent.com (VCSL, CC0) and OpenAIR room recordings (CC BY 4.0: credit "OpenAIR, Audio Lab, University of York" if used); Figma import for brand films (your token). The skill says to ask before any score work and never download unasked. |
| Claims vs reality | 32 styles: confirmed (generated style index). "Draws itself mark by mark": confirmed. "Deterministic": confirmed, every still is drawn twice and its hash compared ("reproducible"). |
| Speed here | Stills: under 1 s. The 16 s cut-paper draw film (1080×1080, 480 frames): 24 s. |
| Plugin install | Its `.claude-plugin` marketplace entry would fetch `main`. Use the pinned clone instead (`setup/install-vetted.sh anidoodle`). |

## What rendered

- **Cut-paper collage (`fox`)**: torn paper strips with white fibrous edges, soft shadows between layers, a fox
  built from cut pieces. The draw film lays the sky, hills, trees and then the fox one piece at a time.
  `docs/samples/anidoodle-cut-paper-fox.jpg`, `docs/samples/anidoodle-cut-paper-draw-sequence.jpg`.
- **Archival scrapbook (`scrapbook`)**: an evidence board that assembles: taped cards, an engraving drawn in,
  a clothespin on twine, typewriter figure labels, a ransom-note cut-letter title, a red **SPECIMEN** rubber stamp
  and a red-pen bar chart. `docs/samples/anidoodle-scrapbook.jpg`.
- **Toy-theatre paper collage (`paperCraft`)**: patterned-paper stage, painted cut-outs, curtains.
  `docs/samples/anidoodle-papercraft.jpg`.

## For the KYI template

- **Scrapbook is the closer match**, more than cut-paper. The KYI "decoded" devices are a document card, a
  TOP SECRET stamp, a 2×2 photo grid and negation bars; scrapbook already has taped cards, a rubber stamp
  landing, red-pen marks and a chart that draws on. Cut-paper suits scene-setting beats (a city, a landscape).
- **Photos**: KYI is photo-first. anidoodle embeds images you bring "by hash", so real photos can sit on its
  cards. Not tested yet.
- **Type**: it has its own type treatments (ransom letters, typewriter). The template's locked condensed face
  has to override them, which means editing the film source.
- **Devanagari** was not tested. Nothing in the engine mentions it.
- **Not run**: narration (paid keys), the sound pack download, the 3D engine, launch films.
- One minor network reference: `tools/listen.mjs` (a page for listening to a score) loads a Google font. It
  isn't used when rendering.

## Corrections to the Dec 5 notes

- "manim — not re-checked": both Manim Community Edition and 3b1b's ManimGL were vetted and rendered on Dec 6
  (see VETTING-7.md). Community Edition is the one to use.
- anidoodle's cut-paper collage style is named `fox` in the code, not "cut-paper".
