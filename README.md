# video-lib

Vetted animation and video tools for Claude Code, and the small helpers that make them run.

- **[VETTING.md](VETTING.md)**: the vet of all 32 entries from the Video Techniques Dashboard (Dec 2026). It
  covers licence, network calls, install scripts, what each tool really did when run, and corrections to the
  dashboard. Start with "The short version".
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

- **[tools/dissect/](tools/dissect/)**: run dissect where huggingface.co is unreachable (no transcript, all
  other measurements).

Nothing here is a decision: the vet is input, and the user picks what gets adopted.
