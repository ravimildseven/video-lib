# flow-mcp small test: runbook (Dec 12, 2026)

A three-clip capability test of `Pho3niX90/flow-mcp`: does Google Flow keep one character and one place consistent
across shots, and at what cost? Not an episode. No channel, no mascot. Runs on the Mac: it drives your installed
Chrome and your signed-in Google account.

## Pinned commit and what was checked in the cloud

- **Commit:** `df7b8f4456c9ad9be15e941c8408e350fd20d43d` (Nov 27, 2026, version 0.2.0). There are no release tags.
- **Licence:** ISC.
- **Build:** `npm ci --ignore-scripts` then `npm run build` built cleanly in the cloud container. The unit tests
  passed: 103 pass, 1 skipped, 0 fail. Nothing was written to `~/.flow-mcp`.
- **Install hooks:** flow-mcp itself has none. Two dependencies do: `onnxruntime-node` 1.21.0 (fetches native
  binaries; used only for captions and Kokoro) and `protobufjs`. `--ignore-scripts` skips both, and this test
  needs neither.
- **Kokoro:** downloads only on the first `flow_narrate` take (326 MB). Never call `flow_narrate` and it never
  downloads.
- **Safety brakes, read in the code:**
  - The per-scene cap defaults to 25 credits and is checked against Flow's own quote before sending.
  - The queue stops on "unusual activity" and does not retry it.
  - Multiple accounts only start if `flow_accounts add` is used.
- **Prices, from the tool's own text:**
  - Images (Nano Banana): 0 credits.
  - Omni 1.2 Flash: 3 credits a second at 720p, a third of that at 360p. The shortest clip is 3 s, so 9 credits
    at 720p or 3 at 360p.
  - Veo 3.1 Lite: 10 credits, fixed at 8 s.
  - Flow's live quote is what counts.

## Install (Mac, once)

```bash
bash setup/install-vetted.sh flow-mcp          # clones at the pinned commit to ~/video-tools/flow-mcp
cd ~/video-tools/flow-mcp
npm ci --ignore-scripts && npm run build
npm run login                                   # opens a SEPARATE Chrome profile: you sign in to Google yourself
claude mcp add --scope user flow -- node ~/video-tools/flow-mcp/dist/index.js
```

Sign in by hand in that window and open (or create) one Flow project. Your everyday Chrome profile isn't touched.
Nobody types your password for you.

## The test

**Character line (repeat word for word in every prompt):**
> a small elderly lighthouse keeper with a round white beard, a navy knitted cap and a yellow oilskin coat, and
> his plump ginger tabby cat with a white chest

**Place line (repeat word for word):**
> a short white-and-red striped lighthouse on a grassy rocky headland above the sea, a small stone keeper's
> cottage beside it, soft painterly storybook style

| Shot | Light and action |
|---|---|
| 1 Morning | Gold early sun. The keeper climbs the last steps and lights the lamp; the cat watches from the rail |
| 2 Afternoon | Dark storm clouds gathering over the sea, wind in the grass. Keeper and cat look out from the gallery |
| 3 Dusk | Lamp lit and glowing, purple sky. The keeper sits on the gallery bench, the cat asleep beside him |

**Steps:**

1. **Session check.** Run `flow_status`: confirm sign-in, plan and credit balance, and which video models Flow
   offers today. Record the balance. Run `flow_accounts` (list only): there must be exactly one account, `main`.
2. **Images, 0 credits.** Use `flow_generate` with 3 `type: "image"` scenes, 9:16, each prompt being character
   line + place line + shot. Look at the three images side by side. Check the same keeper, the same cat, the same
   lighthouse. Redo an image only if it is clearly off-model.
3. **Quote, then STOP.** Use the Studio panel (`npm run studio`, then http://127.0.0.1:8787, Shots) for Flow's
   live estimate of the 3 clips: default model, 9:16, shortest duration, each starting on its image. Report the
   per-clip and total quote at both 360p and 720p (Omni) or for Veo 3.1 Lite if that is the default, with the
   balance. **Spend nothing until the user says go.** If any clip quotes over 25, stop and report; don't raise
   the cap.
4. **Clips, after the go.** Use `flow_generate` with 3 video scenes:
   - `first_frame` = that shot's image
   - `aspect_ratio: "9:16"`
   - the shortest duration
   - the approved resolution
   - `max_credits: 25`, `retries: 0`, `variants: 1`

   Then `flow_wait` and `flow_download`. Use no parallel images and no Agent mode.
5. **Join.** `flow_assemble` (or `ffmpeg` concat) into one 9:16 file. No narration, no music.
6. **Close Chrome.** Run `npm run flow-studio -- stop`, or close the window Flow's Chrome profile opened. While it
   is open, its debugging port (9333) is reachable by any program on the Mac.
7. **Stop rule.** On any "unusual activity" message, copy it word for word, don't retry, close Chrome and report.

## Report

- The 3 clips and the joined file.
- Quoted vs spent per clip and in total. Spent = balance before − balance after, and the balance is read again at
  the end.
- Time from step 1 to step 6.
- Consistency, frame-checked: keeper's face, beard, cap and coat; the cat's markings; the lighthouse's stripes
  and cottage, across all three shots.
- Any refusal, warning or odd behaviour, word for word.
- Commit `df7b8f4`.

Not allowed: more than 3 clips, `flow_accounts add`, `flow_narrate`, `flow_music`, raising `max_credits`,
gflow-cli.
