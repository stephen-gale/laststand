# Wolf: reference brief

Rank 15 on Steve's list (`docs/mobs.csv`: Beast, "Wolf / worg", Quaternius Wolf, "No KayKit quadruped rig", difficulty
High; Status "have (basic)" before this rebuild). Steve (2026-12-14): "rebuild wolves to match wow designs". The zone
review found wolves the commonest old model (about 250 across four zones).

## Sources actually opened
- warcraft.wiki.gg/wiki/Wolves and Category:Wolves (through WebFetch: text and image file names); WebSearch results for
  the Timber Wolf, Timber Worg, Saber Worg, Dire Wolf, Prairie Wolf, Frost Wolf, Young Wolf and Diseased Wolf pages.
- Images from the wiki's image host (static.wikia.nocookie.net/wowpedia/images/...), sheeted side by side (not
  committed: Blizzard's). 40 resolved; all Classic in-game screenshots unless noted.
- Not reachable: wowhead.com, wowpedia.fandom.com, any live model viewer (network allowlist).

## Variant census (40 images)
| Image | Model | Role / palette |
| --- | --- | --- |
| Timber_Wolf, Timber, Young_Wolf, Ragged_Young_Wolf, Ragged_Timber_Wolf, Gray_Forest_Wolf, Prowler, Wolf_Pup | wolf | base: grey / grey-brown timber wolf (pups = scaled down) |
| Mangy_Wolf, Brown_Wolf, Coyote, Prairie_Wolf, Prairie_Wolf_Alpha | wolf | base: brown, tan and yellow palettes (alpha = scaled up) |
| Winter_Wolf, Starving_Winter_Wolf, Snow_Tracker_Wolf, Frostwolf, Rabid_Dire_Wolf, Starving_Dire_Wolf, Lupos, Ghostpaw_Alpha, Ghostpaw_Runner, Ghostpaw_Howler | wolf | base: white / ice-blue / ghostly palettes |
| Black_Wolf (mount), Dire_Wolf (mount), Wolf (orc raiders) | wolf | mounts (not mobs) |
| Rabid_Wolf, Diseased_Wolf, Diseased_Timber_Wolf, Felpaw_Wolf, Felpaw_Scavenger, Felpaw_Ravager, Snarler | wolf | base: diseased / fel green / black palettes |
| Worg, Bloodsnout_Worg, Mottled_Worg, Black_Ravager, Timber_Worg, Worg_Pup | worg | **worg**: bigger, shaggier, heavier head; dark palettes |
| Fenros | worgen | not this family (the Worgen row) |

Counts: wolf model about 30 mob images, worg 6. **Core: the wolf (Timber Wolf)**, with palettes for the zones. The worg
is an **extra** (6 images, a later and rarer look); its own row in mobs.csv. Pups and alphas are scale, not new models.

## Where and what
- Vanilla: everywhere: Elwynn, Westfall, Duskwood, Mulgore, the Barrens, Ashenvale, Alterac, Winterspring, Felwood.
  Creature type beast, family wolf; in packs. In Questfall: Gloomwood and the wild plains (Timber Wolf), the snowfields
  (Ice Wolf).

## Must survive at phone distance
1. A tall crest of spiky hackles over the neck and shoulders, the highest point of the body: the WoW wolf's signature.
2. The head carried low, below the shoulders, snarling: fangs showing over the lip.
3. Long, broad, swept-back ears.
4. A long, wedge snout, pale underneath.
5. Long thin legs ending in big pale paws with black claws.
6. A bushy, spiky tail.
7. Amber (sometimes red) eyes.
8. Countershading: a dark saddle, pale belly, legs and muzzle; hackles dark at the root, pale at the tips.

## Silhouette
Head low and forward, shoulders high under the crest, back sloping down to the hips, tail out and down. Lanky legs.

## Colours
- Timber Wolf: main warm grey (#615d57), supporting near-black saddle and hackle roots (#272624), accent pale cream
  (#dcd8cc) belly, legs, muzzle and hackle tips; amber eyes.
- Winter (Ice Wolf): white to steel-blue (#eef3f6 to #3a5873); ice-cyan eyes.
- Variant A (prairie / coyote): tan and brown. Variant B (black, worg-dark): charcoal with red eyes.

## Poses and animations
Idle with head low, a loping gallop, a lunging bite, a flinch, a death roll onto its side: the Quaternius clips (Idle,
Walk, Gallop, Attack, Idle_HitReact_Left, Death) cover them all. No jaw bone, so the mouth is a fixed snarl (as WoW's).

## Base choice (scores 1–5: body plan, proportions, rig, clips, parts, props, little new geometry)
| Base | Scores | Total |
| --- | --- | --- |
| Quaternius Ultimate Animated Animals, `Wolf.gltf` | 5, 3, 5, 5, 2, 1, 4 | **25** |
| Quaternius `Husky.gltf` (same rig) | 5, 2, 5, 5, 2, 1, 3 | 23 |
| KayKit (no quadruped in any pack) | 1, 1, 1, 1, 3, 2, 1 | 10 |
KayKit has no quadruped rig at all, so Quaternius wins by the skill's rule; the Wolf over the Husky for its wolf
proportions. 51 bones (ears, tail, IK feet), 12 clips.

## Familiarity and originality
Anyone reads it as a wolf at a glance; to WoW players the hackle crest, low head and snarl say "Elwynn wolf". Our own
build: Quaternius's CC0 mesh reshaped and dressed with our own spikes and painted atlas; no Blizzard mesh, texture or
exact design.
