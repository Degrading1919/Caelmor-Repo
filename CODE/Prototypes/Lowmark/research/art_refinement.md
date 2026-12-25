# Art refinement pass 1 (Director playthrough notes, 24 December 2026)

Source: the Creative Director's 12/24 playthrough notes. Each fix below records
the RuneScape reference checked first (pre-EoC RuneScape is the primary
gameplay reference; the OSRS wiki is used for conventions). Structure and feel
only: no RuneScape content, art, names or words are used.

## A. In-game viewer (`tools/eye.mjs`, `tools/eye-mcp.mjs`)

Director: "build a backend mechanism so that you are able to take in-game
screenshots and actually view what you're creating to refine. Likely
establishing an MCP that allows you to actually view and play the game."
A persistent Playwright session against a running host, driven by commands
(open, goto, plate, camera, click, rightclick, hover, menu, key, type, wait,
shot, state, eval, quit), and a dependency-free stdio MCP server exposing the
same commands, with screenshots returned as images. Usage is in FRAMEWORK.md,
"In-game viewer".

## B1. Browser menu over the game's right-click menu

Reference: OSRS wiki, "Choose Option" (oldschool.runescape.wiki/w/Choose_Option):
right-click opens the game's own option list and nothing else.
Cause: Windows fires `contextmenu` on mouse-up, after the game has opened its
menu under the cursor, so the event landed on the menu element (not the
canvas, which already suppressed it). Fix: one capturing `contextmenu`
listener on the window suppresses the browser menu everywhere except text
fields (`core/app.js`).

## B2. Loading bar running backwards

Reference: RuneScape's loading bar only ever fills forward. Cause: the
streaming share is `1 - left / peak` of a queue that refills as the land
streams in, so the raw value can drop. Fix: the bar holds its furthest point
(`core/ui/front.js progress`, now part of the new front screens).

## B3. Walking under the dock ("Crestbridge")

The pier described (wooden deck, boats moored either side, crates, casks, rope
coils, bollards, a hole showing water) is the **Brookhollow quay**
(`locations/brookhollow/quay.js`, town frame u -4..4, v 62..85). Crestbridge
is only named in dialogue (Wynn's grain comes from there); it is not a built
place. Cause: the host walk rect covers the deck, but the client had no walk
floor for it, so the player walked on the drowned ground under the boards and
the camera clip (which removes what lies between the lens and the player) cut
a rectangular hole through the deck to show them. Fix: a `seat()` hook on the
deck with the same plank top and ramp as `quay.js`
(`locations/brookhollow/location.js`). The player now walks on the boards at
the deck height and the hole is gone. Reference: RuneScape piers are walked on
their planks (the player stands on the deck height).

## B4. Hover highlight: outline the object, not a ring on the ground

Reference: RS3 Interface settings, "Show object/NPC highlighting" (the hovered
entity's own silhouette is edged); the OSRS idiom (hover/mouseover outline) is
the same edge around the model. Fix (`core/feedback.js`): an inverted-hull
outline. Every mesh of the hovered figure or creature gets a child mesh that
shares its geometry, drawn just behind its surface and pushed out along its
normals by a fixed screen width (about 2 px, a slight pulse), so only a rim
shows around the shape. Normals that face inward (open cloth) are turned out
from the part's middle. Props built into a location's merged meshes are
outlined where those meshes lie inside the prop's pick cylinder. One shared
material and program, no new buffers. Colours: gold for things, pale yellow
for people, red for enemies. The ground ring stays only for a marked zone with
nothing drawn to outline; the destination ring, the carry drop zone and the
loads to lift keep their rings.

## B5. Wielded weapon not shown

Reference: OSRS wiki, "Worn Equipment" (oldschool.runescape.wiki/w/Worn_Equipment):
the item in the weapon slot is always shown in the character's hand. Fix:
`core/wield.js` builds a small model by item family (hatchet and axes, knife,
bow) from the shared finishes and attaches it to the right fist (the rig's
right Cuff group). Re-attached after re-dressing. This player's item comes
from the view (`gear.main_hand`); peers' from a 4th entry in `pl` (additive;
the host resends a peer's entry when their main-hand item changes,
`Host/Host.cs`). Verified in co-op: a second client sees the first player's
hatchet.

## B6. Quest combat XP: no "Quest XP to" choice (Director-directed change)

Director, 12/24: "Quest xp goes to should not be an option. The quest should
specify which skills get XP usually based on the actions the quest requires."
Reference: OSRS quest rewards (the quest guide's Rewards section) name the
skills that receive XP. The approved rule that no quest may require a
particular combat discipline stands, so a quest's "combat" XP now goes to the
discipline(s) the player actually fought with during that quest: damage dealt
per style skill while the quest is active, split in proportion (largest
remainder, whole amounts), with Vitality's share on top as before. A quest with
no fighting pays the wielded weapon's style skill. The journal lists it as
"4,800 combat XP (in the skill you fight with)".

* Systems: `GameplayProgression.CombatQuestSplit` (additive hook; null falls
  back to `CombatQuestSkill`).
* Host: `Resident.QuestFight` (quest id -> skill id -> damage) recorded in
  `CombatXp`, saved additively in extras as `questFight`; the old `questSkill`
  field is still read from older saves and ignored; the `questskill` op and the
  `qskill` view field are gone.
* Client: the selector and its tooltip are removed from Combat options
  (`core/ui/gear.js`), the journal line reworded (`core/ui/hud.js`).
* Schema: the `xpRewards[].skill` description for "combat" now states the rule.
  Content unchanged (stable ids).

## C. Interface material and item icons from 3D (art pass 2)

Director, 12/24: "The inventory and minimap and everything need more artistic
design and less SVG perfect styling", "The inventory Icons also need more
detail", "Where practical, generate inventory icons from the corresponding 3D
assets", and "All interface artwork ... should have a cohesive, distinctive
Caelmor aesthetic."

### RuneScape research (feel and convention only)

- OSRS wiki, "Interface" (https://oldschool.runescape.wiki/w/Interface). The
  game frame is a control panel of icon tabs ("stones") around the side
  panel, a minimap with the compass at its top left (click to face north),
  and orbs beside it for hitpoints and run energy (click the run orb to
  toggle). The page names stone styles for the side stones and buttons but
  does not describe the art, so the look below is Caelmor's.
- OSRS wiki, "Items", Characteristics (https://oldschool.runescape.wiki/w/Items).
  Each item has a 36 x 32 inventory icon, "generated from the 3-dimensional
  model used when the item is dropped on the floor". The outline and shadow
  vary between interfaces.
- OSRS wiki, "Stackable items" (https://oldschool.runescape.wiki/w/Stackable_items).
  Stack numbers are yellow up to 99,999, white with K up to 9,999,999, and
  green with M above that.

Kept: the structure (tab stones over a side panel, a framed round minimap
with the compass on its rim, bezelled orbs, icons rendered from the item's
model with a dark outline and a shadow, stack numbers top left in those three
colours). Not used: RuneScape art, sprites, palettes, fonts or layouts. Every
texture and model here is procedural and Caelmor's own.

### Material language (`core/ui/hudart.js`, `core/ui/style.js`)

Weathered river oak, dark fieldstone, bronze gone green at the rivets, and
vellum. These are the same family as the front screens' oak, bronze and
parchment (`front_style.js`), so the title and the game read as one piece.
Every surface is painted once at start from seeded noise into canvases,
encoded off the main thread to blob URLs, and published as `--h-*` CSS
images. The work is one surface per task, about 30 jobs, each a few tens of
milliseconds, and nothing runs per frame.

- **Frames.** Fieldstone field, an oak band with a lit bevel, chipped outer
  edge, mitred corners and a bronze bead (9-slice `border-image`, drawn
  *outside* the box, so no panel changes size), and four bronze corner
  brackets. Each bracket is painted from its own seed: hammer marks,
  verdigris, bevel and proud rivets. Inner pages are vellum only.
- **Tab stones.** Six irregular stones, each with its own chamfers and grain.
  The open tab is an ember-lit stone with a bronze edge.
- **Slots.** Four shallow hollows worked into the stone, used in rotation.
- **Minimap.** An oak ring with a bronze lip, four bronze straps with rivets
  and a shadow cast onto the map. The compass is a bronze dish with an
  engraved rose under a rotating needle.
- **Orbs.** Hammered bronze bezels, textured liquid and a glass highlight.
  Numbers sit on small stone plates.
- **Chatbox, tooltips, menu, windows.** A vellum log in an oak frame; hover
  text on a small dark stone plate with a bronze hairline; the Choose option
  menu framed like the panels; window title bars in oak with bronze close
  buttons; the dialogue head in a bronze bezel. Headings are set in Palatino.

### Icons from 3D (`core/ui/iconsmith.js`)

- Has its own small offscreen WebGLRenderer and context, so the game
  renderer's programs, state and fixed light count are never touched. Uses an
  orthographic camera fitted to the model's bounds, a warm key light, a cool
  rim and a room environment for the metal, with ACES tone mapping.
- Each 192 px render gets a dark umber outline (12-tap dilation), a soft
  shadow down and to the right, and is reduced to a 96 px sprite.
- One sprite is made per idle slot and cached by id for the session. The
  renderer is released after 4 s idle. `itemIcon()` shows the drawn icon
  until the sprite is ready, then swaps it in place on the same canvas.
- Models are built from the kit (`Mesher`, `markerPost`, `sack`, the shared
  finishes) plus small helpers (`slab` extrudes a polygon with per-vertex
  depth and colour for blades, bits and flaps; `curl` makes bark).
  - Covered: every item in `LowmarkGameplay.json`: the snapped notched marker
    post, the sealed dispatch order, the ribboned coppice stem, the crew
    hatchet and the iron and steel axes (thin, honed bits), timber, game meat,
    dried strips, coins, bark, the plucked fowl, fowl stew, the iron knife,
    the hunting bow, iron arrows, the hide jerkin and the emberstone shard.
  - Unknown items fall back by name keyword to the same families.
- The same pipeline draws the tab stones' glyphs (crossed hatchet and knife,
  tally rods, scroll, satchel, iron cap, bronze cog) and the skill glyphs
  (hatchet, bow, stew, knife, arrows, shard, board shield, heart). Those are
  used in the Skills tab, the worn bonuses, Combat options and the level-up
  message.
- Used in the inventory, worn equipment, bank, and the fallen and kept lists.
  There are no shop or item-reward lists in the client yet. Quest rewards are
  text from content. When those lists exist, they get the same `itemIcon()`.

### Checks

- `.work/hud/shots/` holds before and after captures at 1366x768 and
  1920x1080: inventory, hover, menu, worn equipment, skills, combat, the
  dialogue and the bank.
- Smoke (`--towns`) reports `errors []`.
- The frame time with the new interface is 6.06 ms mean, 6.2 ms p95 at
  1920x1080 (vsync-bound).

## D. Figures, the run and the Landing after The True Line (art pass 3)

Director, 12/24: characters look "way too low poly"; "the nose, hands,
fingers, and hoods are not actually attached to the character"; "the
character running animation looks like they're squatting instead of actually
sprinting". The rigged Tripo3D bodies will replace the player body later;
`kit/figure.js` stays for NPCs and fallbacks, so it was improved now.

### RuneScape research (feel and convention only)

- Pre-EoC and OSRS character models are one closed, low-poly body: the nose is
  a shape of the face, the hands are mitten-like blocks joined at the wrist,
  and hoods and capes are part of the worn model, not loose pieces.
  Silhouette and cohesion matter more than polygon count.
- Running moves 2 tiles per game tick against walking's 1
  (oldschool.runescape.wiki/w/Energy). The run animation is upright, with
  the arms bent and pumping and a long stride. It reads as a different gait,
  not a faster walk, and the character never crouches.
- Caelmor keeps its own speeds (walk 3 m/s, run 5.5 m/s), proportions and art.

### Figure (`kit/figure.js`)

- **One skin surface for the head.** A 38 x 26 sphere packed towards the face
  and the eye line. The nose (ridge, rounded tip, wings, shaded nostrils) is a
  displacement of that surface, so it cannot float.
- **Ears** are flat rims set into the skull with a shaded bowl. Before, they
  were discs standing off the head.
- **Hair, beards, kerchiefs and caps.** The shells spread their rows between
  the edge and the crown, and taper onto the scalp at the edge, so a hairline
  or beard line sits on the skin. The beard line is continuous, and the cap is
  fitted with its peak at the band.
- **Hood.** Before, it was a cone standing off the head. Now it is a shell
  that frames the face from brow to jaw, closes behind, and falls from the
  nape and cheeks into a cowl on the shoulders. The rim is shaded.
- **Hands.** A wrist that runs up into the sleeve and flattens into an oval
  palm, four curled two-segment fingers and a thumb wrapping in front. The
  wielded item (`core/wield.js`) sits in this fist unchanged.
- **Mantle and cape.** A yoke over the shoulders, and the cape pinned under
  it, so cape, shoulders and collar read as one garment.
- **Body.** Catmull-Rom-refined torso, sleeves and thighs (rounded shoulders,
  a tapered upper arm and forearm, a calf and shaped boots). Normals are welded
  across sphere and lathe seams. Geometry stays indexed (shared vertices),
  which also cut the vertex count.
- **Unchanged:** the rig names and leg lengths, the male (`b`) and female
  (`a`) bodies, every look option in `core/ui/look.js` and the one shared
  figure material.

### Gait (`core/anim.js`)

- The old run kept the hip 11 cm below standing so a long, centred stance
  stayed in reach, and that read as a squat. Now the hip stays near standing
  height (0.85 against 0.861). The stance runs from 0.2 m ahead of the hip to
  0.55 m behind it. At toe-off the heel lifts and the foot rolls onto the
  ball, so the knee does not have to bend. The run spends half its cycle in
  the air (duty 0.25).
- **Swing.** The heel kicks up behind, then the knee drives forward. The toes
  trail at a run and lift for the heel strike at a walk.
- **Arms** swing against the legs. At a run they pump with the elbows bent
  past square.
- **Lean.** A slight lean from the hips (0.1 rad more at a sprint), with the
  head kept level.
- **Hip bob.** At a walk the hip rises over the supporting leg. At a run it
  sinks into the stance and rises in flight.
- The planted foot still moves back at exactly the ground speed (stance
  travel = duty x cycle), so the feet do not slide. Cadence is about 3.6
  steps/s at both gaits, and the run's steps are 1.8 times as long.

### Landing after The True Line (`locations/whisperflow`)

- **Sources.** The quest document (`Caelmor_Lowmark_Quest_The_True_Line.md`,
  Beats 8 and 10) and D10 ("River'll fall by morning … I'll take you across.
  First, before the grain").
- **After `quest_done`.** The waiting carts and horses have crossed and are
  gone, with their ground shades. Most of the queue has gone with them. Three
  bystanders stay and wander round the high landing camp, which now has rolled
  bedrolls, bundles and a few sacks beside Nan's trunk and the fire.
- **Data-driven.** The settled state is `client.settled` in `layout.py`:
  the flag, the yard actors that leave, who stays and where, and the camp's
  pieces. `location.js present()` applies it.

## Blind playtest 3 fixes (24 December 2026)

Pre-EoC RuneScape checked first for each interface change (sources are the
community wikis' descriptions of 2007-era behaviour; no RuneScape content is
reproduced).

- **Chathead** (oldschool.runescape.wiki/w/Chathead): the speaker's head and
  shoulders on a plain backdrop beside the text, never drawn in the world.
  `core/ui/dialogue.js` now renders only the speaker (Three.js layer 7) into a
  transparent target over a parchment disc, and draws nothing while a cutscene
  runs (the floating heads in r1_105 and r1_111).
- **Dialogue options** (runescape.wiki/w/Dialogue): Talk-to always opens the
  "Select an option" list, the option you pick is repeated as your own line
  with your head, then the reply follows. An opening line with no speaker on
  anything but a conversation is narration and has no speaker.
- **Dialogue over the tutorial box** (Tutorial Island, runescape.wiki/w/Tutorial_Island):
  the instruction box gives way to dialogue in the same area. The lesson panel
  is now hidden while the dialogue box is open.
- **Quest complete and level up** (runescape.wiki/w/Quest_complete,
  runescape.wiki/w/Level_up): one interface at a time. `core/ui/notify.js`
  queues the scroll first, then each level-up, while talking or in a cutscene.
- **Minimap** (runescape.wiki/w/Minimap): the mouse wheel zooms the map (18 to
  64 m). A goal beyond the map is a larger, pulsing rim arrow.
- **Compass** (runescape.wiki/w/Compass): the camera starts facing north.
- **Camera** (runescape.wiki/w/Camera): zoom-out is now 20 m (was 12), and
  right-drag turns at about 60 per cent of the old rate.
- **Signposts** (runescape.wiki/w/Signpost): a wooden signpost where the ferry
  road leaves the far bank, with an Examine that names only the road's end,
  Brookhollow.
- **Unnamed townsfolk** (the "Man" and "Woman" NPCs, runescape.wiki/w/Man):
  Talk-to and Examine. Brookhollow's walkers answer with a short neutral line
  and describe only what the player can see them doing. They get no names or
  story.
- **Bank** (runescape.wiki/w/Bank): the inventory opens beside the bank window,
  and the tab you had open comes back when the bank closes.
- **Unarmed** (runescape.wiki/w/Unarmed): a fist icon, not the melee blade.
- **Entity highlight**: a clean silhouette band. The hull now grows out from
  each part's middle on screen, not along split flat-shaded normals.

### Narrative proposals (not canon; for the narrative lead)

- `order_who` (Wynn, "Who wrote it?"): Wynn's "Why?" had no answer. The cast
  document already scripts the branch (W.21 to W.22, *The True Line Cast and
  Dialogue*), so the existing W.22 line was added as a topic after
  `TL_LEAD_ORDER`. No new words were written.
- Lesson step 11 now names the "silt swimmer", the enemy's actual name.
- No new line was written for Maelin. She had seemed to answer an unasked
  question because Talk-to auto-picked her only topic. The topic list now
  always shows, and the chosen question is echoed first.

## Tutorial polish (polish 4, 25 December 2026)

Director, 12/25: "My ideal vertical slice is the fully polished tutorial. As
perfect, if not better than the RuneScape tutorials." The tutorial is the title
screen through Whisperflow Landing and The True Line to Maelin's crossing.

### Method

A fresh character was played end to end in the real client with
`tools/eye.mjs` (a scripted driver that clicks the tabs, presses through the
dialogue and fights through the host), once with the lessons and once skipped.
Stills are in `.work/polish4/shots/` (not committed). References, for structure
only: runescape.wiki *Tutorial_Island* and its transcript page (the local copy in
`00_ADMIN/Reference` is Jagex copyright, read for structure, nothing quoted),
oldschool.runescape.wiki *Tutorial Island*, *Quest complete*, *Level up*, and
the earlier notes in `research/onboarding_ws4.md`.

### Moment by moment, ranked by the size of the gap

| # | Moment | Pre-EoC Tutorial Island (and later onboarding) | Caelmor before this pass | Gap | Now |
|---|---|---|---|---|---|
| 1 | A tab to open | The new tab's icon keeps flashing until it is clicked | Flashed four times (4 s), then a still yellow outline that reads as "selected" | Large | Flashes until opened (`core/ui/lessons.js` `lhint`); the run orb flashes too when it is the lesson |
| 2 | The tab is open, now what | The thing to use flashes inside the interface: the logs in the backpack, the dagger to wield, the quest to read | The arrow stayed on the open tab. With the Quest list open the player still had to guess to click The True Line, and the journal step never completed for anyone who only opened the tab | Large | The arrow and a pulsing box move into the panel: the started quest in the Quest list, the pack slot whose item the step names (the crew hatchet, the dried strips), and in the chest lesson the pack slot, then the stack in the chest |
| 3 | A task done | The activity tracker steps on, the instructor's next line arrives, and milestones get a jingle | The next instruction simply replaced the last | Large | The finished step holds for a beat with a tick and a soft bell (`step` cue in `core/audio.js`), then the next one pops in |
| 4 | Being handed something | An item box shows the item's picture ("X gives you a Y") | Only a chat line; nothing showed the item reaching the pack | Medium | Every item gained rises beside the side panel with its icon ("+1 Crew hatchet"), and the pack tab flashes if another tab is open (`core/ui/hud.js` `gains`). The bank is excluded |
| 5 | The reward moment | The quest complete scroll comes up as soon as the closing dialogue ends | The scroll waited while Maelin's topic list reopened after "Good night", then behind first light, the warning and the crossing scene, so it appeared on the far bank | Medium | A reopened topic list gives way to a waiting quest scroll (`core/ui/notify.js`, `core/app.js` `yieldTalk`); the scroll still never interrupts a line, a level-up message or a cutscene (the quest's level-ups can arrive just before it; the scroll follows when they are dismissed) |
| 6 | The hand-off | Arrival on the mainland with a last word on where to go | The panel just vanished after the crossing; only a chat line named the road | Medium | A closing "Lessons complete" panel stays for 16 s after the crossing and names the road to Brookhollow, the Quest list and the ferry back |
| 7 | Skipping | The skip is confirmed and the player is left with the normal quest guidance | After skipping, nothing on screen at the start said what to do (only a small flag on the minimap) | Medium | With the lessons off, the compact "Your task" box shows the journal's current objective whenever no counted task applies |
| 8 | People staying visible | NPCs are never hidden; only roofs and walls over the player are | Location bystanders and quest NPCs share one figure material; the camera cut for roofs was compiled into it, so anyone between the lens and a still player (at the chest, turning the camera) vanished | Medium | Figure materials are never cut (`core/residency.js`) |
| 9 | Level up | Fireworks, a jingle, the new level and what it unlocks | Same, but "Progress 2 / 99" borrowed RuneScape's cap | Small | "Next level: N XP to go" from the host's own thresholds |
| 10 | Offering what makes sense | Cooking is using the food on the fire, so it is never offered without food | The camp fire offered "Cook dried game strips" and "Eat dried game strips" from the first minute | Small | A make or use action with inputs is listed once the player holds at least one input (`Host/Resident.cs Options`); a missing second input is still explained on refusal |
| 11 | Words that match the screen | Instructions describe what the player can see | "Night at the high landing" was shown in daylight after the nightfall scene (the open world never follows quest time, ruling L-1) | Small | Step renamed "The day's end" with neutral words; the nightfall cutscene is unchanged |

Kept as it is (already at or near the reference): a titled instruction panel
with "Step n of 28" and a bar; the hint arrow over people and things and its
minimap counterpart; tabs revealed one at a time in teaching order; the
instructor-style reminders when a person has nothing new to say; the protected
fall; a confirmed skip; the warned point of no return with a travel scene; the
chathead dialogue; level-up fireworks and the quest scroll.

Gaps noted and not changed in this pass:

* **No single guide character.** Tutorial Island has one instructor per station.
  Caelmor teaches through The True Line's own people by design (WS4); the
  reminders already restate the task.
* **Long instructions.** A few steps run to four lines (the fight step). Shorter
  wording would be a narrative change; proposals below.
* **The silt swimmer is hard to see in the reeds** at the old footing; its health
  bar and the reach ring are what a new player sees.
* **The opening view** looks over the store's deck posts and sacks, because the
  camera starts facing north (pt3 ruling).

### Narrative proposals (not canon)

* Step `night`: title "The day's end", text "The day's work is done and the camp
  is settling by the fire. Tell Maelin what should become of the old stone, talk
  to anyone by the fire if you like, then say "Good night, Maelin." to end the
  day." Replaces the daylight "Night at the high landing" text in content.
* Closing panel (client text, `core/ui/lessons.js`): "Lessons complete. You have
  crossed the Whisperflow. The road on this bank runs to Brookhollow, and your
  Quest list shows where other work begins. Maelin will ferry you back to the
  Landing whenever you ask." If kept, it should move into content as an
  instruction-set `finish` block (additive schema change).
* Fight step, shorter: "Wade into the shallows at the old footing and click the
  silt swimmer to attack. Others follow one at a time. When the water ripples
  towards you, step aside. A fall here costs nothing." Not applied.
* Bank window empty text says "vault" for a deposit chest; "The chest is empty"
  would read better. Not applied.

### Brookhollow roofs (polish 4)

Reference: pre-EoC RuneScape hides the roof of the building the player stands
in (the "Remove roofs" option; by default the roof over the player goes,
runescape.wiki/w/Options). Brookhollow's roofs are merged per material into
district clusters, so one roof could not be hidden alone. The shingle material
now discards its fragments inside one footprint in town space (the clusters'
geometry is in the town frame): the building whose footprint, plus 0.35 m, the
player stands in, at ground level. One uniform, no extra draw calls or meshes
(`locations/brookhollow/location.js` `hideRoof`, `underRoof`). Rafters, wall
plates and ridge boards stay, as the room reads from above. The camera cut that
opens a slim cylinder through anything between the lens and the player is
unchanged.

Not done in this pass (time went to the tutorial, as directed): forest
understorey and ground cover, Brookhollow close-up z-fighting.

## Tutorial polish (polish 5, 25 December 2026)

Blind playtest 4 scored the tutorial 6.5/10 (stills in `.work/pt4/shots/`, not
committed). Each fix below was checked first against how pre-EoC RuneScape
handles the same moment. References, for structure only: runescape.wiki
*Tutorial_Island* (the local transcript in `00_ADMIN/Reference` is Jagex
copyright, read for structure, nothing quoted), runescape.wiki *Cooking*
("use the raw food on a fire or range"), *Options* (roof removal), *Experience*
(the XP counter and XP drops), *Dialogue* (the one-line "Click here to
continue" reply), oldschool.runescape.wiki *Tutorial Island* (the combat
instructor points at the rat), *Character Creator* and *Entity highlighting*.
No RuneScape text, names or art are used.

| # | Finding | RuneScape | Change |
|---|---|---|---|
| 1 | Skip path: the camp fire offered "Cook dried game strips" holding only timber, then refused with the generic line | Cooking is "use raw food on the fire"; with no raw food there is nothing to choose, and a refusal names what is missing | A make or use action is listed only while its first input (the thing worked, the raw meat) is held (`Host/Resident.cs Options`). Asked for anyway, it says "You need some game meat for that." (`Resident.Missing`, `Host/Host.cs`). Label "Cook game meat", matching the raw item; result text "You dry the game meat over the fire into strips." |
| 2 | The boar fight happened behind a trunk or in the smoke | Roofs over the player are removed; NPCs stay readable and clickable | Scenery up to 5 m in front of the nearest enemy (the trunk it stands behind) is cut away (`core/sight.js` `aim`, used by the residency cut and the Landing's canopy and trunk cut), and the enemy shows as a red silhouette through anything nearer the camera (`silhouette('foe')`). A first try cut everything on the line, which left floating branches; the 5 m limit and the silhouette replaced it |
| 3 | The hint arrow sat over the footing, over a bystander, over the person behind Maelin, over the set-down label and over the tab row | The combat tutor's arrow is on the rat; arrows point at the item in the interface | In a fight the arrow goes on the live creature nearest the player near the arrow's place; over people and creatures the tip rests just over the head; in the pack it sits on the slot; the "Set down" label moved under the drop ring (`core/ui/lessons.js`, `core/app.js`, `core/feedback.js`) |
| 4 | "Maelin is ready at the ferry steps" while she stood at the camp fire | The guide waits by the way off the island | While the ferry offers Cross, Maelin waits on its deck at the nearer slip, facing the bank (`locations/whisperflow/location.js`) |
| 5 | The progress spinner stayed over the head from the harvest to the crossing | The skill animation stops when interrupted | The session keeps a stale tick count after an interruption; the host sends a channel only while one is live (`Resident.Channelling`). ws4 now proves the harvest, the cooking refusal and an interrupted channel |
| 6 | An orange ring floated in the canopy | Tile markers sit on the ground, under trees and roofs | Every ground ring is depth tested (`core/feedback.js`); a corpse is never a threat, so no ring or "In combat" lingers on the slain boar (`core/net.js`) |
| 7 | Levels felt late; combat level stayed 1 at Melee 2 | XP drops float up as XP is earned | XP drops beside the orbs on every gain (`core/ui/hud.js`, host `xp`). The combat level is by design: floor((Defence + Vitality) / 4 + style / 2) is 1 at Melee 2. Quest combat XP still pays at the stage end (B6) |
| 8 | Skip-mode task card used the journal's bare objective | The quest journal names people and places | Every world step has a `task` line naming the person and the place (content) |
| 10 | Geese like bowling pins, the boar a brown box | Low-poly, but each creature reads by silhouette | New low-poly boar (shoulder, bristled crest, snout, tusks, ears, four legs, tail) and goose (body, folded wings, long neck, head, beak, legs) with pivots that walk, idle, graze and square up (`kit/creatures.js`, `core/anim.js`) |
| 11 | "1" needed for a single reply; journal line before the NPC line; option punctuation; Wynn named after a Hollis box; reward wording | One-option replies continue with a click or Space | Space or Enter takes a single reply and it is shown without a number; replies end with a full stop; "Your journal is updated" waits until the dialogue closes; "You take the dispatch order."; reward "Crew hatchet" (`core/ui/dialogue.js`, `core/app.js`, content) |
| 12 | The player merged into posts and trunks | RS3 offers a player silhouette through scenery | The player's figure shows as a soft warm silhouette where scenery stands in front (`core/sight.js` `silhouette`, GreaterDepth with each vertex moved along its view ray, so it never ghosts over itself) |
| 14 | The land streamed before the creator; the creator reflowed on a body switch; the default woman's face read as a man's; an empty tab frame | The character designer opens at once | The creator opens as soon as the player is placed and their location is drawn; the land streams behind it. Hidden creator rows keep their place. Women's brows are thinner, softer and lifted at the inner end, with a lash flick and a softer mouth line (`kit/figure.js`). Before the first tab the side panel shrinks to the one Settings tab |
| 15 | Garish coppice outline; panel semi-transparent between steps; boar respawn by the camp; "Maelin's ferry" announced as a place | Scenery highlights are subtle; places are named by area | Scenery outlines are thinner and softer; the step panel stays solid as it changes; the repeatable wild boar's spawn moved from 12 m to 18 m from the camp fire (`locations/whisperflow/layout.py`); the far bank takes the road's name |

Not changed, with reasons:

* **Combat oddities** (the first attack click not engaging, the step-aside click
  during the charge, enemies under the guide panel, the leech on dry grass):
  not reproduced in the scripted runs; the hint arrow now leads to the creature.
* **Grain cart sacks**: the cart is part of the reviewed Whisperflow panel
  (`Prototypes/Whisperflow`), so its sacks are not split per load in this pass.
* **Run earlier, shorter carry path, coppice overshoot**: changing the order of
  lessons or the carry route is a design change; left for the Director.
* **The weathered post** is picked up by its left-click option, as RuneScape's
  ground items are; a click just beside it lands on its pick cylinder.
* **NPC over the player at spawn**: not reproduced.
* **Black screen on one `?auto` open**: not reproduced in this pass's opens (six `?auto` opens and one title-screen open, all reached play).

### Narrative proposals (not canon)

* Maelin's footing reminder (D5.06) says the coppice is "up the bank"; from the
  footing the coppice is back past the tollpost, behind the landing. Proposed:
  "Coppice is back past the landing, up the bank behind it." Not applied; the
  skip-mode task line and the gather step already say "behind the landing".
* The crossing step could add "Maelin waits on the ferry at the steps below the
  tollpost." Not applied: Maelin now stands there, so the existing text agrees.

## Tutorial polish (polish 6, 25 December 2026)

Blind playtest 5 scored the tutorial 6.0/10 (screenshots in `.work/pt5/shots`, not
committed). Each fix below was checked first against how pre-Evolution of Combat
RuneScape handled the same moment. Sources: the Tutorial Island walkthrough
transcript in `00_ADMIN/Reference/runescape_tutorial_island_transcript.txt`, the
OSRS Wiki pages "Tutorial Island", "Chatbox", "Hitpoints bar", "Quest complete
scroll" and "Run energy", and the 2006 to 2008 interface as remembered from play.
No RuneScape text, names or art are used. Verified in the browser with `tools/eye.mjs`
and two full replays from new characters (`.work/polish6/shots`, not committed).

| # | Finding (pt5) | RuneScape | Change |
|---|---|---|---|
| A1 | Skip mode: "Heard 2/3" stuck; the second talk with Hollis was hidden | The quest journal names the next person to speak to, and the guide's line changes as you go | Lesson steps take `variants` (schema, additive): a condition that swaps the text or the task line. The talk step now says "Now talk to Hollis..." after one side and "You have heard both sides. Talk to Hollis Avery again and ask him how to settle it." after both (content, `Host/Lessons.cs`) |
| A2 | After "Witness the river" nothing pointed at Maelin; "You were interrupted. Nothing was used up" | Cutscene moments lock input; the next step's guide is named at once | The quiet discovery step holds movement and actions while the channel runs (`core/app.js` `held`); the seat step's variant then sends the player to Maelin and the map flag moves to her; the interruption line is just "You were interrupted." (`Host/Presentation.cs`) |
| A3 | Skip task card showed stale lesson wording | The journal shows the quest's current objective | With lessons off, the card's title is the quest stage objective and its line the step's task or variant (`Host/Lessons.cs` `TrackTitle`, `TaskOf`); the skip dialog text names the "Your task" box and the map flag |
| A4 | Crossing warning came before the quest-complete scroll | The scroll shows the moment the quest ends, before anything else | The crossing warning waits while a quest scroll is due or open (`core/ui/notify.js` `pending`, `core/ui/lessons.js` `crossCheck`) |
| B5 | Geese attacked before the fighting lesson | Tutorial Island's creatures are harmless until the combat instructor | Tutorial geese are passive (content `behaviour.role`), and the trail text says to leave them be. ws4 proves it |
| B6/7 | Boar and swimmers slow, missy, long leash | The rat pen fight is short and readable | Tutorial boar level 3, 14 vitality, max hit 3, slower swing, low defence; swimmers and leech defence 1, leash 7 to 9 m, small roam (content). The wind ring (ripple and charge) fires and both lessons explain the step-aside |
| B8 | Shallows a flat blue decal | Water margins fade into the bank | The pool is rings of vertices whose fade value grows from the rim, so the water shader feathers it into the mud, murky with silt (`locations/whisperflow/location.js`) |
| C | White shards round the camp fire; jagged triangles and a floating pale box at the footing; stacked bars; upturned-bowl goose corpse | Hover highlights outline the thing, not the ground; one health bar over each fighter | Marked ground zones show only their ground ring (`core/feedback.js`); the silt track is low dark scuffs and the pale timber is sunk (`Whisperflow/traces.js`); bars only for live creatures near the player, each at its own height (`core/net.js`); a fallen goose's neck goes limp (`core/anim.js`) |
| D | Player inside the post, fire and trunk; Nan in the fire; creatures inside the player | NPCs and players stand on separate tiles | A stopped player is drawn at the edge of the seated post, the fire ring and the trunk (`standOff`); creatures are drawn at least 0.7 m (boar 0.95 m) away; Nan's camp stand moved out of the fire ring with her trunk behind her; she now stands still there and Tovin's roam box is smaller (`layout.py`, `Host/Wander.cs`) |
| E | Geese read as vases; the swimmer a slug | Each creature reads by silhouette at the game camera | New goose: long horizontal body, cocked tail, folded wings with dark crossed tips, S-neck. New silt swimmer: a long eel-like chain with an otter's flat head, fin ridge, barbels and tail paddle, rippling as it moves; the leech is the thin dark version (`kit/creatures.js`, `core/anim.js`) |
| F | Two choices got no reply | Every dialogue option gets an answer | The player's own line no longer gets replaced by the topic list before the attached reply plays (`core/app.js` echo flag); a cutscene due during a reply waits until it is read. ws4 proves a reply for each choice |
| G | Nightfall cutscene with the HUD up and daylight | Cutscenes hide the interface | The scene no longer starts under an open dialogue; it plays when the reply closes, with the interface hidden and the night camp light; its second shot frames Ansel as he speaks, from above head height so a camp walker cannot fill the lens |
| I | No arrow in view; run arrow between orbs; Worn tab flashing during Wielding; drag marks invisible; arrow keys did nothing | The hint arrow points at the thing, or off screen the minimap flag leads; arrow keys turn the camera | Off-screen targets get the arrow at the view's edge, turned towards them; the run arrow points at the orb from its left; a revealed tab does not flash while the arrow points elsewhere; drag furrows are continuous dark strips; arrow keys orbit and tilt the camera |
| J | XP drops tiny and clipped; "+1" floats; "+1 Marker stem" over the tabs; one-option "Select an option"; doubled option names; "The vault is empty"; OPEN writ after the crossing shut; tan "grey" posts; Hollis's "4,800 combat XP" | XP drops float down the right of the screen; one option is a click-through line; hover text names the thing once | Bigger, unclipped XP drops; heal numbers only above 1; gain toasts below the tab row; a single reply is a plain continue line; "Pick up the weathered post" names the post once; "The chest is empty."; the writ comes down once the crossing is shut; the sounding posts are grey; the journal lists the mid-quest combat XP on its own line ("paid partway through"); a held key no longer skips a line; the chat's clipped top line fades |
| K | Long hair flat; hood never shows; stubble invisible | Character design shows each choice clearly | Long hair falls in separate locks; stubble is a darker shadow over jaw, chin and upper lip; the hood shows when the hair style "Hood up" is chosen, and the colour row is "Mantle" (it named a hood that only the style draws) (`kit/figure.js`, `core/ui/look.js`) |
| L | Maelin twice (ferry and fire) | The guide is in one place | While she waits on or poles the ferry the camp-fire Maelin is not drawn |
| H | Sacks vanish at the ring | Things you bring stay where you put them | Each delivered load stays as two sacks by the camp ring until the quest ends (flags presented to the client) |

Not changed, with reasons:

* **Footing (east) to coppice (west) to footing to camp**: the backtracking comes from the
  quest's stage order and the coppice's place; reordering stages is a Director decision
  (proposal below). The task lines already name "back past the tollpost".
* **Removing sacks from the cart as carried**: the cart is part of the reviewed
  Whisperflow panel and its sacks are one merged mesh.
* **NPCs appearing at the camp**: the camp versions appear when the move uphill is done,
  without a walk; a walk-up needs a host route per NPC. Left for a later pass.
* **Lesson numbers 21 to 26**: steps done out of order are counted as done, by design
  (pt3), so the count jumps when the player does the chain early.
* **Melee level-up after the quest**: it comes from the quest's combat XP, paid at the
  end like RuneScape's quest XP; the Melee skill icon is a blade whatever is wielded.
* **Camera into buildings; minimap flag past the coppice**: not reproduced in this pass.

### Narrative proposals (not canon; all marked provisional in content)

* Trail lesson: "...past a pair of nesting geese. Leave them be and they will leave you be."
* Talk variants: "Now talk to Hollis Avery at the tollpost and ask what the order says." /
  "Now talk to Maelin Rowe at the tollpost and ask why she won't cross." / "You have heard
  both sides. Talk to Hollis Avery again and ask him how to settle it."
* Seat variants: "The river has read its mark. Talk to Maelin at the old footing and ask
  her what that was." and the watching and seating lines.
* Proof option label: "Go down to the bank and look for yourself, Hollis."
* Skills lesson: "Your skills have improved..." (was "You have gained levels").
* Firewood lesson: "Drying meat over the fire takes a piece of coppice timber."
* Eating at full health: "at full health you keep them for later. Or give Nan a share."
* Skip dialog: names the "Your task" box and the map flag.

### Proposals for the Director

* Teach woodcutting before the footing fight (coppice first, then the footing once), or
  move the ribboned stool to the reed walk, to remove the east-west-east walk. Either
  changes the quest's stage order or geography.
