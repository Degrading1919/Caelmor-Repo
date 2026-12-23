# Provisional register: Lowmark prototype

Nothing listed here is approved geography, canon or balance. Each entry is a placement or value this prototype needs in order to run. It stays provisional until the Director, or the owning specialist for content and data, adopts it. Source of the audit: the reconciliation of 23 December 2026 against the Master Assistant Protocol, Phase 1, the roadmap, the approved schemas, the CDR rulings, `lowmark_controls.json`, the POI requirements and the Terrain Narrative Conflict Register.

## Geography (Director ruling 2026-12-23 (d))

No mapped landmark from the controls file has been moved.

| Element | Prototype placement | Approved source | Status |
| --- | --- | --- | --- |
| Greyharrow core | (3134, 751) | Matches the controls file | Matches |
| Greyharrow town bridge | 28 m east of the flagged crossing, with a walkable deck (`locations/greyharrow/layout.py`) | The controls file flags crossings and invents none | **Provisional** |
| Greyharrow bell tower, gatehouse, jetties, winter boom, ice house, barracks, palisade | `locations/greyharrow/layout.py` | Controls: "crossing, tower and waterfront still require placement". The P25 interior is not built | **Provisional** |
| Greyharrow building count | 28 buildings plus 2 Bank Walk cottages | Controls ask for 28–50; TC-19 (a) is open with the Director | **Provisional** |
| Bank Walk recovery point | On the bank, at bank station 26, radius 40 m (was 160 m) | Not in production JSON ("awaits zone composition") | **Provisional** proposal |
| Bank Walk bank stations | Along the mapped branch, from Greyharrow's quay | "Downstream of Greyharrow docks" is not verified from data | **Provisional** |
| Brookhollow extent | Frame at (2680, 203); built span about 180 m | Controls give 400–650 m; TC-19 (b) is open | **Provisional** |
| Whisperflow Landing frame | Map (2342, 282) | Controls xy is 38.7 m away; TC-13 already marks the centre provisional | **Provisional** |
| Landing to Brookhollow road start | Far-bank slip reached by Maelin's ferry, gated by quest completion | P04 places the Landing "a short walk down from the Brookhollow road". The far bank needs map verification (TL §14.4), and Integration L15 says no far-bank destination is invented | **Provisional** under TC-13. Do not promote |
| River between the towns | Hand-placed presentation river | Controls reach `lowerbend_to_brookhollow` not used | **Provisional** |

## Calibration (not approved balance; ruling (e))

| Value | Where | Note |
| --- | --- | --- |
| Quest-enemy return after defeat: 60 ticks (6 s) | `Host/Encounters.cs` `QuestReturn` | Mechanism for CDR-6 late arrival. The time is tuning |
| Presence for shared kill credit: leash +2 m (contributor), +1 m (bystander); return check leash +12 m | `Host/Encounters.cs` | Interpretation of "present for the event" |
| Presence for shared work: 6 m from the action's target | `Host/SharedWork.cs` | Same |
| Shared flock scatter reach: twice the flock's alert radius | `Host/SharedWork.cs` | Same |
| Walk 0.30 m/tick and sprint 0.55 m/tick | `Host/Resident.cs` | Matches production PlayableHost (3 and 5.5 m/s), which itself labels speeds fixture tuning |
| Approach reach 1.15 m (action), 1.48 m (attack) | `Host/Resident.cs` | Fixture tuning |
| Path planning budget 12 ms per tick; at most 6 joins per tick | `Host/Authority.cs`, `Host/Host.cs` | Engineering limits |
| Location climates and their 70–110 m transitions | `core/atmosphere.js`, each `location.js` | Delegated art direction |

## Data ownership

- **Shared actions.** The list of shared actions (`shared` in `locations/greyharrow/layout.py`) is prototype layout data. Adopting it means an additive content-schema field, which belongs to the Schema & Content Engineer.
- **`world.json`.** This is prototype layout data with no schema. The production quest content is schema-checked on every build (`tools/validate.py`).
- **Prototype C# seams.** `Host/Encounters.cs` and `Host/SharedWork.cs` extend the production `GameplaySession` through a partial class: shared enemy state, shared kill, shared action and shared flock. These are prototype seams owned by the Systems Engineer. A production version needs an explicit world-authority interface and parity tests.
