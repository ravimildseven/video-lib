# video-lib

Vetted animation and video tools for Claude Code, and the small helpers that make them run.

- **[STATUS.md](STATUS.md)**: where things stand, what is waiting on a decision, and the standing rules. Start here.
- **[VETTING.md](VETTING.md)**: the vet of all 32 entries from the Video Techniques Dashboard (Dec 2026). It
  covers licence, network calls, install scripts, what each tool really did when run, and corrections to the
  dashboard. Start with "The short version".
- **[VETTING-7.md](VETTING-7.md)**: the vet of "The 7 Best GitHub Repos for Claude" (Manim, pixelfx, librosa,
  Video ShotCraft, MCP for Blender, React Three Rapier, Lemo Opuscar). All seven animate in a GPU-less container.
- **[VETTING-anidoodle.md](VETTING-anidoodle.md)**: anidoodle (32 code-drawn styles), vetted for the Know Your India
  paper-art beats. Cut-paper collage and archival scrapbook rendered offline.
- **[VETTING-make-the-film.md](VETTING-make-the-film.md)**: make-the-film, a method skill for one-off short
  films (no code, no network). Not used for any channel yet.
- **[VETTING-youtube-agent-skill.md](VETTING-youtube-agent-skill.md)**: eleven YouTube drafting and analysis
  skills (titles, hooks, chapters, retention, comments, plans). Clean, MIT, drafts only. No channel attached yet.
- **[docs/samples/](docs/samples/)**: frames from every render made during the vet.
- **[setup/](setup/)**: install a tool at the exact commit that was vetted.

  ```bash
  bash setup/install-vetted.sh --list
  bash setup/install-vetted.sh animate lemo-opuscar huashu-art-motion   # clones to ~/video-tools, links skills
  ```

- **[tools/render-html/](tools/render-html/)**: render a seekable GSAP / Three.js / canvas page to MP4 with no
  CDN access.

  ```bash
  cd tools/render-html && npm run vendor          # once: local gsap + three
  node render-html.cjs page.html out.mp4 --size 1080x1920 --fps 30
  node render-html.cjs page.html stills/ --stills 1,4.5,9
  ```

- **[tools/beats/](tools/beats/)**: beat times for cutting to music (librosa, bass band, so beats are not half a
  beat late).
- **[tools/manim/](tools/manim/)**: a vertical Manim CE example that needs no LaTeX.
- **[tools/physics/](tools/physics/)**: a deterministic React Three Rapier scene rendered through render-html.
- **[tools/blender/](tools/blender/)**: headless Blender examples, and MCP for Blender run without its GUI.
- **[tools/hasthipeel/](tools/hasthipeel/)**: the HasthiPeel episode command (paste into Claude), a worked
  example, `roughcut.py` (a free playable rough cut from the approved stills, with sound and checks, made
  before any video credits are spent) and `end-card.cjs`, which adds "Follow for more 🐘" to the last seconds
  without AI-rendered text.
- **[tools/dissect/](tools/dissect/)**: run dissect where huggingface.co is unreachable (no transcript, all
  other measurements).

Nothing here is a decision: the vet is input, and the user picks what gets adopted.
