# make-the-film: vet (Dec 6, 2026)

`JamesDimachkie/make-the-film` at commit `1a0c9f5ebdb0f764bab5ee059024b8811416ac34` (Dec 4, 2026). First vetted on
the VM (static review, CLEAN); re-checked here from a fresh clone.

## Verdict: TRY as a method for one-off short films (user decides)

- **Licence**: Apache-2.0.
- **Contents**: 14 files. The skill is two markdown files (SKILL.md 57 lines, TOOLING.md 37 lines), plus a
  README, examples, a CI checker (`.github/scripts/check_skill.py`) and two banner images. No package.json,
  requirements or install script.
- **Network / telemetry / install**: none. The static scan found no `curl | sh`, no lifecycle scripts, no
  analytics, no keys. The only hosts are badges, the Apache licence URL and agentskills.io in the README.
- **What it does**: a five-step way of working (find the cause-and-effect arc; test the riskiest shot;
  workprint early with sound on the same clock; look at the first and last frames, every join and the fastest
  motion; check the delivered file by measurement and by eye). It sets no look; the agent writes its own
  renderer and synthesises sound in code.
- **Not tested here**: no film was made, because no subject is picked yet. This container has Claude Code,
  ffmpeg, Python with NumPy and Chromium, so a first film can be made and checked here as well as on the Mac.

## Notes

- `npx skills add JamesDimachkie/make-the-film` installs whatever is on `main` today. Use
  `bash setup/install-vetted.sh make-the-film` for the commit read above.
- The companion `colab-gpu` (rented Google Colab GPU) is not vetted. Don't install it, and don't rent compute
  without a price and a yes.
- Not for Know Your India (fixed template look), not for character rigs (Hasthi, Ananya, B/Mika), not for
  Cricket Rewind. No channel is attached.
