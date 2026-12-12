# youtube-agent-skill: second check (Dec 12, 2026)

`Jakeschincariol/youtube-agent-skill` at commit `a2feb2104981a375ffd4f87ee04f4f5344ac43c6` (Sep 16, 2026), the
repo's only commit. Same author as the Replica skill. It came from @cookin.code's tools sheet ("Claude skill for
YouTube creators").

The first vet was a static review on the VM (Dec 12; record at `~/workspace/vet/youtube-agent-skill-vet-completed.md`,
verdict CLEAN WITH NOTES). It ran no behaviour or output tests and didn't record a commit. This second check was
done in the cloud container:

1. A fresh clone into its own folder.
2. The same static review.
3. The six helpers run on made-up inputs whose right answers were known beforehand.
4. The pinned install tested.

The VM clone stays do-not-execute; this check does not clear its warning.

## Verdict: TRY, for drafting and analysis (user decides)

| Check | Result |
|---|---|
| Licence | MIT (commercial use and monetised channels allowed; keep the notice) |
| Size and contents | 180 KB without `.git`. 11 `SKILL.md` files, 6 Python helpers (535 lines), `hooks.json`, a voice template, plugin manifests |
| Imports | Standard library only: `json os re sys csv statistics` |
| Network, subprocess, eval, pickle, env vars | None in any helper |
| File writes | None by the helpers. They only read the file you pass, plus `hooks.json` and the sibling `deadair.py` |
| Hidden characters, HTML comments in the skills | None |
| Install scripts, hooks, dependencies | None. The plugin manifests only describe the pack |
| Posts, publishes, logs in, API keys, cookies | None. Every skill ends with text to copy and the question "ship it, or change it?" |

Matches the VM review on every point. One thing it didn't record: all six helpers ran here.

## The helpers, run on inputs with known answers

| Helper | Test input | Result |
|---|---|---|
| `yt-edit/deadair.py` | 43 s transcript with one "um", a 2.7 s pause inside a section, two 4.2 s pauses between sections, one restarted sentence | Found all five. It counts the deliberate pauses between sections as dead air too, so read the list, don't apply it blindly |
| `yt-chapters/chapters.py` | Same transcript, three topics starting at 0:00, 0:13.9, 0:30.0 | Boundaries 0:00, 0:14, 0:30, the same on every run. The three-word labels change from run to run (ties broken at random); retitle them by hand as its docs say |
| `yt-retention/retention.py` | Retention curve losing 30% in the first 30 s, a 15% cliff at the 50% mark, a slow slide | Hook loss 30%. Cliff found, but placed at 49 (one point early) with no unit shown. The steep opening also shows up as four small "cliffs" |
| `yt-package/title.py` | An 83-character title; a title repeating its thumbnail text | Flagged the length, the mobile cut-off and the repeated words |
| `yt-script/hookscore.py` | One concrete hook, "In this video we will…", "Hey guys welcome back" | Ranked them correctly. The best still scored 41, WEAK: the scale is harsh. Its own docs say it barely separates a creator's hits from misses |
| `yt-viral/swipe.py` | 3 channels; one video at 4.8× its channel's median; one channel with only 3 videos | Found the 4.84× outlier, skipped the 3-video channel and said why |

## Points for the user's channels

1. **One global voice file.** Seven skills read `~/.claude/youtube/voice.md` and offer to write it from three of
   your videos. You run several channels with their own house styles: hasthipeel-content and rupee-tales are
   skills already, and KYI has its template. A single voice file would push one channel's voice into all of them.
   Recommendation: don't create it; tell the skill which channel and point it at that channel's skill each run.
2. **Its rules can clash with the house style.** `title.py` marks every title without a number, date or name as a
   fault. HasthiPeel's proven titles ("🐘 A Little Elephant Bakes Christmas Plum Cake 🎄 …") don't need one. The
   channel skill wins.
3. **`/yt-viral` suggests `yt-dlp --flat-playlist -J`** to collect videos. That's outside the pack, and at volume
   it can raise YouTube terms and rate-limit issues. Use a small manual list or vidIQ's outlier search (already
   connected, a sanctioned account) instead.
4. **HasthiPeel is wordless**, so `/yt-script`, `/yt-edit` and `/yt-chapters` don't apply to it. `/yt-package`,
   `/yt-seo`, `/yt-comment`, `/yt-retention` and `/yt-plan` could. Rupee Tales has narration, so all of them could.
   No channel is attached until the user names one.
5. **The marketing overstates it.** "Eleven Claude skills that run a YouTube channel": they draft and analyse; they
   don't run anything.

## Install

Install the whole pack. `chapters.py` and `retention.py` import `yt-edit/deadair.py` and `swipe.py` reads
`yt-script/hooks.json`, both by relative path, so the folders must sit side by side:

```bash
bash setup/install-vetted.sh youtube-agent-skill            # links all 11 into ~/.claude/skills/
bash setup/install-vetted.sh --uninstall youtube-agent-skill
```

`install-vetted.sh` learned packs for this (skill path `skills/*` links every skill folder). Tested here into a
scratch folder: 11 links, the sibling imports worked through the links, and uninstall removed all 11. Not installed
into this session's or the Mac's skills folder. The README's `/plugin install` route follows `main`, which this
check doesn't cover.

## Still blocked

content-skills (vyralcontent) and instagram-agent-skill (postzen-dev), from the same sheet, remain blocked on
execution-risk warnings. Not cloned or looked at here.
