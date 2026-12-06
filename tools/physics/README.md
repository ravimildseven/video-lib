# Physics example (React Three Rapier)

A seekable, deterministic rigid-body scene: 36 coins pour onto a ramp. Physics is stepped at a fixed 1/60 s
inside `window.renderFrame(t)`, so `tools/render-html` can render it frame by frame and two renders come out
bit-identical. The camera framing is a test, not a finished shot.

```bash
npm install --ignore-scripts   # esbuild still works: its binary comes from @esbuild/linux-x64 / darwin-arm64
npm run build && npm run render
```

The page sets `window.__ready = false` at once and `true` when the Rapier WASM has loaded; render-html waits for
it. Use the same two lines in any page that loads asynchronously.
