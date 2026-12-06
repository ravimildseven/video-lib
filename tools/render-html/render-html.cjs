#!/usr/bin/env node
// render-html: render a seekable HTML animation page to MP4, frame by frame, with no CDN access.
//
//   node render-html.cjs <page.html> <out.mp4> [--fps 30] [--size 1920x1080] [--duration 12]
//                        [--from 0] [--hook auto|opener|renderFrame|gsap] [--block-fonts]
//                        [--stills 1,4.5,9 (PNG stills instead of a video)]
//
// Why: bang-motion starters, HyperFrames compositions and most "Claude motion" pages load GSAP / Three.js
// from cdn.jsdelivr.net, cdnjs.cloudflare.com or unpkg.com. Where those hosts are blocked the page never
// becomes ready. This script answers those requests from local npm copies in ./vendor/node_modules
// (run `npm install` in this folder once), so the page renders offline and deterministically.
//
// Seeking: the page is paused and stepped to each frame time through the first hook it exposes:
//   window.OPENER.seek(t)        bang-motion starters
//   window.renderFrame(t)        huashu-art-motion / many canvas pieces
//   gsap.globalTimeline.seek(t)  any plain GSAP page (fallback)
// Frames are JPEG screenshots piped into ffmpeg (libx264, yuv420p, +faststart). No audio is added.
'use strict';
const fs = require('fs');
const path = require('path');
const { spawn, execSync } = require('child_process');

function loadPlaywright() {
  try { return require('playwright'); } catch {}
  try { return require(path.join(execSync('npm root -g').toString().trim(), 'playwright')); } catch {}
  console.error('playwright not found: npm i -g playwright && npx playwright install chromium');
  process.exit(1);
}

const argv = process.argv.slice(2);
const VALUED = ['--fps', '--size', '--duration', '--from', '--hook', '--stills'];
const pos = [], opts = {};
for (let i = 0; i < argv.length; i++) {
  if (VALUED.includes(argv[i])) opts[argv[i]] = argv[++i];
  else if (argv[i].startsWith('--')) opts[argv[i]] = true;
  else pos.push(argv[i]);
}
const opt = (k, d) => (k in opts ? opts[k] : d);
const flag = k => opts[k] === true;
if (pos.length < 2) {
  console.error('usage: node render-html.cjs <page.html|url> <out.mp4|stills-dir> [--fps 30] [--size 1920x1080] [--duration s] [--from s] [--hook auto|opener|renderFrame|gsap] [--block-fonts] [--stills t1,t2]');
  process.exit(2);
}
const [page, out] = pos;
const FPS = +opt('--fps', 30);
const [W, H] = opt('--size', '1920x1080').split('x').map(Number);
const FROM = +opt('--from', 0);
const HOOK = opt('--hook', 'auto');
const STILLS = opt('--stills', '');
const VENDOR = path.join(__dirname, 'vendor', 'node_modules');

// Map a CDN URL to a file in the local vendor folder. Returns [file, wantedPkg, wantedVer] or null.
function vendorFile(url) {
  const u = new URL(url);
  let pkg, ver, rest;
  if (u.hostname === 'cdn.jsdelivr.net' || u.hostname === 'unpkg.com') {
    const m = u.pathname.replace(/^\/npm\//, '/').match(/^\/((?:@[^/]+\/)?[^/@]+)(?:@([^/]+))?\/(.*)$/);
    if (!m) return null; [, pkg, ver, rest] = m;
  } else if (u.hostname === 'cdnjs.cloudflare.com') {
    const m = u.pathname.match(/^\/ajax\/libs\/([^/]+)\/([^/]+)\/(.*)$/);
    if (!m) return null; [, pkg, ver, rest] = m;
    if (pkg === 'gsap') rest = 'dist/' + rest;          // cdnjs flattens gsap/dist
    if (pkg === 'three.js') { pkg = 'three'; rest = 'build/' + rest; }
  } else return null;
  const file = path.join(VENDOR, pkg, rest);
  return [file, pkg, ver];
}

(async () => {
  const { chromium } = loadPlaywright();
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  const p = await ctx.newPage();
  const warned = new Set();
  await p.route(/^https:\/\/(cdn\.jsdelivr\.net|cdnjs\.cloudflare\.com|unpkg\.com)\//, async r => {
    const hit = vendorFile(r.request().url());
    if (hit && fs.existsSync(hit[0])) {
      const local = JSON.parse(fs.readFileSync(path.join(VENDOR, hit[1], 'package.json'), 'utf8')).version;
      if (hit[2] && !hit[2].startsWith(local) && !warned.has(hit[1])) {
        warned.add(hit[1]); console.warn(`note: page wants ${hit[1]}@${hit[2]}, serving local ${local}`);
      }
      const type = hit[0].endsWith('.css') ? 'text/css' : 'application/javascript';
      return r.fulfill({ body: fs.readFileSync(hit[0]), contentType: type });
    }
    if (!warned.has(r.request().url())) { warned.add(r.request().url()); console.warn('not vendored, aborted: ' + r.request().url()); }
    return r.abort();
  });
  if (flag('--block-fonts')) await p.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  const errors = [];
  p.on('pageerror', e => errors.push(e.message));

  const url = /^https?:|^file:/.test(page) ? page : 'file://' + path.resolve(page);
  await p.goto(url, { waitUntil: 'load' });
  // a page that loads async (WASM, textures) sets window.__ready = false at once and true when it can seek
  await p.waitForFunction(() => (window.OPENER ? window.OPENER.ready !== false : true) && window.__ready !== false, null, { timeout: 30000 }).catch(() => {});
  await p.evaluate(() => document.fonts && document.fonts.ready);

  const hook = await p.evaluate(want => {
    const have = {
      opener: !!(window.OPENER && window.OPENER.seek),
      renderFrame: typeof window.renderFrame === 'function',
      gsap: !!(window.gsap && window.gsap.globalTimeline),
    };
    if (want !== 'auto') return have[want] ? want : null;
    return ['opener', 'renderFrame', 'gsap'].find(k => have[k]) || null;
  }, HOOK);
  if (!hook) { console.error(`no seek hook found (${HOOK}); page errors: ${errors.join(' | ') || 'none'}`); await browser.close(); process.exit(1); }

  const pageDur = await p.evaluate(h => h === 'opener' ? window.OPENER.DURATION
    : h === 'gsap' ? window.gsap.globalTimeline.duration() : (window.__total || null), hook);
  const DUR = +opt('--duration', pageDur || 0);
  if (!(DUR > 0) && !STILLS) { console.error('page reports no duration: pass --duration <seconds>'); await browser.close(); process.exit(1); }

  const seek = t => p.evaluate(([h, t]) => {
    if (h === 'opener') window.OPENER.seek(t);
    else if (h === 'renderFrame') return window.renderFrame(t);
    else { const g = window.gsap.globalTimeline; g.pause(); g.seek(t, false); }
  }, [hook, t]);

  if (STILLS) {
    fs.mkdirSync(out, { recursive: true });
    for (const t of STILLS.split(',').map(Number)) { await seek(t); await p.screenshot({ path: path.join(out, `t${t.toFixed(2)}.png`) }); }
    console.log(`stills -> ${out} (hook: ${hook})`);
  } else {
    const n = Math.round((DUR - FROM) * FPS);
    fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const t0 = Date.now();
    for (let i = 0; i < n; i++) {
      await seek(FROM + i / FPS);
      const buf = await p.screenshot({ type: 'jpeg', quality: 92 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (i % (FPS * 2) === 0) process.stdout.write(`\rframe ${i}/${n}`);
    }
    ff.stdin.end();
    await new Promise(r => ff.on('close', r));
    console.log(`\rwrote ${out}: ${n} frames, ${(n / FPS).toFixed(2)} s at ${FPS} fps, hook ${hook}, ${((Date.now() - t0) / n).toFixed(0)} ms/frame`);
  }
  if (errors.length) console.warn('page errors: ' + [...new Set(errors)].join(' | '));
  await browser.close();
})();
