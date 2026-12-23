# WS1 escalations (proposals; nothing here was applied to shared files)

## E1. Presentation fields in the gameplay content schema (Schema & Content Engineer)

`GameplayContent.schema.json` uses `additionalProperties: false` on every object, and the host hashes the raw `LowmarkGameplay.json` into the save's `contentId` (`Host/Content.cs`, checked by `GameplaySession.ValidateSave`). An additive field in the content JSON would therefore (a) fail `tools/validate.py` and (b) make every existing save fail `save_header` on load.

WS1 keeps the data in `Host/presentation.json` instead. Proposal for production:
- Schema: optional `examine` (string) on `targets[]` and `items[]`; optional `presentation` object on `quests[]` with `description`, `startHint`, `rewards` (array of strings), `source`.
- Identity: compute the content identity over the gameplay fields only (or over the JSON with presentation fields removed), so text edits do not invalidate saves. That is a breaking change to the identity rule and needs a decision.

## E2. Equipment (Systems Engineer + Director)

No equipment system exists in the reused code (`CODE/Systems/**`), and equipment slots are open design (`Caelmor_Equipment_Recipe_and_Component_Functions.md` L3). `equip`/`unequip` are accepted as ops and always rejected with a notice; `gear` is empty; slot names are provisional. Needs: approved slot list, item categories in content, and an equip operation on `GameplaySession` (mutates the inventory store atomically, persists in `GameplaySave`, additive).

## E3. Drop and ground items

`GameplaySession` has no drop or ground-item operation; enemy loot is a per-player action. `drop` is always rejected. If drop is wanted, it needs a ground-item authority (world-owned, per-player visibility like RuneScape's private-then-public drops) and a rule that quest items cannot be dropped (the content already marks `quest`).

## E4. Combat level

Content has no combat level; the display level is a presentation formula (`content-sources.md` item 5). A real level belongs with the combat work (WS2: hit chance, pursuit) and should come from content.

## E5. Item "Use" on an object

RuneScape's Use-item-on-object has no backing operation. Items expose only `Eat` (healing items, `GameplaySession.Consume`) and `Examine`. Actions that need a tool or input already check the bag when used on their target.
