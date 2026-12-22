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

Use the [Cammy art profile](cammy_art_profile.md) for the X-Men victory glove, Alpha 3 cheek and braid views, and Gold colour samples.

Use Gold’s VS portrait as the face model across pictures 1, 3 and 4. Preserve the cheek width, short rounded chin, long single forelock, small cap and high collar. Change the brows, eyelids and mouth to carry the story. In picture 4 keep her irises visible. A steady gaze recalls Dhalsim’s warning without adding a supernatural effect.

Two additional pose references are in the local packet. EXP-0069 `t00-alpha/t-6C00.png` shows the open mouth and slack arm during a throw. Ignore the green palette, opponent and pose direction. EXP-0068 `cammy-none/entry-0010.png` shows the paired braids from behind and the width of the forearm guards. Use it for construction only. A close side view of this same uniform and a large view of the glove at rest would add the most detail still missing.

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

Each block stands alone. Attach the named files in order. In the local packet each folder contains its own prompt and references. The [stock art profile](ending_art_profile.md) supplies the finish. The European Alpha 1 Bison ending shows Rose, so Cammy’s model comes from Gold. The retained chair source is project art. For the closest continuity, try the original chair as picture 3 before spending a generation on its optional redraw.

### 01 · The jolt

```text
Draw one borderless Street Fighter Alpha 2 Gold Saturn ending still, landscape 12:7, designed to read at 192 × 112. Use Cammy-pain.png for the mouth of the fighter being thrown only, ignoring the green outfit and the other fighter. Use Cammy-VS.png for the fighter on the left only, Chun-Li-02.png for how to carve a face and shoulder in light, Rose-01.png for the hard violet edges of energy only.

Cammy has just won. A single fork of blue-white current strikes her temple from the upper right. Catch the instant she folds forward toward screen left. Very tight three-quarter view, slightly above her, face filling the left half. Her eyes squeeze shut, brows pinch together, mouth open in a short cry of pain. Keep a rounded chin. One braid whips across the dark space to the right. The arc lights a narrow strip of cheek. Leave the rest of her skin warm. Behind her, two slanted slate floor seams are all we see of the arena.

Small blue garrison cap, swept blonde forelock, two plaits, high ribbed blue collar and gold tie. No chair, cables, other people or wide startled eyes. Use clean pixel clusters, thin umber and navy contours, three or four flat tones per material, near-white sparks. No soft glow, grain, text, UI or frame.
```

### 02 · The limiter

```text
Draw one borderless Street Fighter Alpha 2 Gold Saturn ending still, 12:7 landscape, readable at 192 × 112. Use Bison-02.png for M. Bison’s face, cap and shoulder armour. Use Rose-05.png for the visor shadow and cape. Discard both backgrounds.

Cammy’s low viewpoint from the arena floor. M. Bison has risen to his feet. His immense near shoulder sweeps up from the lower right. Set his head just right of centre, about two thirds of the picture height including the cap. He turns down toward the empty lower left, teeth showing in a delighted, knowing crescent. A slice of cold light catches the teeth. The cape falls into a dark triangle on the left, with a glimpse of slate floor beyond it. His calm is the point.

High flared red cap with winged skull, dark band and curved visor hiding the forehead, tiny white eyes close under the brim, broad compressed cheeks, massive flat cleft chin, red stand collar and domed steel pauldron. Keep hands out of frame. No device, energy attack, lab or second character. Crisp one-pixel coloured edges at native scale, oxblood cloth shadows, teal steel, sharply cut cel planes. No gradients on skin, lettering, UI or border.
```

### 03 · The implant, optional redraw

```text
Draw one borderless Street Fighter Alpha 2 Gold Saturn ending still, landscape 12:7 for 192 × 112. Use Cammy-back.png only for braid length and spacing. Follow Chair.png closely for the straight-on camera, Cammy’s position, collar, paired contacts, cables and monitor. Use Cammy-VS.png for her face and uniform on the left, Bison-02.png only for the pixel treatment of the distant laboratory.

A dead-centre, nearly symmetrical head-and-shoulders portrait. Cammy sits upright against the squared headrest. Eyes closed, lips settled, all tension gone. Keep the little blue cap, one curved blonde forelock, twin plaits, soft jaw, ribbed blue collar and gold tie. One metal contact touches each temple. The cables turn away in two simple curves. A small tilted mint monitor high on the left breaks the symmetry. White light has swallowed the far wall. Keep the headrest dark around the hair so her silhouette survives the flash. Her face is the stillest part of the picture.

Use pale ivory, cool blue, slate and lavender in flat interlocking pixel shapes. Fine tinted contours, four tones per material, no texture on the face. No Bison, lightning, floating memories, text, borders or UI.
```

### 04 · The order

```text
Draw one borderless Street Fighter Alpha 2 Gold Saturn ending still, landscape 12:7, composed for 192 × 112. Cammy-VS.png and Cammy-fight.png show Cammy on the left. Use them for her face, uniform and red gauntlet. Cammy-back.png shows the width of the guards and braid spacing only. Birdie-04.png shows the observation window and distant commander. Bison-02.png defines his cap and jaw. Omit the other fighters and scientists.

Eye level. Cammy stands free of the chair, close to us on the left. Her face is the largest shape. Turn her shoulders slightly right but bring her blue eyes straight out at the viewer, level, awake and utterly impersonal. Mouth closed. One relaxed red segmented forearm guard enters the bottom edge. Small blue cap, blonde forelock, twin braids, rounded chin, ribbed blue uniform, gold tie. No wires remain attached.

Across the room on the upper right, a much smaller M. Bison gives an order in profile behind green observation glass. His peaked cap, projecting chin and broad steel shoulders make him recognizable in three dark shapes. Keep a strip of empty glass between the two heads. Warm skin and gold hair against muted sea green. Thin local-colour outlines, crisp flat pixel planes, three to five tones per surface. No smile on Cammy, glowing eyes, fighting pose, screens full of data, text, UI or border.
```

## Production check

Review at native size with dialogue hidden. The four reads should be pain, satisfaction, unconsciousness and obedience. Check the two Cammy faces side by side, especially chin, hairline and eye spacing. Keep the blue uniform distinct from the walls for the Classic green suit and red beret pass. Check its masks again on new drawings.

All prompts target the current encoder’s 12 × 7 tiles. The last window exposes 16 extra rows (CAM-035). If the full window is retained, extend only the lower edge of the last composition to 192 × 128 with more uniform and wall. A fourth image needs new scene sequencing, placement, palette allocation and both costume paths tested. No change to the builder or accepted art is implied.
