# Lions: reference brief

Steve asked (2026-12-14) for WoW-style lions, in their own thread. Built on the shared big-cat body (`scripts/blender/bigcat.py`, the tiger thread's), with a mane layered on in `scripts/blender/lion.py`.

## Sources opened
- warcraft.wiki.gg/wiki/Lion (via WebFetch: notable lions, gallery file names; the gallery calls the maned model the "Classic lion model").
- Search results: wowclassicdb NPC 3243 (Savannah Highmane), warcrafttavern Golden Lions / Savannah Patriarch hunter-pet pages (titles and snippets only).
- Images: the wiki's image host (static.wikia.nocookie.net/wowpedia), 24 files, sheet in project files `lion/census.png`. Not committed (Blizzard's).
- Not opened: wowhead, wowpedia.fandom.com pages (blocked in bash).

## Vanilla homes
The Barrens (Savannah Prowler, Huntress, Highmane, Patriarch, Matriarch, Echeyakee, Humar the Pridelord), Mulgore (Flatland Cougar, Flatland Prowler, Mountain Cougar, Prairie Stalker, The Rake), Hillsbrad and Alterac (Mountain Lion, Hulking, Starving, Feral Mountain Lion, The Dark Prowler), Arathi (Plains Pridemane is later, same model). Creature type Beast, cat family; always hostile hunters.

## Variant census (24 images)
| Image | Form |
|---|---|
| Savannah_Prowler | maned lion (golden, dark brown mane) |
| Savannah_Highmane | maned lion |
| Savannah_Patriarch | maned lion |
| Plains_Pridemane | maned lion |
| Humar_the_Pridelord | maned lion (black) |
| Echeyakee | maned lion (white) |
| The_Rake | maned lion |
| Pitch | maned lion (black) |
| Sian-Rotam | maned lion (white/pink) |
| The_Dark_Prowler | maned lion (black) |
| Prairie_Stalker | maned lion (blue-green, Mulgore) |
| Dire_lion | maned lion (artwork) |
| Golden_King | maned lion (sitting, armoured: city NPC, not a mob) |
| Savannah_Huntress | maneless lioness / mountain lion |
| Savannah_Matriarch | maneless (greenish) |
| Mountain_Lion | maneless |
| Hulking_Mountain_Lion | maneless (red-brown) |
| Starving_Mountain_Lion | maneless |
| Feral_Mountain_Lion | maneless |
| Flatland_Cougar | maneless |
| Mountain_Cougar | maneless |
| Flatland_Prowler | maneless |
| Crag_Stalker | tiger (off-family, the tiger thread's) |
| Highland_Lashtail | raptor (wrong guess, ignored) |

Counts: maned lion 12 (11 mobs + art), maneless lioness/mountain lion 9. Both are commonplace and iconic, and the two make up the whole family, so **both are core**. Colour variants (white, black, blue-green, red-brown) are palettes of the same two models: extras (`Lion (black)` row, only if Steve asks). No casters or role variants exist (beasts).

## Must survive at phone distance
1. The sabre-toothed cat head of the shared body: long pale fangs hanging below the jaw, scowling brow, small rounded ears.
2. The maned lion: a big shaggy dark brown mane of chunky pointed locks framing the face and covering the neck, chest and shoulders, running on as a crest down the spine to mid-back.
3. A dark brown tuft on the tail tip (maned lion); the lioness's tail plain with a darker tip.
4. Golden orange coat, darker and browner along the back, cream-white belly, chin, muzzle and paws (strong two-tone).
5. Low prowling crouch, shoulders high, long tail held low with an upward curl.
6. Oversized paws with big pale hooked claws.
7. Lioness: the same cat, maneless, with a darker brown stripe along the spine (a short bristle on the nape in some shots).

## Silhouette
Head low and forward; the mane makes the maned lion's front half read twice as big as its hips. Lioness reads lean and long. Tail long, thin, low.

## Colours
Main: golden orange (~#e0902c). Supporting: brown back (~#9a5520) and dark chocolate mane (~#4a2a14, tips ~#2a160a, lighter ruddy locks ~#8a4a20 round the face). Accent: cream belly/paws/muzzle (~#f4e6c8), pale fangs and claws (#e8e4d4), amber eyes.

## Poses and animation
The shared body's wolf-rig clips: Idle, Walk, Gallop (run), Attack (pounce bite), hit react, Death. The mane is skinned to neck/head/spine so it follows the head.

## Familiarity
Anyone knows a lion and a lioness at once; the sabre fangs are the Warcraft flavour.

## Originality
Our own names (Sunhide Lion, Sunhide Huntress), our own mesh and paint; no Blizzard textures or meshes. Mane locks are chunky smooth clumps, not the Classic model's flat spike cards.

## Base
Shared big-cat body (bigcat.py: metaball body on Quaternius's Wolf.gltf rig, the tiger thread's). No KayKit quadruped rig; scoring as for the bear and tiger: Quaternius wolf rig 4/5/5/4/3/3/3, KayKit none, Quaternius Wolf mesh as is 3 (canine head). Reusing the cat body is the cheapest and keeps the family one model, as in Classic.
