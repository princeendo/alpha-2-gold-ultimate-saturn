# Cammy’s ending — four pictures for twelve messages

**Four pictures selected by Colin, 2026-12-22. Wording still under review.** Give Bison his own shot. Before the fight he calls Cammy a worthless defect. After she beats him he has to admit she was too powerful. Let the player see him enjoying that admission. Save the chair for the moment the light takes her memories.

The [supplied script](cammy_arcade_scripts.md) has three slides. The [development build](../research/experiments/EXP-0054/ending.py) holds them for 3, 6 and 3 messages. The proposal below changes two cuts and keeps all twelve messages, including the existing corrections. Each numbered line is one message with its screen wrapping removed.

## Original and proposed wording

The left column preserves the supplied wording, regrouped by picture. Bison rising moves from slide 1 to picture 2. Slide 2 splits between pictures 2 and 3. The two spelling and usage fixes are already in the development build. Only picture 3 adds a story interpretation.

| Picture | Original | Proposed |
| --- | --- | --- |
| 1 · The jolt | "Yaaaaaaaaaahhhh!!"<br>Suddenly, Cammy is hit in the head by a bolt of electric current. | "Yaaaaaaaaaahhhh!!"<br>Suddenly, Cammy is hit in the head by a bolt of electric current. |
| 2 · The limiter | Bison stands up, with the gloating smile of matchless evil.<br>"Cammy... you were never meant to be this powerful. Time to use the Pyscho Limiter we placed inside you..." | Bison stands up, with the gloating smile of matchless evil.<br>"Cammy... you were never meant to be this powerful. Time to use the Psycho Limiter we placed inside you..." |
| 3 · The implant | Everything is wrapped in a white light. This meeting... Her recovered memories. Cammy gets a new memory implant recovered from the Shadaloo base, finally knowing her true power as an assassin... | White light fills her vision. The fight... Her memories... Gone. Shadaloo installs a new memory implant recovered from its base. Now she knows her true power as an assassin... |
| 4 · The order | "This experiment has truly succeeded expectations! Begin M Project release preparations. Muhahaha!! She could destroy an entire country alone!" | "This experiment has truly exceeded expectations! Begin M Project release preparations. Muhahaha!! She could destroy an entire country alone!" |

## Drawing Cammy

Follow the [Cammy art profile](cammy_art_profile.md) for character design and the [stock ending profile](ending_art_profile.md) for pixel treatment. The stock Bison ending stills set the finish. Use the same Gold portrait in pictures 1, 3 and 4. Change the light around Cammy while keeping her local colours stable. The eyes tell the story in sequence. Pain tightens them, unconsciousness relaxes them and obedience leaves them open and still.

## Four-picture cuts

### 1 · The jolt

1. Cammy — “Yaaaaaaaaaahhhh!!”
2. Suddenly, Cammy is hit in the head by a bolt of electric current.

Stay at the scene of her victory. Seeing the chair here would tell us she’s already in Bison’s hands.

### 2 · The limiter

3. Bison stands up, with the gloating smile of matchless evil.
4. Bison — “Cammy... you were never meant to be this powerful.”
5. Bison — “Time to use the Psycho Limiter we placed inside you...”

Let him look down at her. His empty hand leaves the mechanism where the dialogue puts it, inside Cammy.

### 3 · The implant

6. Everything is wrapped in a white light. This meeting...
7. Her recovered memories.
8. Cammy gets a new memory implant recovered from the Shadaloo base,
9. finally knowing her true power as an assassin...

The script leaves one question open. Does Cammy keep her recovered memories? I read the fragments as memories being erased. The chair is a visual shorthand carried over from the existing art. If erasure is intended, I’d replace messages 6–9 with the following draft. It keeps the implant’s origin clear and gives the last picture a specific job.

> 6. White light fills her vision.

> 7. The fight... Her memories... Gone.

> 8. Shadaloo installs a new memory implant recovered from its base.

> 9. Now she knows her true power as an assassin...

### 4 · The order

10. Bison — “This experiment has truly exceeded expectations!”
11. Bison — “Begin M Project release preparations. Muhahaha!!”
12. Bison — “She could destroy an entire country alone!”

Give Cammy the last look. Dhalsim saw a machine in her eyes. Even players who missed that fight should see what Bison has done.

## Generator prompts

Generate picture 2 first. It has the strongest references, so it tests the style cheaply. Reduce the result to 192 × 112 and compare it beside Bison 02 before generating the others. Then generate pictures 3, 4 and 1.

Upload only the numbered PNGs in that picture’s folder, in order, then paste its entire prompt. Every reference is prepared on the 12-bit RGB444 palette grid without pure black or pure white and enlarged 4× without smoothing, so all pixels share one uniform square grid. Image 1 in every folder is a 12:7 stock Bison ending still and the authority for rendering. All four prompts end with the same style paragraph. All four use the blue Alpha costume where Cammy appears. The Classic recolour is a separate pass.

After you accept the first picture of Cammy, attach it after the numbered files for each later Cammy picture. Add this sentence to the prompt, with its image number: “Image N is an accepted picture from this set. Draw the same Cammy.”

### 01 · The jolt

Attach **01-Gold-chair.png** (Bison 04 cropped to 12:7, rendering and bolts) and **02-Gold-Cammy.png** (G1 cropped to Cammy on slate, likeness and hue identity).

```text
Create one borderless Street Fighter Alpha 2 Gold Saturn ending illustration. Landscape 12:7, designed to read at 192 × 112. Fill the entire canvas with the picture. No text, interface, logos or surrounding game screen.

Cammy has just won the fight. A blue-white arc snaps into her temple from the upper right. Seen from slightly above, she folds toward the lower left with a short cry. Frame her tightly from the shoulders up, keeping her hands and red gauntlets out of frame. Her lids squeeze shut, her brows draw together and her mouth opens in pain. A gold braid swings into the dark space behind her. Let one bright edge trace the cheek while the rest of her face stays warm. Two diagonal seams in the slate floor are the only hint of the arena. Cammy is alone.

Image 1 is an ending still from this game and the authority for how the picture is rendered. Match its pixel size, shading steps, outlines and muted colour, and take its thin, jagged off-white bolts with pale blue edges. Confine the current to one small fork at her temple, and leave out its chair, seated figure and split-colour male face. Image 2 is Cammy’s portrait from this game. Use it for her broad smooth cheeks, short rounded chin, shallow folded blue cap, hooked blonde forelock, twin plaits, high blue collar and narrow gold tie, and temper her cerulean-blue, gold and warm peach hues into image 1’s muted lighting. Keep her face unobstructed.

Render it as a 1996 Capcom arcade ending still: hand-placed pixel art on a 192 × 112 grid, shown enlarged. Every pixel is a clean square with a hard edge. Use a compact 12-bit palette of roughly 50 total colours: replace pure black with deep indigo, slate or oxblood darks, and cap brightest highlights at crisp off-white (#F0F0F0). Colour is muted, and shadows lean toward the cool tint of the room. Model hair, cloth and armour as sculpted planes in four or five hard-edged steps from highlight to crevice, and keep facial features compact with clean skin planes between sharp lid, nose and lip marks. Outlines are one pixel wide, in a dark shade of the colour they enclose, and they disappear where two tones already separate the forms. Use checkerboard dither only in background gradients and glows. No uniform black outline, no two-tone anime cel shading, no large glossy eyes, no smooth gradients, bloom or blur.

No lab equipment or second figure.
```

### 02 · The limiter

Attach **01-Gold-Bison.png** (Bison 02, rendering, face and armour) and **02-Gold-cape.png** (Rose 05, visor shadow and cape).

```text
Create one borderless Street Fighter Alpha 2 Gold Saturn ending illustration. Landscape 12:7, designed to read at 192 × 112. Fill the canvas with the picture. No text, interface or frame.

From Cammy’s viewpoint near the arena floor, look up at M. Bison as he regains his feet. He has just lost the fight and is delighted to reveal the Psycho Limiter. His head fills roughly two thirds of the picture height, just right of centre, sunk directly between his shoulder pads with no vertical neck gap. He looks down toward the lower left. His near steel shoulder curves in from the lower right. His cape sweeps across the left, leaving a wedge of cold slate arena behind him. A thin blue-white reflection from the last discharge catches his teeth. His grin is the brightest point.

Image 1 is an ending still from this game and the authority for how the picture is rendered. Match its pixel size, shading steps, outlines and muted colour. Use its grinning man for the wide compressed face, huge cleft chin, high red cap with winged skull, stand collar and domed shoulder armour. Use image 2 for the curved visor pulled down to the bridge of the nose, thin pupil-less white eye slivers tucked directly under the visor shadow, and broad folds of the dark cape. Keep the upward curl of the grin from image 1. Show Bison alone, hands outside the picture. The limiter is inside Cammy. Show no remote, beam or laboratory.

Render it as a 1996 Capcom arcade ending still: hand-placed pixel art on a 192 × 112 grid, shown enlarged. Every pixel is a clean square with a hard edge. Use a compact 12-bit palette of roughly 50 total colours: replace pure black with deep indigo, slate or oxblood darks, and cap brightest highlights at crisp off-white (#F0F0F0). Colour is muted, and shadows lean toward the cool tint of the room. Model hair, cloth and armour as sculpted planes in four or five hard-edged steps from highlight to crevice, and keep facial features compact with clean skin planes between sharp lid, nose and lip marks. Outlines are one pixel wide, in a dark shade of the colour they enclose, and they disappear where two tones already separate the forms. Use checkerboard dither only in background gradients and glows. No uniform black outline, no two-tone anime cel shading, no large glossy eyes, no smooth gradients, bloom or blur.

Shade the red cloth in oxblood and the armour in muted blue-green.
```

### 03 · The implant

Attach **01-Gold-chair.png** (Bison 04 cropped to 12:7, rendering and laboratory), **02-Gold-Cammy.png** (G1 cropped to Cammy on slate, identity and hue) and **03-Chair-layout.png** (project art reduced to a muted 192 × 112 blockout, layout only).

```text
Create one borderless Street Fighter Alpha 2 Gold Saturn ending illustration. Landscape 12:7, designed to read at 192 × 112. Fill the canvas with the picture. No text, interface or frame.

Off-white light floods the Shadaloo laboratory. Cammy sits unconscious in the programming chair, framed from the upper chest up with hands and gauntlets out of frame. Take only the layout from image 3: the straight-on camera, centred head and shoulders, dark squared headrest, paired temple contacts, the metal restraint collar clamped over her blue collar above the gold tie, the four simple cable curves and the small tilted monitor high on the left. Unlike image 3, her eyes are closed. The lids rest gently, the mouth is relaxed and the shoulders are still. The last trace of pain has left her face. Keep a dark rim of headrest around the gold hair as the far wall fades into pale ivory light.

Image 1 is an ending still from this game, set in the same laboratory, and the authority for how the picture is rendered. Match its pixel size, shading steps, outlines and muted slate and lavender colour. Take the chair’s padded surfaces, the wall panels and the cables from it, and leave out its seated man, split-colour face, lightning and blue figure tint. Image 2 is Cammy’s portrait from this game. Use it for her broad smooth cheeks, short rounded chin, shallow folded blue cap, single curved forelock, twin gold plaits, high blue collar and slim gold tie, tempering her cerulean-blue, gold and warm peach hues into image 1’s muted palette. Image 3 is a simplified layout blockout only; do not copy its open blank eyes or rounded cartoon linework.

Render it as a 1996 Capcom arcade ending still: hand-placed pixel art on a 192 × 112 grid, shown enlarged. Every pixel is a clean square with a hard edge. Use a compact 12-bit palette of roughly 50 total colours: replace pure black with deep indigo, slate or oxblood darks, and cap brightest highlights at crisp off-white (#F0F0F0). Colour is muted, and shadows lean toward the cool tint of the room. Model hair, cloth and armour as sculpted planes in four or five hard-edged steps from highlight to crevice, and keep facial features compact with clean skin planes between sharp lid, nose and lip marks. Outlines are one pixel wide, in a dark shade of the colour they enclose, and they disappear where two tones already separate the forms. Use checkerboard dither only in background gradients and glows. No uniform black outline, no two-tone anime cel shading, no large glossy eyes, no smooth gradients, bloom or blur.

Keep Cammy’s local hues readable against the bright room, with warm skin and a few hard-edged slate-blue shadows. Reserve the brightest off-white marks for the contacts, far light and hair rim. No electricity, ghost faces, lettering or other people.
```

### 04 · The order

Attach **01-Gold-Bison.png** (Bison 02, rendering, lab walls and commander), **02-Gold-Cammy.png** (G1 cropped to Cammy on slate, likeness and hue) and **03-Gold-glass.png** (Birdie 04 cropped to the window, observation glass and distant Bison).

```text
Create one borderless Street Fighter Alpha 2 Gold Saturn ending illustration. Landscape 12:7, designed to read at 192 × 112. Fill the entire canvas. No text, interface, logos or frame.

The procedure is over. At eye level, Cammy stands close to us on the left, free of the chair and restraints, framed from the shoulders up with hands and red gauntlets out of frame. Her face is the largest and sharpest shape. Her shoulders turn slightly toward the room while her eyes look directly out at the viewer. The eyes are small, awake and perfectly still under clean dark upper lids, with small blue irises and a single restrained highlight. Brows level, mouth closed. She is waiting for an order.

On the upper right, far behind green observation glass set into muted slate-lavender laboratory walls, M. Bison gives that order. His peaked cap, projecting chin and broad steel shoulders form a small dark silhouette. Leave empty glass between the two heads. Only Cammy and Bison appear.

Image 1 is an ending still from this game and the authority for how the picture is rendered. Match its pixel size, shading steps, outlines and muted slate-lavender laboratory wall colours; it also supplies Bison’s cap and broad shoulders for the silhouette, while leaving out its bald scientist, chair and foreground figure. Image 2 is Cammy’s portrait from this game. Use it for her broad smooth cheeks, short rounded jaw, shallow blue cap, hooked gold forelock, twin braids, high blue collar, narrow gold tie and one fine warm stroke for the scar on her cheek, tempering her cerulean-blue, gold and warm skin hues into image 1’s muted lighting. Image 3 supplies only the green observation glass and the scale of the small distant commander behind it.

Render it as a 1996 Capcom arcade ending still: hand-placed pixel art on a 192 × 112 grid, shown enlarged. Every pixel is a clean square with a hard edge. Use a compact 12-bit palette of roughly 50 total colours: replace pure black with deep indigo, slate or oxblood darks, and cap brightest highlights at crisp off-white (#F0F0F0). Colour is muted, and shadows lean toward the cool tint of the room. Model hair, cloth and armour as sculpted planes in four or five hard-edged steps from highlight to crevice, and keep facial features compact with clean skin planes between sharp lid, nose and lip marks. Outlines are one pixel wide, in a dark shade of the colour they enclose, and they disappear where two tones already separate the forms. Use checkerboard dither only in background gradients and glows. No uniform black outline, no two-tone anime cel shading, no large glossy eyes, no smooth gradients, bloom or blur.

Confine the green tint to the observation window glass and keep the laboratory walls muted slate-lavender so Cammy’s blue uniform separates cleanly. No glowing eyes, smile, fighting stance, attached cables or busy machinery.
```

### Reference preparation

| File | Source | Crop (left, top, right, bottom) | Cleanup before enlargement | Enlarged |
| --- | --- | --- | --- | --- |
| Gold-chair | Bison 04, 192 × 128 | 0, 0, 192, 112 | none (already RGB444, no pure black) | 4× (768 × 448) |
| Gold-Bison | Bison 02, 192 × 112 | none | none (already RGB444, no pure black) | 4× (768 × 448) |
| Gold-cape | Rose 05, 160 × 112 | none | none (already RGB444, no pure black) | 4× (640 × 448) |
| Gold-Cammy | G1, 352 × 240 | 0, 30, 116, 150 | border-connected VS backdrop to `#303050`, 16 enclosed `#000000` eye pixels to `#001060` | 4× (464 × 480) |
| Gold-glass | Birdie 04, 224 × 128 | 140, 0, 203, 64 | none (excludes Birdie on left and second figure on right) | 4× (252 × 256) |
| Chair-layout | `cammy-2.png`, 1642 × 958 | none | bilinear 192 × 112, 0.68× HSV saturation, 32-colour median-cut without dither, RGB444 snap (`#000000` to `#101030`) | 4× (768 × 448) |

All six references use the same 4× nearest-neighbour pixel scale, zero pure black (`#000000`), zero `#FFFFFF` (`<= #F0F0F0`), and 100% RGB444 (`0x10`-step) channel values.

## Production check

Review at native size with dialogue hidden. The four reads should be pain, satisfaction, unconsciousness and obedience. Place each picture beside Bison 02 at 192 × 112. Look for muted colour (~50 colours total on the RGB444 grid), four or five shading steps, compact features with clean skin planes, and coloured outlines that break where tones meet. Check the Cammy faces side by side, especially chin, hairline and eye spacing. Keep the laboratory walls slate-lavender and the blue uniform distinct from them so both the Alpha blue uniform and the Classic green suit and red beret pass separate cleanly. Check its masks again on new drawings.

All four prompts target native 192 × 112 (`12 × 7` tiles). When implementing the four-panel routine in `ENDING.Z`, resolve CAM-035 by shortening Cammy’s final window clip height from Bison’s 128 rows to 112 rows rather than padding or stretching Picture 04. A fourth image fits within VDP2 cell VRAM (`43,008` of `95,104` free bytes) and CRAM (`19` of `79` free 16-colour banks per panel), and needs new scene sequencing, NBG0 placement, palette allocation and both costume paths tested. No change to the builder or accepted art is implied.
