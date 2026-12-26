# Steel: what can be kept from the prototype

Compared 26 December 2026: `benchmarks/references/Plate/03 Steel.png` against the prototype set in `models/`
(`models/review/steel_armor.jpg`). This is the modeling thread's own reading. The build brief wins where they differ.

## Result

No visible metal piece is good enough to keep. The cloth layer, glove and tools can be kept or adapted.
The prototype stays untouched in `models/`; new work goes in `benchmarks/`.

| Part | Reference | Prototype | Decision |
|---|---|---|---|
| Helmet | Pointed crown, center ridge front to back, angled brow over a V-shaped eye slit, pointed face plate, side hinges, flared neck guard | Smooth dome, flat band visor, straight skirt | Rebuild |
| Collar | Standing two-tier gorget with a rolled rim, joined to the chest | Plain funnel | Rebuild |
| Breastplate | Center ridge, chest plate ending in a V, blue band under it, shaped waist with side flutes | Barrel with three waist bands and a stuck-on chevron | Rebuild |
| Backplate | Same construction and V as the front, with a spine ridge | Blank | Rebuild |
| Shoulders | Three overlapping plates with raised rims and pointed lower edges | Round cap and two sleeve bands | Rebuild |
| Upper arm | Mail | Blue cloth sleeve | Keep the sleeve surface; mail goes in the texture |
| Forearm | Long fitted plate, flared pointed elbow edge, center ridge, wrist ring | Three short bands | Rebuild |
| Gloves | Dark glove with a shaped hand plate and finger plates | Good glove, square hand plate | Keep the glove, rebuild the plates |
| Belt | Blue belt, framed buckle | None, the waist is banded | New |
| Hip plates | Three rows of overlapping angled plates each side, long blue-faced panels with metal borders, split mail panel in front | One band and one hip plate | Rebuild |
| Rear hips | Rows continue round the back to a pointed center plate | Open | New |
| Thighs | Mail, visible below the panels | Large thigh plates | Drop the thigh plates; keep the trouser surface |
| Knees | Four-sided pointed cap with a raised rim, strap plate behind | Round banded cap | Rebuild |
| Shins | Fitted, pointed top, center ridge, calf plate behind | Flat open tube | Rebuild |
| Feet | Ankle plate, layered foot plates, ridged toe cap, heel plate, low sole | Two straps over a slipper, bare ankle | Rebuild; the sole outline may be usable |

## Tools

Keep: body measuring, shirt and trousers, glove, skin clearing, posed previews, export and audit.

Not good enough: rings and bands wrapped round the body (`waist_ring`, `ring`, `round_cap`). They are why every
set shares the same stacked-tube look. Needed instead: plates drawn as an outline on the body, with a ridge or
crease, a pointed or curved edge, a raised rim and real thickness, each on a single bone.

Checks: still previews missed two collar flaws that the character thread's motion test showed. New geometry is checked in
that test (`tools/char/lab/lab_run.mjs worn`), not only in stills.

## Fitting limits that change the design (`integration/BENCHMARK_LIMITS.md`)

- Every plate follows one bone at full weight. The prototype's shoulder caps and hip plates used blends, so they stretch.
- Shoulders: top plate on the shoulder, lower two on the upper arm, 4 cm overlap.
- Knee cap at most 3.5 cm past the joint. The reference cap reaches lower than that, so it needs a test.
- Collar at least 3.5 cm clear at the front and sides, or a soft mail neck inside it.
- The front mail panel splits down the middle. The reference already shows that split.
- Rear hip rows need 12 cm of overlap in total.

## Where the sheet needs a decision

- **Shoulders:** the top plate has its high edge close to the neck. That may hit the helmet when an arm is raised, so it may need lowering.
- **Rear center plate:** it is rigid and hangs below the seat. It will lift away from the body in a crouch.
- **Rear thighs and knees:** only a strap plate covers the back of the knee, with mail above it. I read this as intended, not as missing armor.
- **Chest mark:** a small square spiral. It resembles a letter. I suggest leaving it to the texture until its meaning is settled.
- **Female:** same plates on the female body with a narrower waist, no separate chest shapes. I would follow that.
