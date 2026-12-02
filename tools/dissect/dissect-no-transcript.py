#!/usr/bin/env python3
"""Run dissect.py with speech transcription switched off.

dissect downloads a faster-whisper model from huggingface.co on first use and crashes (uncaught
ProxyError) when that host is unreachable: a firewalled VM, a cloud sandbox, a plane. Everything else it
measures (cuts in frames, camera moves, palette, brightness, beat grid, loudness, frame sheets) works
offline. This wrapper keeps all of that and records "no transcript" instead of crashing.

  uv run --script <dissect>/scripts/dissect.py --selftest          # once, so uv builds dissect's env
  <that env>/bin/python -I dissect-no-transcript.py <dissect>/scripts/dissect.py <video> [dissect options]
  ... dissect-no-transcript.py <dissect>/scripts/dissect.py check <render.mp4> --ref <dissection folder>

On a Mac with internet, run dissect normally; you do not need this.
"""
import importlib.util
import sys

if len(sys.argv) < 3:
    sys.exit(__doc__)
path = sys.argv.pop(1)
spec = importlib.util.spec_from_file_location("dissect", path)
mod = importlib.util.module_from_spec(spec)
sys.modules["dissect"] = mod
spec.loader.exec_module(mod)
mod.transcribe = lambda *a, **k: (None, "no transcript: transcription switched off (dissect-no-transcript.py)")
sys.argv[0] = path
mod.main()
