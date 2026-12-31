# Lt. Linn Kurosawa · Alpha 2 Gold ending art

The quickest likeness test is to cover the ponytail. The short fringe, high cheek and close-set brow and lid should still identify Linn. Uncover the hair and the amber fastening should be visible above the ear. At sprite size the single blue shoulder shell and orange trousers take over.

## Character select, VS and victory

Use [roster D](../assets/linn_ending/roster/D.txt) for all three screens (LIN-013; C before it). It is a bust on the game's own 192 × 160 canvas, in colours of the arcade's grid: three-quarter face with a slight smile, gloved fist at the left, steel-blue armour with the shoulder shell at the right, orange collar. The armour and the collar take each costume's colours; skin, eyes and hair stay. Originals: `local/linn_ending/roster_d/`.

## HUD

Use [HUD A](../local/linn_ending/native/A.png) at 48 × 33. Keep the tilted head and slight smirk. Mirror the left-facing source for [P2](../local/linn_ending/review/hud-A.png). See the [selected prompt pack](../local/linn_ending/prompts/hud-A.zip) and [indexed source](../assets/linn_ending/hud/A.txt).

## Pre-fight dialogue

Since `LIN-016` ([EXP-0151](../research/experiments/EXP-0151/README.md)), pre-fight dialogue (Charlie, Shin Akuma, and Bison) crops a 5 × 6 (80 × 96) head-and-shoulders window at `(5, 1)` directly from [roster D](../assets/linn_ending/roster/D.txt), matching stock fighter and Cammy behavior and keeping all six costume colours. The earlier standalone [portrait D](../build/linn-cast/native/D.png) (`assets/linn_ending/dialogue/D.txt`) is preserved for reference.

## Selected likeness

Use approved 03D2 for the relaxed face and smile. Use approved 01D2 for the rear silhouette, lab and gate. Use ART-023 F for the shape of the jaw, spacing of the eyes, amber tie, single chestnut ponytail, lean arms and dark blue fingerless gloves. Follow the stock stills for pixel treatment. Let expression, gesture and lighting change with the story. At the pool retain the likeness and follow the yacht costume.

## How to draw her consistently

**Face.** Follow the AvP select portrait. A broad forehead narrows at the temples. Keep the near cheek full above a short, tapered jaw. The upper lid is dark and nearly straight, with the brow angled down toward the nose. Leave a thin light wedge between them. Group the brown iris against the lid. Use a small wedge of warm shadow beneath the nose and one short stroke for the mouth. Keep the small visible ear and bare cheek. Leave out Cammy's scar and Chun-Li's hair ornaments.

**Hair.** The fringe makes the distinctive shape. Sweep the sides tightly back and break the hairline with a few separated, curved brown points over the forehead. A broad amber band secures one high chestnut ponytail. Build it as a heavy taper with two or three split tips. A copper highlight follows the outer bend. The pale streaks in the portrait belong to the light. Keep the underlying hair brown.

**Build and equipment.** Draw an adult soldier with a compact rib cage, strong bare upper arms and a defined waist. The cropped blue-grey top catches a pale steel edge along its folds. Keep the orange neck trim, dark gloves, blue forearm protection, broad belt, baggy orange trousers with irregular dark tiger bands, knee guards and dark boots. A single domed blue shell with a small raised fitting sits on her left shoulder, on the viewer's right in a frontal view. Use this handedness consistently even if a game sprite flips. The opposite shoulder is bare. The cybernetics do not call for facial seams or a mechanical eye.

**Sword.** Slim, single-edged, slightly curved blade, compact guard, dark grip. Preserve the separate scabbard line at the waist. The flyer exaggerates the curve in perspective. Follow the ROM for the blade's thickness. A narrow pale edge against a darker steel plane reads better at this scale than a broad glow.

## What changes between sources

| Source | Use in Gold |
| --- | --- |
| [Capcom's 1994 Japanese flyer](https://flyers.arcade-museum.com/videogames/show/1896) · [front scan](https://flyers.arcade-museum.com/videogame-flyers/1/alien-vs-predator-01896-01.jpg) | Look left of the central Predator. The shoulder dome, exposed waist, belt pouches, patterned trousers and swept blade stay distinct even under blue light. Keep those shapes. Drop the poster's airbrushed highlights. |
| AvP select and opening | The select face establishes the hairline, cheek and brow. The opening shows how the ponytail hangs in one mass and how the cool top meets the warm trousers. Preserve these relationships under changes of light. |
| AvP fighting frames | Use for silhouette and weapon construction. The sprite compresses the face and brightens the orange for visibility. Give the face more space in Gold. |
| [Stock Gold endings](ending_art_profile.md) | Use Bison 02 for hard-edged metal, Charlie 01 for warm directional light and Ken 05 for relaxed expressions. Reduce the fringe to two readable points before sacrificing the shape of the eye. Keep shadows connected across the cheek. |
| [Saturn yacht evidence and guest sources](linn_arcade_script.md#4--shore-leave) | For shore leave, retain the ponytail and single shell. Interpret the small gold and olive patches as gold swimwear and a green shell. The stage cannot settle the garment seams or exact material. |

## Colour guide

Proposed Gold RGB444 ramps, light to dark. These are drawing choices informed by the references, not sampled Capcom palette entries. Share the deepest shadows. Allow one dominant light colour per scene.

| Material | Highlight → shadow |
| --- | --- |
| Warm skin | `#F0E0B0 #F0C090 #D09060 #A06040 #603040` |
| Chestnut hair | `#D09050 #905030 #603020 #402030 #201020` |
| Amber fastening and orange cloth | `#F0D080 #F0A030 #D07020 #904020 #502030` |
| Blue shell and guards | `#D0E0F0 #8090B0 #506090 #303060 #101030` |
| Pool shell | `#D0E0A0 #90B080 #507050 #304040 #102030` |

## Reusable character prompt

Draw adult Lt. Linn Kurosawa with warm angular cheeks, a short tapered chin, close dark brows over narrow brown eyes, separated forehead locks and one heavy chestnut ponytail tied high with amber. Give her strong bare upper arms and a single domed guard on her left shoulder. Keep the features compact and the skin planes clean. Use the supplied costume reference for this scene. Preserve the same hairline, jaw, shoulder side and apparent age across the set.

## Reference index

The [four prompts](linn_ending_prompts.md) use the following local files. Each number belongs to its folder. The flyer is a design cross-check and is linked above, outside the upload sets.

| File stem | Original and region in native pixels (x, y, width, height) |
| --- | --- |
| face · intro | [EXP-0127](../research/experiments/EXP-0127/README.md) boot captures 1900 (15,158,95,52) and 1300 (220,76,104,100) |
| uniform · blade (study only) | SRC-007 decoded frames 16F0F4 (44,32,72,96 on sheet 00) and 16F6D6 (1440,768,160,84 on sheet 00) |
| lab · dawn · guests · turn (study only) | Full Gold stills 0A-M. Bison-02, 03-Charlie-01, 01-Ken-05 and 04-Chun-Li-02 |
| pool | EXP-0100 kens2 (105,142,150,60) |

Run `bash tools/linn_references.sh` on macOS from the project root with the local ART-033 04DB3-D files, ART-028 03D2, ART-026 01D2 and ART-023 impact files, evidence, Gold stills, AvP set and FFmpeg available. The script decodes the ROM again and extracts 4× nearest-neighbour PNGs into `build/linn-shore-leave-selected/`. The F reference uses the RGB444 proof enlarged 4×. Folder 02 preserves the original ART-023 inputs in A, C, D, lab, AvP order. Its lab and identity sheets retain their original scales.
