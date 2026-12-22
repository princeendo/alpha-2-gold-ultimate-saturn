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

Follow the [Cammy art profile](cammy_art_profile.md) for character design and the [stock ending profile](ending_art_profile.md) for pixel treatment. Use the same Gold portrait in pictures 1, 3 and 4. Change the light around Cammy while keeping her local colours stable. The eyes tell the story in sequence. Pain tightens them, unconsciousness relaxes them and obedience leaves them open and still.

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

Generate one picture at a time. Upload only the numbered PNGs in that picture’s folder, in order, then paste its entire prompt. The references have different jobs. The prompt supplies the scene. Ignore any captions, interface elements and extra characters in the uploads. All four prompts use the blue Alpha costume where Cammy appears. The Classic recolour is a separate pass.

### 01 · The jolt

Attach **01-Gold-Cammy.png** (G1, colour and likeness), **02-XMen-pain.png** (XE2, expression) and **03-Gold-energy.png** (Rose 01, electrical edges).

```text
Create one borderless Street Fighter Alpha 2 Gold Saturn ending illustration. Landscape 12:7, designed to read at 192 × 112. Fill the entire canvas with the picture. No text, interface, logos or surrounding game screen.

Cammy has just won the fight. A blue-white arc snaps into her temple from the upper right. Seen from slightly above, she folds toward the lower left with a short cry. Frame her tightly from the shoulders up. Her lids squeeze shut, her brows draw together and her mouth opens in pain. A gold braid swings into the dark space behind her. Let one bright edge trace the cheek while the rest of her face stays warm. Two diagonal seams in the slate floor are the only hint of the arena. Cammy is alone.

Use the left portrait in image 1 for Cammy’s broad cheeks, short rounded chin, shallow folded blue cap, hooked blonde forelock, twin plaits, high blue collar and narrow gold tie. Take the strain in her expression from the small blue-clad Cammy at lower left inside image 2. Keep her face unobstructed. Image 3 supplies the sharp violet and white edges of the current. Confine it to one small fork at the temple.

Draw crisp pixel clusters with fine umber and navy contours and three to five hard-edged flat tones per material. Preserve clear skin between the few marks that describe her features. No wide eyes, soft bloom, lab equipment or second figure.
```

### 02 · The limiter

Attach **01-Gold-Bison.png** (Bison 02, face and armour) and **02-Gold-cape.png** (Rose 05, visor shadow and cape).

```text
Create one borderless Street Fighter Alpha 2 Gold Saturn ending illustration. Landscape 12:7, designed to read at 192 × 112. Fill the canvas with the picture. No text, interface or frame.

From Cammy’s viewpoint near the arena floor, look up at M. Bison as he regains his feet. He has just lost the fight and is delighted to reveal the Psycho Limiter. His head fills roughly two thirds of the picture height, just right of centre. He looks down toward the lower left. His near steel shoulder curves in from the lower right. His cape sweeps across the left, leaving a wedge of cold slate arena behind him. A thin blue-white reflection from the last discharge catches his teeth. His grin is the brightest point.

Use the grinning man in image 1 for the wide compressed face, huge cleft chin, high red cap with winged skull, stand collar and domed shoulder armour. Use image 2 for the curved visor pulled down to the bridge of the nose, slivers of white eyes and broad folds of the dark cape. Keep the upward curl of the grin from image 1. Show Bison alone, hands outside the picture. The limiter is inside Cammy. Show no remote, beam or laboratory.

Use compact Saturn pixel art, narrow coloured contours and broad connected shadows. Shade the red cloth in oxblood and the armour in muted blue-green. Three to five flat tones per material. No airbrushing or surface noise.
```

### 03 · The implant

Attach **01-Chair.png** (original project art, composition), **02-Gold-Cammy.png** (G1, identity and colour) and **03-Alpha3-Cammy.png** (AE4, figure shading).

```text
Create one borderless Street Fighter Alpha 2 Gold Saturn ending illustration. Landscape 12:7, designed to read at 192 × 112. Fill the canvas with the picture. No text, interface or frame.

White light floods the Shadaloo laboratory. Cammy sits unconscious in the programming chair. Follow image 1 closely for the straight-on camera, centred head and shoulders, dark squared headrest, paired temple contacts and simple cable curves. Keep the small tilted monitor high on the left. Her eyelids rest gently closed, mouth relaxed, shoulders still. The last trace of pain has left her face. Keep a dark rim of headrest around the gold hair as the far wall disappears into ivory light.

Use the left portrait in image 2 for the broad cheeks, short rounded chin, shallow folded blue cap, single curved forelock, twin gold plaits, high blue collar and slim gold tie. Image 3 shows how to simplify the figure into solid areas of colour. Keep the seated pose and closed eyes from image 1. Leave out the purple vortex.

Render clean pixel art with thin tinted outlines, warm skin and a few hard-edged blue shadows. Keep Cammy’s normal colours intact against the bright room. Reserve the lightest marks for the contacts and edges of the hair. No electricity, ghost faces, lettering or other people.
```

### 04 · The order

Attach **01-Gold-Cammy.png** (G1, likeness and colour), **02-Alpha3-face.png** (AE8, facial detail), **03-Gold-glass.png** (Birdie 04, observation window) and **04-Gold-Bison.png** (Bison 02, commander).

```text
Create one borderless Street Fighter Alpha 2 Gold Saturn ending illustration. Landscape 12:7, designed to read at 192 × 112. Fill the entire canvas. No text, interface, logos or frame.

The procedure is over. At eye level, Cammy stands close to us on the left, free of the chair. Her face is the largest and sharpest shape. Her shoulders turn slightly toward the room while her eyes look directly out at the viewer. The eyes are awake and perfectly still, with small blue irises and a single restrained highlight. Brows level, mouth closed. She is waiting for an order.

On the upper right, far behind green observation glass, M. Bison gives that order. His peaked cap, projecting chin and broad steel shoulders form a small dark silhouette. Leave empty glass between the two heads. A small mint monitor glows below the window. Only Cammy and Bison appear.

Use the left portrait in image 1 for Cammy’s warm skin, shallow blue cap, hooked gold forelock, twin braids, high blue collar and narrow gold tie. Use the large face on the left of image 2 for the simple eyelids, fine warm cheek scar and short rounded jaw. Relax the determined expression. Image 3 supplies only the green glass and the distance to the commander. Image 4 supplies Bison’s cap and silhouette.

Keep Cammy bright against muted blue-green shadows. Use crisp pixel clusters, fine coloured outlines and three to five flat tones per material. No glowing eyes, smile, fighting stance, attached cables or busy machinery.
```

## Production check

Review at native size with dialogue hidden. The four reads should be pain, satisfaction, unconsciousness and obedience. Check the two Cammy faces side by side, especially chin, hairline and eye spacing. Keep the blue uniform distinct from the walls for the Classic green suit and red beret pass. Check its masks again on new drawings.

All prompts target the current encoder’s 12 × 7 tiles. The last window exposes 16 extra rows (CAM-035). If the full window is retained, extend only the lower edge of the last composition to 192 × 128 with more uniform and wall. A fourth image needs new scene sequencing, placement, palette allocation and both costume paths tested. No change to the builder or accepted art is implied.
