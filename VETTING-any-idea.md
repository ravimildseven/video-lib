# Vet: any-idea (codewithnishant-git/any-idea)

Checked Dec 29, 2026 at commit `3a93ef6b01352df15ebe8b168d2949c2434cb277` (v0.1.0, two commits, two days old).
Every text file was read before anything ran. **Result: clean. Installed for One Small Win Daily.**

| Question | Finding |
|---|---|
| Licence | MIT. Monetised use allowed. The notice must stay with copies of the skill's code; videos need no credit. |
| What the skill tells Claude to do | Keyword list, plain Level 0, one keyword per level with before/after, wait for an answer each time. Ask before any download, install, paid tool or full render. Nothing hidden (checked for invisible characters). |
| Network | One outside address: the page template loads three.js r187 from cdn.jsdelivr.net. The two scripts only talk to a local server on 127.0.0.1. |
| Installs / hooks | None. No install scripts, hooks or MCP servers. Python standard library, plus a Chrome-family browser and ffmpeg already on the machine. |
| Bundled assets | No fonts, no music. Docs pictures only, made with three.js (MIT), three-pinata (MIT), Poly Haven (CC0). |
| Shell use | `shoot.py` runs the command in `ANY_IDEA_HEAT_CMD`, only if you set it. Leave it unset. |
| Tests | 14 of 14 pass, with the cloud setup below. |

## Install (pinned)

The GitHub marketplace command tracks `main`, so install from a clone at the vetted commit:

```bash
git clone https://github.com/codewithnishant-git/any-idea any-idea-repo
git -C any-idea-repo checkout 3a93ef6b01352df15ebe8b168d2949c2434cb277
claude plugin marketplace add ./any-idea-repo
claude plugin install any-idea@any-idea
```

Start a new session (or `/reload-plugins`), then `/any-idea:any-idea`, or say "Use any-idea. My idea: ...".

## Cloud container notes

- Chrome will not start as root with its sandbox on. Run the scripts as an ordinary user
  (`runuser -u nobody`), with a `TMPDIR` and project folder that user can write to.
- Set `ANY_IDEA_BROWSER` to the real `chrome-headless-shell` file. Full Chrome loses picture height to a hidden
  toolbar, which breaks the video export.
- cdn.jsdelivr.net is blocked, so three.js comes from npm (`three@0.187.0`, MIT).
- `render.py` makes a silent video. Music is added afterwards with ffmpeg.
