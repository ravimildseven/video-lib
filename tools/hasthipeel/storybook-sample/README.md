# HasthiPeel storybook sample (free, no AI)

A 12 s, 1080×1920 test scene drawn in SVG and animated in Remotion: Christmas night in a Kerala kitchen, a star
lantern swaying in the window, a sparrow hops in, the little elephant offers it a crumb of plum cake, then turns
to camera and waves. Sound is synthesised (room tone, crickets, chirps, one chime). Output:
`samples/hasthipeel-sample.mp4`.

This is not the channel's Ghibli look: that needs AI image and video generation. It shows what the free tools
can do and is a cheap way to test story beats and timing.

```bash
npm install            # Remotion 4.0.484, React 19 (free licence for individuals and teams of up to 3)
npx remotion render src/index.ts HasthiSample out/silent.mp4
# then add sound with -map 0:v -map 1:a (Remotion adds its own silent track) and:
node ../end-card.cjs out/scene.mp4 out/final.mp4 --y 0.085   # line at the top, clear of the trunk wave
```
