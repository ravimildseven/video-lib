#!/usr/bin/env node
// Add HasthiPeel's closing "Follow for more 🐘" line to the last seconds of a finished episode.
// The text is drawn by the browser (real font, real colour emoji), never by the AI video model.
//
//   node end-card.cjs episode.mp4 episode-final.mp4
//   node end-card.cjs episode.mp4 out.mp4 --text "Follow for more 🐘" --seconds 2.5 --y 0.78
//
// --seconds  how long before the end the line fades in (default 2.5)
// --y        vertical centre of the line as a fraction of the height (default 0.80, clear of the
//            Shorts/Reels caption and button area on the right and bottom)
// Needs: ffmpeg/ffprobe on PATH, and Playwright (`npm i playwright` or the one tools/render-html uses).
'use strict';
const { execFileSync, spawnSync } = require('child_process');
const fs = require('fs'), os = require('os'), path = require('path');

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const [inp, out] = args.filter((a, i) => !a.startsWith('--') && !(i > 0 && args[i - 1].startsWith('--')));
if (!inp || !out) { console.error('usage: node end-card.cjs in.mp4 out.mp4 [--text "Follow for more 🐘"] [--seconds 2.5] [--y 0.80]'); process.exit(2); }
const TEXT = opt('--text', 'Follow for more 🐘'), SECS = +opt('--seconds', 2.5), Y = +opt('--y', 0.8);

const probe = JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries',
  'stream=width,height:format=duration', '-of', 'json', inp]).toString());
const W = probe.streams[0].width, H = probe.streams[0].height, DUR = +probe.format.duration;
const start = Math.max(0, DUR - SECS);

let chromium;
try { ({ chromium } = require('playwright')); }
catch { ({ chromium } = require(path.join(__dirname, '../render-html/node_modules/playwright'))); }

(async () => {
  const card = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'endcard-')), 'card.png');
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H } });
  const fs_ = Math.round(W * 0.062);
  await p.setContent(`<html><body style="margin:0;background:transparent">
    <div style="position:absolute;left:0;right:0;top:${Y * 100}%;transform:translateY(-50%);text-align:center">
      <span style="display:inline-block;padding:${fs_ * 0.35}px ${fs_ * 0.8}px;border-radius:${fs_}px;
        background:rgba(255,250,240,.88);color:#3d3a36;font:700 ${fs_}px 'Nunito','Avenir Next Rounded',
        'Arial Rounded MT Bold','Avenir Next',system-ui,sans-serif;box-shadow:0 ${fs_ * 0.1}px ${fs_ * 0.4}px rgba(0,0,0,.18)">
        ${TEXT.replace(/</g, '&lt;')}</span></div></body></html>`);
  await p.screenshot({ path: card, omitBackground: true });
  await b.close();

  const r = spawnSync('ffmpeg', ['-v', 'error', '-y', '-i', inp, '-loop', '1', '-i', card, '-filter_complex',
    `[1]format=rgba,fade=in:st=${start.toFixed(3)}:d=0.45:alpha=1[c];[0][c]overlay=0:0:shortest=1:enable='gte(t,${start.toFixed(3)})'[v]`,
    '-map', '[v]', '-map', '0:a?', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p',
    '-c:a', 'copy', '-movflags', '+faststart', out], { stdio: 'inherit' });
  if (r.status) process.exit(r.status);
  console.log(`wrote ${out}: "${TEXT}" from ${start.toFixed(2)} s to the end (${DUR.toFixed(2)} s)`);
})();
