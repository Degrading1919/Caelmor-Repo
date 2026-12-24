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
