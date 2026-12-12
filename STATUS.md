# Status: parked Dec 12, 2026

Where the video library stands, what's waiting on the user, and the rules to keep. Read this first when picking
the work back up.

## Standing rules

- Vet before installing anything. The user decides what's adopted: a vet report is input, not a decision.
- Paid generation (vidIQ, ElevenLabs, rented GPUs) needs a price estimate and the user's yes first.
- Nothing is attached to a channel unless the user names it.
- Install from the pinned commit (`setup/install-vetted.sh`), never `curl | sh`, `npx skills add` or a plugin
  marketplace that tracks `main`.
- Never use the Clawd mascot. The stick-figure look is retired on Why People Do That. KYI is photo-first.
- Draft only: nothing is uploaded, posted or replied to. The user publishes.

## Done

| What | Where |
|---|---|
| Vet of the 32-repo Video Techniques Dashboard | [VETTING.md](VETTING.md) |
| Vet of "The 7 Best GitHub Repos for Claude" | [VETTING-7.md](VETTING-7.md) |
| anidoodle (KYI cut-paper / scrapbook) | [VETTING-anidoodle.md](VETTING-anidoodle.md) |
| make-the-film, plus the test film *First Rain* | [VETTING-make-the-film.md](VETTING-make-the-film.md), [films/first-rain/](films/first-rain/) |
| youtube-agent-skill (11 YouTube drafting skills), second check with the helpers run | [VETTING-youtube-agent-skill.md](VETTING-youtube-agent-skill.md) |
| Pinned installer, now handles skill packs | [setup/](setup/) (`install-vetted.sh`, `vetted.tsv`: 20 entries) |
| HasthiPeel episode command, Claude Duet handoff, end card, free rough cut | [tools/hasthipeel/](tools/hasthipeel/) |
| Beat finder, Manim, physics, Blender, HTML render helpers | [tools/](tools/) |

Everything is on `main` and on `claude/loving-lovelace-0814h4`.

## Waiting on the user

1. **Next build.** Suggested: a Rupee Tales insert set (a Manim ₹ growth curve, a React Three Rapier coin pour,
   cuts timed with `tools/beats/beats.py`), free. Other options:
   - HasthiPeel: one real run of the pipeline. Needs a yes for about 110 vidIQ credits of stills.
   - Why People Do That: a new look test.
   - SanatanaKatha: Lemo Opuscar shadow-puppet test.
2. **Installs.** Nothing from the vets is installed on the Mac or here. Candidates:
   - youtube-agent-skill (TRY)
   - cinematic-skill (optional)
   - make-the-film (TRY)
   - anidoodle (TRY)
3. **Channel for youtube-agent-skill.** None named yet. If used, don't create `~/.claude/youtube/voice.md` (one
   voice for all channels would override hasthipeel-content and rupee-tales).
4. **flow-mcp three-clip test** (approved Dec 12): pinned at `df7b8f4`, builds and passes its tests in the cloud.
   The run itself needs the Mac (installed Chrome, manual Google sign-in), which isn't attached to the cloud
   session. Follow [tools/flow-test/RUNBOOK.md](tools/flow-test/RUNBOOK.md). Nothing spent yet; the quote stop
   comes before any clip.
5. **Still blocked:** content-skills (vyralcontent) and instagram-agent-skill (postzen-dev), on execution-risk
   warnings. Re-vet only on the user's go.

## Belongs elsewhere

- **KYI template work** (anidoodle scrapbook, Manim maps) lives in the KYI side chat. Don't build a KYI episode
  until the user picks the first topic, and don't use the Suhana/SRK/King topic.
- **make-the-film** is not for KYI, character rigs or Cricket Rewind. Its companion colab-gpu is not vetted.

## Facts worth keeping

- **vidIQ credits:** balance was 120 on Dec 6 (refills 2027-01-04).
  - Image: up to 22 credits.
  - MiniMax H3, 8 s: 60 credits.
  - Veo 3.1 Lite, 8 s: 80 credits.
- **HasthiPeel:** check the stills, where a redo costs about 150 credits, before video, where a redo costs 2,600+.
  The rough cut is the free stop between the two.
- **Earlier HasthiPeel samples:** the code-drawn and Blender clay elephants were rejected ("not good at all"). Don't
  offer that look again.
- **Remotion licence:** free for individuals and teams of up to 3.
