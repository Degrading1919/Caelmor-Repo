# Front end art: title, login, loading and character creation

Date: 24 December 2026. Scope: `core/ui/front.js`, `core/ui/front_scene.js`, `core/ui/front_style.js`, `core/ui/look.js`, and the hair, beard and body additions in `kit/figure.js`.

## RuneScape research (feel and convention only)

- RS3 login, https://runescape.wiki/w/Login_screen. RS3 dropped its animated login screen in 2013. Since then it has used a large static or rotating scenic image with the logo as the hero and a compact login box. Caelmor keeps that structure: a big vista behind a hero wordmark and a small framed login.
- OSRS login, https://oldschool.runescape.wiki/w/Login_screen. The logo sits over the scene, with a carved, framed box holding the New User / Existing User choices, world select at the bottom-left and music at the bottom-right. Caelmor takes the framed box and the corner footers, using its own oak, bronze and parchment, and without flames or RS layout art.
- RS character creation, https://runescape.wiki/w/Character_Creation. Gender is chosen first, then hair. Facial hair is male only and takes the hair colour. Tops, legs and shoes each have a colour; skin has its own palette. The name has suggestions, and the model can be turned. Caelmor follows that order (Male/Female, then Head, Body and Clothing), has a dice button for name suggestions, and adds drag to turn, wheel zoom and a Face view.
- OSRS character creation, https://oldschool.runescape.wiki/w/Character_creation. The design is kept simple: arrows per slot and colour swatches. Caelmor uses arrow pickers with an "n of N" count for styles and swatches for colours.

Nothing was copied: no RuneScape art, names, text, palettes or layouts.

## Decisions

- **Wordmark is the hero.** The waterline-post emblem is gone. The fallback is an SVG "CAELMOR" on a slight arc in cast gold, with a bronze extrusion, bevel and specular. A painted PNG goes in at `kit/front/wordmark.png` and replaces it automatically.
- **Backdrop.** A painted image goes in at `kit/front/login_bg.jpg` and gets a slow Ken Burns drift. Without it, a live in-engine vista of Lowmark Vale runs in `front_scene.js vista()`. It shows a winding river, a hamlet with chimney smoke and lit windows, a hill town and keep, a fieldstone bridge, a field patchwork with hedgerows, hazy far ridges and a low gold sun, with a slow ping-pong camera drift. While the vista is up, the main render loop has not started.
- **Login box.** An oak frame with bronze corners around parchment, with one name field and a cast-gold "Enter the vale" button.
- **Loading.** An oak track with bronze end caps, a gold fill with sheen, a percentage and a tip card. The bar never moves backwards: `shown = max(shown, f)`.
- **Creation.** The panel sits between the left edge and the figure (`left: max(1rem, calc(31vw - 13rem))`), and the figure is offset to 62% of the screen width. The old "Lighter/Heavier frame" is now Female/Male. Body id 'a' was already the female figure, so saves need no migration. Options are data-driven by `SLOTS` in `look.js`. The studio has a dark backdrop with a warm spot, a stone dais with a bronze ring, key and rim lights, drag with inertia, wheel zoom and Face/Full views.
- **New hair** (in `kit/figure.js`): swept, shaggy, topknot, crown, loose, plait. The bald fringe no longer leaves a spike. Beards gain a goatee. All of these show only once the host catalogue lists them (see `.work/front/notes.md`).
