# HasthiPeel: episode command

HasthiPeel is a wordless, Ghibli-style cozy animation channel (YouTube Shorts and Instagram Reels) starring a
baby elephant. Its look comes from **image generation, then image-to-video**. None of the vetted code tools
(Manim, pixelfx, Blender, Remotion) make that look, so they are not used here. What this folder adds is the
part the AI must never do: the closing text line.

## 1. The command (paste into Claude)

Fill in the three blanks, or use the worked example in section 3.

```text
Make a HasthiPeel episode. Follow the hasthipeel-content skill.

Idea: ____________________________  (one line: what the little elephant does, and where)
Real date it ties to: ____________  (festival or day; "none" is fine)
Length: about 40 s, 5 scenes, 9:16

Steps, and stop where it says STOP:
1. Write the shot list: 5 scenes, each tonally different (setup, process, playful build, emotional peak,
   closing wave). Scene 1 opens on movement, never a still establishing shot. Every scene has one gentle
   camera move (push-in, pan or arc) that stays inside the frame. STOP for my OK.
2. Write one image prompt per scene. Repeat the mascot description word for word in every prompt.
   Compose the full final frame in the image: nothing may be revealed later by the camera. No text, no
   logos, no real named people. Give me the price of the 5 images. STOP for my yes.
3. Generate the 5 stills. Show them to me side by side. STOP: I approve or ask for redos here, where it
   is cheap.
4. For the approved stills, write restrained motion prompts (small movements inside the frame, no
   dialogue, ambient sound only). Get the exact video price with quoteOnly and tell me the total.
   STOP for my yes. Do not start any video before it.
5. Animate each still as its own clip. Join them in order. Add the closing line with
   tools/hasthipeel/end-card.cjs (never AI-rendered text).
6. Write the title, description and tags with the skill's formulas. Check the tags have no empty
   entries between commas.
Do not upload or post anything. I post it myself.
```

## 2. What happens at each stop

| Stop | You check | Why it matters |
|---|---|---|
| Shot list | Scene 1 moves; the 5 beats feel different; there's a real emotional peak | Static openings were the #1 skip reason on both platforms |
| Image price | The number | Paid generation needs an estimate and your yes first |
| Stills | Mascot looks the same in all 5; no extra limbs or garbled shapes; nothing important near the edges | A still costs ~150 credits to redo; a video ~2,600+ |
| Video price | The total | Same rule. Nothing starts without your yes |

## 3. Worked example: Christmas plum cake (post 20–24 Dec)

Kerala and Goa bake rich plum cake for Christmas, and Kerala homes hang big paper star lanterns. It ties to a
real date and reads in both India and the US.

**Mascot description (copy into every image prompt, unchanged):**
> a small round baby elephant with soft grey-blue skin with warm undertones, large expressive round eyes, tiny
> tusks just starting to show, small floppy ears, chubby huggable proportions, wearing a small white apron

| # | Beat | Image (full frame, composed now) | Motion (inside the frame) |
|---|---|---|---|
| 1 | Setup, with movement | Warm Kerala-style kitchen at dusk, wooden table, a paper star lantern glowing in the window; the elephant mid-step, trunk tipping a woven basket so cashews, raisins and dates tumble onto the table | Fruit rolls and settles, the elephant's ears flap, slow push-in |
| 2 | Process | Close on a clay bowl of dark fruit soaking; the elephant's trunk holds a wooden spoon; warm lamp light | Slow stirring, a little steam, gentle pan right |
| 3 | Playful build | Flour mid-puff around the elephant's face, eyes squeezed shut, sieve in trunk; light through the window catches the dust | Flour drifts down, the elephant sneezes softly and blinks, small arc |
| 4 | Emotional peak | Night. The elephant on a low stool by the window with the finished cake, a small sparrow on the sill, the star lantern lit outside | The elephant breaks off a crumb and offers it; the sparrow hops closer; lantern sways; slow push-in |
| 5 | Closing signature | Same window, wider but fully composed: elephant, cake, sparrow, lantern | The elephant turns to camera and gives a small warm wave with the trunk; hold |

Then the closing line: `node tools/hasthipeel/end-card.cjs episode.mp4 episode-final.mp4`.

**Title**

```text
🐘 A Little Elephant Bakes Christmas Plum Cake 🎄 (Cozy Ghibli ASMR) #elephant #christmas
```

**Description**

```text
🎄 A little elephant, a big bowl of fruit, and one very floury Christmas.

On a December evening in a warm Kerala kitchen, a little elephant soaks, stirs and bakes a plum cake
under the glow of a paper star lantern, then shares the first crumb with a friend at the window.

No dialogue — just stirring spoons, crackling warmth and soft evening sounds, and a little elephant's quiet joy.

Part of HasthiPeel — a baby elephant's cozy, wordless little moments.

Follow for more 🐘

#HasthiPeel #ChristmasCake #PlumCake #KeralaChristmas #CozyAnimation #GhibliStyle #ASMR #BabyElephant
```

**Tags**

```text
hasthipeel, christmas plum cake, plum cake, kerala christmas, christmas baking, ghibli style, ghibli asmr, cozy animation, baby elephant, slow living, wordless animation, christmas asmr, star lantern
```

## 4. Post-production commands

```bash
# join the scene clips in order (same model and size, so a straight join works)
printf "file '%s'\n" scene1.mp4 scene2.mp4 scene3.mp4 scene4.mp4 scene5.mp4 > list.txt
ffmpeg -f concat -safe 0 -i list.txt -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac episode.mp4

# add the closing line (fades in 2.5 s before the end, placed clear of the Shorts/Reels buttons)
node tools/hasthipeel/end-card.cjs episode.mp4 episode-final.mp4
# options: --text "Follow for more 🐘"  --seconds 2.5  --y 0.80
```

`end-card.cjs` draws the line with the browser (real font, real colour emoji) and needs Playwright and ffmpeg.
Tested on a 1080×1920 clip: the line appears only in the last 2.5 s and the audio is kept.
