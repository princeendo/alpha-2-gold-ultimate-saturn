# Stock Ending Art Style & Character Proportion Profile

This guide profiles the pixel-art rendering rules, colour science, framing
grammar, and character drawing proportions across all **86 curated stills** of
the **18 stock Arcade endings** (`ENDING00.PAK`–`ENDING11.PAK`, fighter IDs
`00`–`11`; IDs `12`–`1D` share those packs) on *Street Fighter Collection*
(USA, Disc 2, `SRC-001`, `T-1222H V1.000`), derived from the verified captures
and pack decodes of [EXP-0063](../research/experiments/EXP-0063/README.md),
[EXP-0072](../research/experiments/EXP-0072/README.md),
[EXP-0073](../research/experiments/EXP-0073/README.md),
[EXP-0076](../research/experiments/EXP-0076/README.md), and
[EXP-0077](../research/experiments/EXP-0077/README.md). Project-added Cammy
ending panels are excluded so every measurement reflects stock Capcom artwork.

---

## 1. Global Ending Art Style Profile

### Screen Layout, Window Grammar & Layer Compositing

- **Full-Screen Stage (`352 × 224` Saturn / `384 × 224` CPS-2):**
  - *Upper Stage (`rows 0–159`):* A deep royal-cobalt / midnight-indigo
    vertical-striped backdrop (`#3000F0` / `#3000E0` dithering to `#000020`
    curved top/bottom vignette arcs) surrounds a sharp-edged, unbordered
    **picture window** whose top edge is always anchored at **`y = 24`** and
    horizontally centered at `left = (352 - width) / 2` (exception: Rose's
    three `160 × 112` tarot stills sit `+2 px` right of center at `left = 98`).
  - *Lower Dialogue Plaque (`rows 160–223`):* A beveled slate-lavender metallic
    box displaying up to three lines of dialogue.
- **Window Aspect Ratio Census (86 Stills):**
  - `192 × 128` (`3:2`, **22** stills) — full-height dramatic medium/wide scenes (`M. Bison 03–04`, `Zangief 01–04`, `Sakura 04–06`).
  - `192 × 112` (`12:7`, **22** stills) — standard narrative two-shots and close-up busts (`M. Bison 01–02`, `Charlie 01–03, 05`, `Ken 02–05`).
  - `224 × 128` (`7:4`, **13** stills) — wide environmental drama and night vistas (`Akuma 01–08`, `Birdie 04`, `Dan 03`, `Sakura 01–03`).
  - `256 × 128` (`2:1`, **10** stills) — widescreen clashes and epic panoramas (`Ryu 01–03`, `Chun-Li 01`, `Adon 02–04`, `Guy 04`, `Gen 01–02`).
  - `160 × 112` (`10:7`, **5** stills) — tight psychological portraits and tarot reveals (`Ryu 05–06`, `Rose 04–06`).
  - `192 × 96` (`2:1`, **4** stills), `224 × 112` (`2:1`, **3** stills), `128 × 128` (`1:1`, **2** stills), `160 × 128` (`5:4`, **2** stills), and one each of `224 × 96`, `192 × 80`, and `128 × 112`.
- **4bpp Multi-Layer Hardware Composition:**
  - Pictures are composed from **VDP2 `16 × 16`-character 4bpp planes** (Pages
    2–4) plus **VDP1 4bpp sprite layout records** (`1–11` layers per still,
    median `3`), drawing from **`2–32` 16-colour CRAM banks** (median **`8`**:
    `4` on planes + `4` on sprites).
  - Individual `16 × 16` screen tiles average **`7` colours** (median); busy
    `16 × 16` tiles reach `17–26` colours strictly where a foreground sprite
    overlaps a separate background plane.
- **Pixel Aspect Ratio (`PAR`) Note for Artists:**
  - Every pixel count below is measured in **native `1:1` storage pixels**.
  - On a `4:3` CRT, Saturn `352 × 224` compresses horizontal width by `~4.5%`
    (`PAR ≈ 0.955`), while CPS-2 `384 × 224` compresses horizontal width by
    `12.5%` (`PAR = 7:8 = 0.875`). Author native tile/pixel art at the `1:1`
    ratios below; if painting high-resolution concept art intended to match a
    `4:3` arcade monitor before downsampling to `1:1` tiles, widen horizontal
    proportions by `~5%–12%` beforehand or keep `1:1` ratios when targeting
    square-pixel Saturn displays.

### Quantitative Colour, Linework & Shading Laws

| Metric Across All 86 Stock Stills | Min | Median | Max | Governing Rule |
| :--- | ---: | ---: | ---: | :--- |
| **Unique Colours per Still** | `10` | `49.5` | `101` | `71` of `86` stills (`83%`) use `64` or fewer total colours |
| **Channel Quantization (`RGB444`)** | `11` lvls | `16` lvls | `16` lvls | `85` of `86` stills use **100% multiples of `0x10`** (`#00, #10, ..., #F0`) |
| **Peak Highlight Luminance** | `165` | `240` | `255`* | **Peak white is `#F0F0F0` (`240`)**, never `#FFFFFF` (`*255` only in `Adon 02`'s `+15` flash) |
| **Pure Black (`#000000`) Share** | `0.0%` | `0.0%` | `0.7%` | **Pure `#000000` is avoided** (`84` of `86` stills contain zero `#000000` pixels) |
| **Darkest Pixel Luminance** | `0` | `22.5` | `71` | Darks are saturated indigos (`#101050`, `#001020`), maroons (`#500000`), or umbers (`#401000`) |
| **1 px vs. 2 px Dark Line Ratio** | `62.4%` | `76.8%` | `93.3%` | Crisp **`1 px` selective outlines**; wider darks are planar cast shadows |
| **Flat `2 × 2` Block Share** | `27.2%` | `50.6%` | `82.2%` | Clean cel-shaded flat colour massing (`mean horizontal run = 3.34 px`) |
| **Checkerboard `2 × 2` Dither** | `0.3%` | `4.25%` | `20.4%` | Figures are virtually undithered; `2 × 2` dither is reserved for skies, glows, and stone |
| **Mean HSV Saturation** | `0.17` | `0.47` | `0.83` | High-chroma character costumes balanced against muted slate/earth backdrops |

1. **Strict `RGB444` (`#X0Y0Z0`) Palette Grid:** Across all 86 stills, `1,261`
   of the `4,096` possible 12-bit colours appear. Every channel steps in
   increments of `0x10` up to `#F0F0F0`.
2. **Hue-Matched Selective Outlining ("Sel-Out") & Zero Pure Black:** Even
   pitch-black silhouettes (such as the unlit half of Ryu's face in
   `0A-M. Bison-03`) use tinted darks (`#001020`, `#101050`, `#101010`) rather
   than `#000000`. Character outlines match local material families: deep
   oxblood (`#500000`, `#700020`) on red cloth, dark umber/sienna (`#603020`,
   `#704010`, `#401000`) on skin, and slate-teal or midnight navy (`#304030`,
   `#204050`, `#102040`) on white gi or metal armor.
3. **3-to-5-Step Cel Ramps with Hue Shifting:** Surfaces use `4` discrete tones
   on average (`1` warm/icy highlight + `1` clean local base + `1–2` core form
   shadows + `1` crevice/outline shade), with razor-sharp shadow terminators
   and deliberate `1 px` manual anti-aliasing along high-contrast curves.
4. **Dither Restraint:** Skin, muscle, hair, and cloth folds use solid planar
   shapes. Ordered `2 × 2` checkerboard and horizontal-bar dithering appear
   almost exclusively in **sky gradients, sun/energy halos, radial bursts, and
   rough stone** (`Guy 01–04`, `Zangief 01–02`, `Dhalsim 02`, `Ryu 05–06`).
5. **Graphic *Alpha* Muscularity & Foreshortening:** Anatomy is sculpted into
   interlocking faceted planes (deltoids, pectorals, serratus, knuckles,
   quadriceps). Hands or fists thrust toward the camera swell to
   **`2.5×–3.3×` head size** (`M. Bison 01`, `Ken 02`, `Guy 01`, `Sakura 02`).

---

## 2. Master Character Profile: M. Bison (Dictator)

M. Bison appears in **11 stock stills across 7 endings**, forming a complete
multi-angle turnaround:

| Still | Window | Camera Angle & Pose | Primary Proportion Benchmark |
| :--- | :---: | :--- | :--- |
| `09-Rose-05` | `160 × 112` | Dead-front symmetrical bust, wrapped in cape, grinning | Orthographic front facial, cranial & cap proportions |
| `0A-M. Bison-02` | `192 × 112` | 3/4 left close-up portrait, wide open grin, foreground pauldron | 3/4 facial anatomy, teeth, ear, sideburn & pauldron dome |
| `03-Charlie-05` | `192 × 112` | 3/4 left close-up bust, clenched teeth, bare right hand raised | Stern expression, visor shadow mask & hand-to-head scale (`0.94:1`) |
| `02-Akuma-06` | `224 × 128` | 3/4 right bust inside the full moon, sinister grin | Mirrored 3/4 right cheek, jaw & emblem check |
| `04-Chun-Li-01` | `256 × 128` | Full-body standing figure on VTOL jet ramp, cape billowing | Standing head-to-toe ratio (`~6.8–7.1` heads) & greave/boot scale |
| `08-Birdie-01` | `192 × 112` | 3/4 front knees-up command stance, arms open, cape spread | Pauldron span (`5.1×` face W), chest, waist & thigh ratios |
| `08-Birdie-04` | `224 × 128` | Dead-front upper-torso silhouette behind green observation glass | Orthographic front pauldron span (`4.7×` face W) vs. scientist |
| `0B-Sagat-02` | `192 × 112` | Pure side profile, full body reclining in Shadaloo command chair | Profile cap overhang, ribcage depth, bracer & propped steel boot |
| `0A-M. Bison-01` | `192 × 112` | Extreme worm's-eye low-angle holding unconscious Ryu | Foreshortened power proportions (fist, belt buckle, thighs) |
| `03-Charlie-01/02` | `192 × 112` | Rear 3/4 over-the-shoulder foreground framing Charlie & gunship | Rear cap dome, high red stand-collar, nape & rear pauldron/cape |
| `09-Rose-01` | `224 × 112` | Extreme overhead plunging foreshortening (Psycho Crusher clash) | Top-down skull-emblem cap, roaring open jaws & bare clawing hands |

### A. Facial & Cranial Proportions (`FW = 1.00` Cheekbone Face Width, `HH = 1.00` Total Head + Cap Height)

Anchor drawings to the dead-front orthographic bust (`09-Rose-05`: **`FW = 44 px`**,
**`HH = 61 px`**) and the two 3/4 close-ups (`0A-M. Bison-02`: `FW = 50 px`,
`HH = 71 px`; `03-Charlie-05`: `FW = 49 px`, `HH = 70 px`):

#### Vertical Subdivisions (`HH = 100%` Top of Cap Crown → Bottom of Cleft Chin)

| Zone (Top → Bottom) | Front (`09-Rose-05`) | 3/4 (`0A-M. Bison-02`) | `% of HH` | Construction Rule |
| :--- | :---: | :---: | :---: | :--- |
| **1. Peaked Cap Crown** | `18 px` (`y=8..25`) | `22 px` (`y=13..34`) | **`30% – 31%`** | High flared saddle crown; skull-wing emblem occupies lower two-thirds |
| **2. Cap Band + Chin Cord** | `11 px` (`y=26..36`) | `11 px` (`y=35..45`) | **`16% – 18%`** | Rigid slate-teal band (`~13% HH`) + thin bronze/gold cord (`~4% HH`) with temple buttons |
| **3. Visor, Eyes & Nose** | `12 px` (`y=37..48`) | `15 px` (`y=46..60`) | **`20% – 21%`** | Curved glossy bill dips to nasal bridge; glowing eyes tuck directly under visor rim |
| **4. Crescent Grin / Mouth** | `9 px` (`y=49..57`) | `10 px` (`y=60..69`) | **`14% – 15%`** | Wide upward-curled grin exposing upper & lower teeth rows |
| **5. Anvil Jaw & Cleft Chin** | `11 px` (`y=58..68`) | `13 px` (`y=70..82`) | **`18%`** | Deep horizontal labiomental groove + tall, flat-bottomed, bilobed cleft chin |

- **Compressed Visible Face Ratio:** Because the cap crown, band, and curved
  visor occupy nearly **half (`48%`)** of `HH`, M. Bison's exposed skin face
  below the visor center is a **wide, compressed rectangle (`44 × 26–32 px`,
  width-to-height `~1.38 : 1`)**. Never give him an exposed forehead or an
  elongated nose/mid-face.

#### Horizontal Span Ratios (`FW = 1.00` Cheekbone Width = `44 px` in `09-Rose-05`)

- **Flared Cap Crown Max Width (`1.48 × FW`, `65 px`):** Pentagonal "bat-wing"
  saddle crown — rounded central dome flaring out to sharp lateral peaks (`0.24 FW`
  past each temple), then beveling inward at `45°` to meet the cap band.
- **Ear-to-Ear Outer Span (`1.36 × FW`, `60 px`):** Large, thick cartilaginous
  ears (`0.17 FW` wide × `0.28 HH` tall each) sit high (top at cap-band temple
  level, bottom at mid-cheek/visor-tip level), nearly matching the cap crown span.
- **Bull-Neck Muscle Cylinder (`1.23 × FW`, `54 px`):** **Wider than his skull!**
  Sternocleidomastoid and trapezius columns drop straight down from behind the
  ears into the high upturned red stand-collar (`2 px` silver inner piping).
- **Cheekbone & Cap Band Width (`1.00 × FW`, `44 px`):** Flush vertical walls.
- **Gonial Jaw-Corner Width (`0.91 × FW`, `40 px`):** Almost zero inward taper
  from cheekbones to jaw angles (`91%` width retention creates his heavy
  trapezoidal "anvil" jaw).
- **Visor (Bill) Width (`0.86 × FW`, `38 px`):** Glossy curved slate-teal bill
  casting a solid triangular shadow mask over the eyebrows and upper eyelids.
- **Winged Skull Emblem (`0.75 × FW × 0.15 HH`, `33 × 9 px`):** Brass/bone
  central skull (`0.18 FW` wide, two `1–2 px` dark eye sockets) flanked by
  three-tiered horizontal wings whose feather tips sweep upward.
- **Outer Eye Span (`0.73 × FW`, `32 px`; inner gap `0.50 FW`, `22 px`):**
  **Always pupil-less and iris-less** — solid glowing white/ice-cyan wedges
  (`#D0F0F0` / `#D0E0F0` edged with `#A0D0E0`) tilted **`~25°` upward-outward**
  directly under the visor rim, underscored by double/triple lower orbital bags.
  In his stern grimace (`03-Charlie-05`), the visor shadow hides the eyes completely.
- **Cropped Dark Sideburn Tabs:** Every 3/4 and profile close-up (`0A-02`,
  `03-05`, `02-06`, `0B-02`) shows a short, squared dark charcoal-green/black
  sideburn tab (`#203020` / `#304030`, `~0.10 FW × 0.13 HH`) between the ear
  and temple beneath the cap band, plus cropped dark hair at the nape.
- **Flat Cleft-Chin Shelf (`0.73 × FW`, `32 px`):** Broad flat chin plateau
  split vertically at dead center by a deep cleft dimple, separated from the
  lower lip by a heavy horizontal shadow groove.
- **Mouth & Teeth (`0.59 × FW` front / `0.70 × FW` 3/4 laugh / `0.35 × FW` stern):**
  In his trademark grin, mouth corners hook sharply upward into deep
  parenthesis-shaped nasolabial creases `( )`, exposing both upper and lower
  teeth shaded in **cool cyan-slate (`#D0F0F0 → #A0D0E0 → #709080`)**, never brown.
- **Blunt Pugged/Hooked Nose (`0.18 × FW` front, `8 px`):** Compact bridge
  emerging just below the visor tip with a broad, slightly overhanging bulbous
  tip and flared nostrils pressed close above the upper lip.

### B. Full-Frame, Musculature & Armor Proportions

| Body / Armor Span | Source Measurement | Ratio to Face (`FW`) | Ratio to Head+Cap (`HH`) | Structural Rule |
| :--- | :--- | :---: | :---: | :--- |
| **Standing Full Height** | `46 px` (`04-Chun-Li-01`, `HH=7 px`) | `~9.5 × FW` | **`6.8 – 7.1 × HH`** | `~7.5` anatomical heads tall; dense powerhouse build |
| **Outer Pauldron Span** | `56 px` (`08-01`), `47 px` (`08-04`) | **`4.7 – 5.1 × FW`** | **`3.6 – 3.7 × HH`** | Shoulder armor spans **~5 face-widths** (`1.8×` wider than normal human) |
| **Single Pauldron Width** | `20–25 px` (`08-Birdie-01`) | **`1.8 – 2.2 × FW`** | **`1.3 – 1.6 × HH`** | Three-segment curved silver dome; crests at **ear / cap-band level** |
| **Visible Neck Gap** | `0 px` (`04-01`, `08-01`, `08-04`) | **`0.0 × FW`** | **`0.0 × HH`** | Head sinks between shoulder pads with zero vertical neck gap |
| **Pectoral Chest Width** | `31 px` (`08-Birdie-01`) | **`2.8 × FW`** | **`2.1 × HH`** | Deep barrel ribcage divided by central vertical silver chest strap/piping |
| **Waist / Belt Width** | `26 px` (`08-Birdie-01`) | **`2.4 × FW`** | **`1.7 × HH`** | **Chest-to-waist `1.19 : 1`** — thick powerlifter core, not wasp-waisted |
| **Flared Tunic Tassets** | `37 px` (`08-01`), `20 px` (`04-01`) | **`2.9 – 3.4 × FW`** | **`2.5 × HH`** | Split pleated skirt below high dark-teal belt & rectangular brass buckle |
| **Single Thigh Width** | `21 px` (`08-Birdie-01`) | **`1.9 – 2.0 × FW`** | **`1.4 × HH`** | Each quadriceps cylinder is **twice as wide as his face** (`3.0×` in low-angle `0A-01`) |
| **Forearm Wrist-Bracer W** | `10–12 px` (`08-01`, `0B-02`) | **`0.95 – 1.1 × FW`** | **`0.75 × HH`** | Cylindrical metallic wrist-guards nearly as wide as his head |
| **Bare Hand Span** | `66 px` (`03-Charlie-05`, `HH=70 px`) | **`1.35 × FW`** | **`0.94 × HH`** | **Hands are bare skin (never gloved!)** with thick blunt fingers |
| **Armored Shin-Guard W** | `7–8 px` (`04-Chun-Li-01`, `FW=6 px`) | **`1.1 – 1.3 × FW`** | **`1.0 – 1.1 × HH`** | Cylindrical silver greaves + flared knee-cops + steel boots (`43%` of height) |
| **Billowing Cape Span** | `96 px` (`04-Chun-Li-01`, `H=46 px`) | `~16 × FW` | **`~13.7 × HH`** | Up to **`2.1×` full body height** when airborne; throat clasp fastening |

### C. M. Bison Verified `RGB444` Colour Ramps

- **Crimson Tunic & Cap:**
  - *Shadaloo Lab (`0A-02`):* `#E03040` → `#D02030` → `#B02030` → `#901020` → `#700020`.
  - *Warm Helipad (`03-05`):* `#F05030` → `#E03000` → `#C02000` → `#900000` → `#700000`.
  - *Dramatic Teal Shadow (`09-05`):* `#A00030` → `#700020` → `#500000` → `#001020`.
- **Skin & Facial Flesh:**
  - *Shadaloo Lab (`0A-02`):* `#E0C0B0` → `#C09090` → `#A07070` → `#805050` → `#704010`.
  - *Warm Helipad (`03-05`):* `#E0B070` → `#B09050` → `#907030` → `#705020` → `#604020`.
  - *Dramatic Teal Shadow (`09-05`):* `#D0C0B0` → `#B09080` → `#907060` → `#705040` → `#603020`.
- **Silver Pauldrons, Bracers, Greaves, Cap Band & Visor:**
  - *Neutral/Olive Metal (`0A-02`, `04-01`):* `#D0E0F0` → `#A0C0B0` → `#709080` → `#507060` → `#305040` → `#304030`.
  - *High-Altitude Cool Sky (`08-01`):* `#F0E0E0` → `#C0D0E0` → `#90A0D0` → `#6080C0` → `#4060A0` → `#204080`.
- **Cape:** `#6090A0` → `#407080` → `#205060` → `#104050` → `#003040` → `#001020` (`09-05`), or `#709080` → `#507060` → `#305040` → `#203020` (`03-01`, `04-01`).
- **Eyes, Teeth & Brass Skull Emblem:** `#D0F0F0` → `#A0D0E0` (eyes/teeth); `#F0E090` → `#E0B070` → `#907030` → `#704010` (brass insignia & chin cord).

---

## 3. All Playable Fighters & Supporting Cast Profiles

### Roster Somatotype Scale

1. **Colossal Titan (`7.5–8.5` heads, shoulders `5.0–6.2 × FW`):** `Zangief` (`~6.2 × FW` traps/delts, widest upper body), `Birdie` (`~5.8 × FW` hunched mass), `Sagat` (`~8.5` heads tall, lean-massive `4.8 × FW`), `E. Honda`, `Mike Haggar`, `Balrog`.
2. **Armored Powerhouse (`6.8–7.3` heads, shoulders `4.2–5.1 × FW` w/ armor):** `M. Bison`, `Sodom`.
3. **Heroic Martial Artist (`6.8–7.2` heads, shoulders `3.4–3.9 × FW`):** `Akuma` (`3.9 × FW`, stockiest), `Charlie` (`3.8 × FW`), `Rolento` (`3.7 × FW`), `Ryu` (`3.6 × FW`), `Dan` (`3.6 × FW`), `Zeku` (`3.6 × FW`), `Ken` (`3.5 × FW`), `Gouken`.
4. **Wiry / Sinewy Striker (`7.0–7.5` heads, shoulders `3.0–3.4 × FW`):** `Adon`, `Guy`, `Dhalsim` (hollowed ribs + elastic limbs), `Gen`, `Vega`.
5. **Athletic / Statuesque Heroine (`6.5–7.0` heads, shoulders `2.6–2.8 × FW`):** `Chun-Li` (`1.7 × FW` sprinter thighs), `Rose` (`0.58 × FW` pointed chin, sculpted geometric hair), `Eliza`.
6. **Youthful High-Schooler (`5.8–6.2` heads, shoulders `2.3–2.5 × FW`):** `Sakura`, `Kei Chitose` (larger `1.6×` vertical anime eye height, rounder `0.68 × FW` jaw).

### Playable Fighter Reference Table (`00`–`11`)

| ID & Fighter | Appearances Across All Endings | Key Facial, Hair & Frame Proportions | Core `RGB444` Costume & Skin Ramps |
| :--- | :--- | :--- | :--- |
| **`00` Ryu** | `Ryu 01–06`, `Ken 01,03,04`, `Akuma 07`, `Bison 01–04`, `Sagat 01`, `Sakura 01–03`, `Dhalsim 02` (19 stills) | `~7.0` heads, `3.6× FW` shoulders, jaw `0.80× FW`; notched V-brows overlapping white headband (red ribbon in `Ryu 05–06`, `Ken 03–04`); two forehead hair spikes | Gi `#D0F0E0 → #B0C0B0 → #809080 → #506050`; gloves `#D02020 → #900000`; skin `#F0C090 → #D08060 → #B06040 → #703010` |
| **`01` Ken** | `Ken 01–05` (5 stills) | `~7.0` heads, `3.5× FW` shoulders, leaner `0.78× FW` jaw; dark bushy brows contrasting waist-length golden hair (red ribbon in `01`, loose in `02–05`) | Gi `#F05010 → #C00000 → #A00000 → #600000`; hair `#F0D020 → #E09000 → #C08040 → #805010` (`05`: grey tank & black shorts) |
| **`02` Akuma** | `Akuma 01–08`, `Ryu 01–03`, `Adon 06`, `Gen 01–02` (13 stills) | `~6.8` heads, dense `3.9× FW` shoulders; browless protruding ridge, pinpoint red pupils in dark sockets, broad lion nose, `0.62× FW` bared teeth, vertical red topknot | Gi `#505070 → #303040 → #202030 → #101010`; beads `#803000 → #401000` (`天` kanji in `Ryu 02`); aura `#C01060 / #A000F0`; skin `#C06030 → #802000` |
| **`03` Charlie** | `Charlie 01, 02, 04` (3 stills) | `~7.2` heads, `3.8× FW` shoulders, square `0.82× FW` jaw; opaque white-lens round glasses (`#F0F0F0`), horizontal cantilevered blonde forelock (`0.9× FW` overhang) + thin vertical strand | Vest `#F0B030 → #D07020 → #905010` (6 buttons, high collar); cargo pants `#206040 → #004020 → #002020` |
| **`04` Chun-Li** | `Chun-Li 01–04`, `Dhalsim 02` (5 stills) | `~6.8` heads, `2.7× FW` shoulders, `1.7× FW` muscular thighs, `0.65× FW` oval-heart jaw; twin *odango* buns (gold brocade in `01–02`, woven brown w/ yellow ribbons in `03–04`) | *Alpha* suit `#0090F0 → #0040E0 → #0020A0` + `#F0E000` trim; Interpol suit (`03–04`) `#B0B0D0 → #8080A0 → #606080` |
| **`05` Adon** | `Adon 01–03, 05–06` (5 stills) | `~7.2` heads, sinewy hunched build; sharp pointed wedge chin, prominent hooked aquiline nose, wide toothy sneer, `1.8×` head-length swept flame-orange hair spikes + *mongkol* | Trunks `#6060A0 → #404080` w/ `#E0B000` trim; hair `#F06050 → #B03040 → #901030`; skin `#F0C090 → #D08060 → #A05030` |
| **`06` Sodom** | `Sodom 01–03` (3 stills) | `~7.2` heads, `4.2×` helmet-width wrestler frame; gold-trimmed blue *kabuto* w/ asymmetrical gold crescent crest + light-blue bulbous-nosed *tengu* mask revealing eyes & teeth | Helmet `#0070F0 → #0040E0 → #002090`; gold `#F0C000 → #B07000`; red *mawashi* (`02`) `#D03020 → #801010` (`01` orange haori) |
| **`07` Guy** | `Guy 01–04` (4 stills) | `~7.2` heads, `3.3× FW` athletic ninja frame; stoic `0.76× FW` jaw, diagonal cheek shadow, spiky center-parted brown hair with `1 px` loose forehead strands | Gi `#F06000 → #D03000 → #A00000` w/ white trim; olive wraps/obi `#C0C050 → #A09030 → #807010`; red/white sneakers |
| **`08` Birdie** | `Birdie 01–04` (4 stills) | `~7.8` heads, `5.8× FW` hunched titan traps, `2.4× FW` biceps; small head, flared blonde sideburn wings, left-temple red heart tattoo, tall blade mohawk (frazzled green zig-zags in `04`) | Biker vest w/ shoulder fins `#508070 → #305050 → #102020`; jeans `#6080C0 → #406080`; skin `#E0B080 → #D09060 → #B07040` |
| **`09` Rose** | `Rose 01–04, 06` (5 stills) | `~7.0` heads, `2.7× FW` shoulders, `0.58× FW` diamond chin; green zig-zag forehead sigil, gold key earrings, geometric wing-spiked violet hair (`02`: blue bath-towel turban) | Tarot gown (`03–06`) `#E05070 → #A03040 → #702030` + gold choker; hair `#E0C0F0 → #C080F0 → #905080`; skin `#F0E0E0 → #F0C0B0` |
| **`0B` Sagat** | `Sagat 01–04` (+ poster `Adon 05`) | `~8.5` heads, towering `4.8× FW` V-torso, `0.88× FW` square jaw, `1.15× FW` neck; bald dome, right-eye black patch w/ diagonal strap, blank white left eye | Trunks (`03–04`) `#4050D0 → #202090` + red band (`02`: white tank & olive cargos); skin `#F0D080 → #D0B070 → #907040` |
| **`0C` Dan** | `Dan 01–03` (3 stills) | `~7.0` heads, `3.6× FW` shoulders, long `0.83× FW` square/cleft chin; low brown ponytail + high arched `1 px` *ahoge* forehead strand (+ white headband in `03`) | Pink gi `#F090A0 → #E06070 → #C03040` over `#101010` black undershirt; brown gloves `#A05030 → #501000` |
| **`0D` Sakura** | `Sakura 01–06` (6 stills) | `~6.0` heads, `2.4× FW` shoulders, soft `0.68× FW` jaw; large round amber eyes, choppy brown bob over white headband | Sailor blouse `#F0F0F0 → #A0B0B0`; navy skirt/collar `#3030A0 → #101060`; yellow scarf; red gloves/tee `#E03020 → #A01010` |
| **`0E` Rolento** | `Rolento 02, 03, 06` (3 stills) | `~7.2` heads, `3.7× FW` vascular arms; tilted red beret w/ badge, blank white eyes, diagonal brow-to-cheek scar, manic wide grin / open laugh | Yellow uniform `#F0E000 → #E0A000 → #B06030`; beret `#D02020 → #A02020` (+ red scarf `06`); green grenades & baton `#007050` |
| **`0F` Dhalsim** | `Dhalsim 01–04` (4 stills) | `~7.3` heads, `3.4× FW` bony shoulders, hollowed costal ribs, elastic limbs (`02`); shaved head w/ 3 red forehead & cheek stripes, blank white eyes, 3-skull necklace, hoop earrings | Saffron sash/trunks `#E0C000 → #908000 → #605000`; white bangles; mahogany skin `#D09060 → #904020 → #703010` |
| **`10` Zangief** | `Zangief 01–04` (4 stills) | `~8.0` heads, `6.2× FW` mountainous traps/delts, `1.8× FW` scarred forearms; brown rectangular mohawk pad, full beard & W-shaped chest hair | Red briefs & red/gold bands (`04`: fur-trimmed USSR hammer-and-sickle cape); pale skin `#F0F0C0 → #F0D090 → #B07040` |
| **`11` Gen** | `Gen 01–04` (4 stills) | `~7.0` heads, `3.3× FW` robed frame; high forehead, swept silver-white hair, blank white eye slits, gaunt cheeks, pointed white beard (blood-stained `#E02020` in `04`) | Violet *changshan* `#A000F0 → #8000D0 → #6000B0 → #400090`, grey-blue cuffs, crimson sash `#C01050` |

### Supporting & Cameo Cast Summary (14 Characters)

- **Four Heavenly Kings & Classic Cameos:** **Balrog** (`0B-Sagat-02`: `5.0× FW` titan in profile, notched hairline, white A-shirt, olive cargos, `#E00000` boxing gloves); **Vega** (`0B-Sagat-02`: slender masked matador behind Bison, `#E0F0F0` mask, long `#F0D080` blonde hair, shoulder-snake tattoo); **E. Honda** (`06-Sodom-02/03`: topknot, red *kumadori* face stripes, black *mawashi*, with a second *rikishi* and purple-robed *gyoji*); **Mike Haggar** (`0E-Rolento-04/05`: `1.1×` head-thick biceps in rolled white dress shirt, brown walrus mustache, Metro City Mayor's desk).
- **Masters & Rivals:** **Gouken** (`02-Akuma-01,02,05`: bald crown w/ white hair fringe & wedge beard, `#A000F0` violet robe); **Master Zeku** (`07-Guy-03/04`: `3.6× FW` crossed arms, waist-length spiky brown mane, `#608050 → #204020` olive ninja gi).
- **Friends, Family & Dignitaries:** **Eliza** (`01-Ken-05`: high wavy `#F0D020` ponytail w/ pink tie, `#2090F0` crop top & denim shorts); **Kei Chitose** (`0D-Sakura-05/06`: matching `~6.0`-head schoolgirl, long brown hair w/ pink headband, *sailor fuku*); **Sally & Baby Datta** (`0F-Dhalsim-04`: side-braided dark hair, closed-eye smile, hoop earrings, `#F08010` sari, swaddled infant); **Mikhail Gorbachev & KGB Guards** (`10-Zangief-02/03`: forehead birthmark, fur-collared `#7070A0` coat, flanked by two sunglass-wearing *ushanka* guards); **Interpol Chief** (`04-Chun-Li-03`: bald, white glasses & walrus mustache, brown suit behind world-map desk).
- **Shadaloo, Military & Dojo Extras:** **Shadaloo Scientist** (`0A-Bison-02`, `08-Birdie-04`: `0.55×` Bison's width, bald dome w/ white side tufts, hooked nose, lab coat); **Corrupt Military Officer** (`03-Charlie-05`: olive beret, green fatigues, shoulder holster & rifle); **Adon's Student** (`05-Adon-05`: buzz-cut, lavender tee); **Saikyo Students & Go Hibiki Sign** (`0C-Dan-02/03`).

---

## 4. CPS-2 *Street Fighter Alpha 1* (`SRC-005`) Ending Dispatch Lead

The parent CPS-2 set `sfa.zip` (*Street Fighter Alpha: Warriors' Dreams*, Europe
`950727`, cataloged as `SRC-005` in [references/README.md](../references/README.md))
verified clean in MAME 0.289 (`384 × 224 @ 59.637405 Hz`). Static disassembly of
its decrypted 68000 opcode space (`A5 = 0xFF8000`) locates its ending dispatcher
used in ART-009:

- **Gameplay & Ending State Words:** `$0(a5)` (`0xFF8000`) = `0x0002`, `$4(a5)`
  (`0xFF8004`) = `0x000A` (`0x019F2C`, set by post-clear `0x005792`), `$8(a5)`
  (`0xFF8008`) = sub-step (`0x0000` setup `0x01A020`, `0x0002` per-fighter jump
  `0x01A0E8`).
- **Fighter & Match Fields:** P1/P2 life words `0xFF8440` / `0xFF8840`; P1/P2
  fighter IDs `0xFF84A2` / `0xFF88A2`; round timer seconds `0xFFAE09` (frames
  `0xFFAE0A`); winning fighter ID for ending `0xFFAE30` (`$2e30(a5)`, `00`–`0C`,
  overridden to `0x0D` when dramatic-battle flag `0xFF81BF` is non-zero).
- **13 Character Ending Routines (`0x01A0F8`):** `00` Ryu `0x0499A4`, `01` Ken
  `0x049D92`, `02` Akuma `0x04A1A0`, `03` Charlie `0x04A3F0`, `04` Chun-Li
  `0x04AA78`, `05` Adon `0x04AFE4`, `06` Sodom `0x04B3F6`, `07` Guy `0x04B74A`,
  `08` Birdie `0x04BA54`, `09` Rose `0x04BDBA`, `0A` M. Bison `0x04C264`,
  `0B` Sagat `0x04C452`, `0C` Dan `0x04C950` (plus `0D` at `0x01A0F8 + 0x34`).

## 5. Arcade comparison

[EXP-0078](../research/experiments/EXP-0078/README.md) sampled all 13
European Alpha endings and Dramatic Battle. **Bison's 0A scene shows Rose.**
The 224 × 128 window at (80,16) pans up from her fallen body to Bison's
raised hand and blue flame. His cap, cape and foreshortened arm are useful
references. No Cammy appears in the 1,253 consecutive frames through the
fighter sequence. Slot 0D (pointer 0x0548B2) shows Ken and Ryu on a thank-you
card with a coming-soon banner.

### Translating Alpha 2 art to Saturn

- Work in native pixels. CPS-2's 384 × 224 raster at 7:8 pixel aspect
  displays as 336 × 224. Apply that correction to previews only. In the
  352 × 224 Saturn raster, the centre moves from x=192 to 176. The arcade
  search used each Saturn crop's original dimensions. 84 of 86 selected
  crops start at y=16 against Saturn y=24. Ryu 05 and 06 scored best at y=8.
- In each region **47 of 86** selected crops reproduce every Saturn pixel
  after dropping the low nibble of each arcade channel. For those pairs a
  level n gives 17n in MAME and 16n in the Saturn still. For example, a
  full highlight is #FFFFFF versus #F0F0F0. This accounts for the brighter
  appearance of Bison 01 and 02 without changing a single channel
  value inferred from the high nibble.
- Keep effects separate from base colours. Guy 04's bright impact flash
  raises the mean channel level from 182.8 on Saturn to 215.1 in the
  selected arcade frame. Bison 03–04 combine a body, a blue tint and
  a changing face overlay. The sampled composites differ even after
  quantization. Avoid deriving a fixed blend ratio from unmatched phases.
- Asia and Japan give identical RGB crops for 85 selected pairs despite
  different dialogue. Zangief 04 selects different moments in the snow
  (5560 and 4920). The observed difference does not establish a regional
  redraw. See [per-still measurements](../research/experiments/EXP-0078/matches.csv).

### Consecutive-frame follow-up

[EXP-0079](../research/experiments/EXP-0079/README.md) resolves the earlier
sampling limitations. **63/86** match at native RGB444 in both sets without
moving a layer. Of the remaining 23, ten involve animated layers, four
are palette differences, four are reproducible by placement alone, two
include the arcade border and two differ by isolated edge pixels. The
one confirmed background edit fills 66 pixels between Rolento and the
tank in 06. See [all 39 comparisons](../research/experiments/EXP-0079/results.csv).

For Bison 03 and 04, preserve the drawing. All 28 tiles of the affected
body object occur in arcade graphics. The same six palette entries explain
the full 436-pixel discrepancy in both stills. Guy 04 matches at frame
4585 with the fighters one pixel lower. The earlier bright flash came
from frame selection. Even Zangief 04 has identical regional RGB444 crops
once the snow is aligned between arcade sets.

### Four residuals resolved

[EXP-0080](../research/experiments/EXP-0080/README.md) accounts for all
four cases in both arcade regions. Adon 03 uses the same debris one
pixel lower with the first fragment mirrored. Birdie 02 differs only
in its speed lines. Ken 02 has three isolated Saturn foreground dots
where arcade shows the lower layer. Sodom 01 has the same transparent
hole in both foregrounds, revealing Saturn yellow versus arcade black.
These reconstructions leave the unadjusted 63/86 count unchanged.
