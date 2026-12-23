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

Upload only the numbered PNGs in that picture’s folder, in order, then paste its entire prompt. Each stock reference is cropped to the picture and enlarged by a whole factor without smoothing, so its pixels stay square. Every prompt names one stock Bison ending still as the authority for rendering. All four prompts end with the same style paragraph. All four use the blue Alpha costume where Cammy appears. The Classic recolour is a separate pass.

After you accept the first picture of Cammy, attach it after the numbered files for each later Cammy picture. Add this sentence to the prompt, with its image number: “Image N is an accepted picture from this set. Draw the same Cammy.”

### 01 · The jolt

Attach **01-Gold-Cammy.png** (G1 cropped to Cammy, likeness and colour) and **02-Gold-chair.png** (Bison 04, rendering, bolts and strain).

```text
Create one borderless Street Fighter Alpha 2 Gold Saturn ending illustration. Landscape 12:7, designed to read at 192 × 112. Fill the entire canvas with the picture. No text, interface, logos or surrounding game screen.

Cammy has just won the fight. A blue-white arc snaps into her temple from the upper right. Seen from slightly above, she folds toward the lower left with a short cry. Frame her tightly from the shoulders up. Her lids squeeze shut, her brows draw together and her mouth opens in pain. A gold braid swings into the dark space behind her. Let one bright edge trace the cheek while the rest of her face stays warm. Two diagonal seams in the slate floor are the only hint of the arena. Cammy is alone.

Image 1 is Cammy’s portrait from this game. Use it for her broad cheeks, short rounded chin, shallow folded blue cap, hooked blonde forelock, twin plaits, high blue collar and narrow gold tie, and for her colours. Image 2 is an ending still from this game and the authority for how the picture is rendered. Match its pixel size, shading steps, outlines and muted colour. Take its thin, jagged white bolts with pale blue edges, and the knotted brow of the face on its right. Confine the current to one small fork at her temple. Leave out its chair, seated figure and split-colour face. Keep her face unobstructed.

Render it as a 1996 Capcom arcade ending still: hand-placed pixel art on a 192 × 112 grid, shown enlarged. Every pixel is a clean square with a hard edge. Colour is muted, and shadows lean toward the cool tint of the room. Use no pure black and no pure white. Model faces, hair and cloth as sculpted planes in four or five hard-edged steps from highlight to crevice. Draw eyes small under a heavy dark upper lid, and give the nose and mouth their own shadow planes. Outlines are one pixel wide, in a dark shade of the colour they enclose, and they disappear where two tones already separate the forms. Use checkerboard dither only in background gradients and glows. No uniform black outline, no two-tone anime cel shading, no large glossy eyes, no smooth gradients, bloom or blur.

No lab equipment or second figure.
```

### 02 · The limiter

Attach **01-Gold-Bison.png** (Bison 02, rendering, face and armour) and **02-Gold-cape.png** (Rose 05, visor shadow and cape).

```text
Create one borderless Street Fighter Alpha 2 Gold Saturn ending illustration. Landscape 12:7, designed to read at 192 × 112. Fill the canvas with the picture. No text, interface or frame.

From Cammy’s viewpoint near the arena floor, look up at M. Bison as he regains his feet. He has just lost the fight and is delighted to reveal the Psycho Limiter. His head fills roughly two thirds of the picture height, just right of centre. He looks down toward the lower left. His near steel shoulder curves in from the lower right. His cape sweeps across the left, leaving a wedge of cold slate arena behind him. A thin blue-white reflection from the last discharge catches his teeth. His grin is the brightest point.

Image 1 is an ending still from this game and the authority for how the picture is rendered. Match its pixel size, shading steps, outlines and muted colour. Use its grinning man for the wide compressed face, huge cleft chin, high red cap with winged skull, stand collar and domed shoulder armour. Use image 2 for the curved visor pulled down to the bridge of the nose, slivers of white eyes and broad folds of the dark cape. Keep the upward curl of the grin from image 1. Show Bison alone, hands outside the picture. The limiter is inside Cammy. Show no remote, beam or laboratory.

Render it as a 1996 Capcom arcade ending still: hand-placed pixel art on a 192 × 112 grid, shown enlarged. Every pixel is a clean square with a hard edge. Colour is muted, and shadows lean toward the cool tint of the room. Use no pure black and no pure white. Model faces, hair and cloth as sculpted planes in four or five hard-edged steps from highlight to crevice. Draw eyes small under a heavy dark upper lid, and give the nose and mouth their own shadow planes. Outlines are one pixel wide, in a dark shade of the colour they enclose, and they disappear where two tones already separate the forms. Use checkerboard dither only in background gradients and glows. No uniform black outline, no two-tone anime cel shading, no large glossy eyes, no smooth gradients, bloom or blur.

Shade the red cloth in oxblood and the armour in muted blue-green.
```

### 03 · The implant

Attach **01-Chair.png** (original project art, layout only), **02-Gold-Cammy.png** (G1 cropped to Cammy, identity and colour) and **03-Gold-chair.png** (Bison 04, rendering and laboratory).

```text
Create one borderless Street Fighter Alpha 2 Gold Saturn ending illustration. Landscape 12:7, designed to read at 192 × 112. Fill the canvas with the picture. No text, interface or frame.

White light floods the Shadaloo laboratory. Cammy sits unconscious in the programming chair. Take only the layout from image 1: the straight-on camera, centred head and shoulders, dark squared headrest, paired temple contacts, simple cable curves and the small tilted monitor high on the left. Unlike image 1, her eyes are closed. The lids rest gently, the mouth is relaxed and the shoulders are still. The last trace of pain has left her face. Keep a dark rim of headrest around the gold hair as the far wall disappears into ivory light.

Image 1 is a layout sketch in a different style. Do not copy its smooth finish, even dark outlines, two-tone shading, large eyes or saturated colour. Image 3 is an ending still from this game, set in the same laboratory, and the authority for how the picture is rendered. Match its pixel size, shading steps, outlines and muted slate and lavender colour. Take the chair’s padded surfaces, the wall panels and the cables from it. Leave out its seated man, split-colour face, lightning and the blue tint over the figure. Image 2 is Cammy’s portrait from this game. Use it for the broad cheeks, short rounded chin, shallow folded blue cap, single curved forelock, twin gold plaits, high blue collar and slim gold tie, and for her colours.

Render it as a 1996 Capcom arcade ending still: hand-placed pixel art on a 192 × 112 grid, shown enlarged. Every pixel is a clean square with a hard edge. Colour is muted, and shadows lean toward the cool tint of the room. Use no pure black and no pure white. Model faces, hair and cloth as sculpted planes in four or five hard-edged steps from highlight to crevice. Draw eyes small under a heavy dark upper lid, and give the nose and mouth their own shadow planes. Outlines are one pixel wide, in a dark shade of the colour they enclose, and they disappear where two tones already separate the forms. Use checkerboard dither only in background gradients and glows. No uniform black outline, no two-tone anime cel shading, no large glossy eyes, no smooth gradients, bloom or blur.

Keep Cammy’s own colours against the bright room, with warm skin and a few hard-edged blue shadows. Reserve the lightest marks for the contacts and edges of the hair. No electricity, ghost faces, lettering or other people.
```

### 04 · The order

Attach **01-Gold-Cammy.png** (G1 cropped to Cammy, likeness and colour), **02-Gold-glass.png** (Birdie 04 cropped to the window, observation glass) and **03-Gold-Bison.png** (Bison 02, rendering and commander).

```text
Create one borderless Street Fighter Alpha 2 Gold Saturn ending illustration. Landscape 12:7, designed to read at 192 × 112. Fill the entire canvas. No text, interface, logos or frame.

The procedure is over. At eye level, Cammy stands close to us on the left, free of the chair. Her face is the largest and sharpest shape. Her shoulders turn slightly toward the room while her eyes look directly out at the viewer. The eyes are awake and perfectly still, with small blue irises and a single restrained highlight. Brows level, mouth closed. She is waiting for an order.

On the upper right, far behind green observation glass, M. Bison gives that order. His peaked cap, projecting chin and broad steel shoulders form a small dark silhouette. Leave empty glass between the two heads. A small mint monitor glows below the window. Only Cammy and Bison appear.

Image 1 is Cammy’s portrait from this game. Use it for her warm skin, shallow blue cap, hooked gold forelock, twin braids, high blue collar and narrow gold tie. Give her simple eyelids, a short rounded jaw and one fine warm stroke for the scar on her cheek. Image 2 supplies only the green glass and the small, distant commander behind it. Leave out its second figure. Image 3 is an ending still from this game and the authority for how the picture is rendered. Match its pixel size, shading steps, outlines and muted colour. It also supplies Bison’s cap and shoulders for the silhouette. Leave out its bald scientist and chair.

Render it as a 1996 Capcom arcade ending still: hand-placed pixel art on a 192 × 112 grid, shown enlarged. Every pixel is a clean square with a hard edge. Colour is muted, and shadows lean toward the cool tint of the room. Use no pure black and no pure white. Model faces, hair and cloth as sculpted planes in four or five hard-edged steps from highlight to crevice. Draw eyes small under a heavy dark upper lid, and give the nose and mouth their own shadow planes. Outlines are one pixel wide, in a dark shade of the colour they enclose, and they disappear where two tones already separate the forms. Use checkerboard dither only in background gradients and glows. No uniform black outline, no two-tone anime cel shading, no large glossy eyes, no smooth gradients, bloom or blur.

Keep Cammy bright against muted blue-green shadows. No glowing eyes, smile, fighting stance, attached cables or busy machinery.
```

### Reference preparation

| File | Source | Crop (left, top, right, bottom) | Enlarged |
| --- | --- | --- | --- |
| Gold-Cammy | G1, 352 × 240 | 0, 30, 116, 190 | 4× |
| Gold-chair | Bison 04, 192 × 128 | none | 4× |
| Gold-Bison | Bison 02, 192 × 112 | none | 4× |
| Gold-cape | Rose 05, 160 × 112 | none | 4× |
| Gold-glass | Birdie 04, 224 × 128 | 140, 0, 224, 64 | 7× |
| Chair | `cammy-2.png` | none | unchanged |

The factor is the smallest whole number that makes the shorter side at least 448 pixels. The enlargement repeats pixels and adds no colours.

## Production check

Review at native size with dialogue hidden. The four reads should be pain, satisfaction, unconsciousness and obedience. Place each picture beside Bison 02 at 192 × 112. Look for muted colour, four or five shading steps on the face, small eyes, and coloured outlines that break where tones meet. Check the two Cammy faces side by side, especially chin, hairline and eye spacing. Keep the blue uniform distinct from the walls for the Classic green suit and red beret pass. Check its masks again on new drawings.

All prompts target the current encoder’s 12 × 7 tiles. The last window exposes 16 extra rows (CAM-035). If the full window is retained, extend only the lower edge of the last composition to 192 × 128 with more uniform and wall. A fourth image needs new scene sequencing, placement, palette allocation and both costume paths tested. No change to the builder or accepted art is implied.
