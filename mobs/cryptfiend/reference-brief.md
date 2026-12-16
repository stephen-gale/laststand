# Crypt fiend: reference brief (2026-12-16)

## Sources opened
- warcraft.wiki.gg/wiki/Crypt_Fiend (via WebFetch: the description, the Types list, the Notable list, image names).
- warcraft.wiki.gg/wiki/Nerubians (via WebFetch: locations, image names).
- Search results for Wowhead Classic (Crypt Horror, npc 8557) and the Crypt Walker, Crypt Horror, Crypt Stalker and
  Nerubian Overseer pages (titles only; wowhead and wowpedia are blocked here).
- 32 images from the wiki's image host (static.wikia.nocookie.net/wowpedia), sheeted and looked at (census sheet in
  the project files, cryptfiend/census.jpg). Not committed (Blizzard's).

## What it is
The Scourge's crypt fiends: nerubians raised in undeath, "large, mummified creatures, a cross between humans and
spiders: six spindly arachnid legs and heavily bandaged human torsos". Classic: Eastern Plaguelands (Plaguewood,
Terrorweb Tunnel: Crypt Fiend, Crypt Walker, Crypt Horror, Crypt Slayer, Crypt Stalker, Nerubian Overseer),
Stratholme (Crypt Crawler, Crypt Beast, Nerub'enkan), Razorfen Downs (Tuten'kash), Blackrock Depths (Anub'shiah),
Naxxramas's Arachnid Quarter (Crypt Reaver, Crypt Guard, Tomb Horror, Necro Stalker). Undead, hostile, melee.

## Census (one line per image)
| Image | Group | Role |
|---|---|---|
| Crypt_Fiend | purple fiend | base melee |
| Crypt_Crawler | purple fiend | base melee |
| Crypt_Slayer | purple fiend | base melee |
| Anok'suten | purple fiend | named, base |
| Crypt_Beast | crimson fiend | base melee |
| Crypt_Guard | crimson fiend | base (Naxx guard) |
| Nerubis_Centurion | crimson fiend | base |
| Crypt_Horror | gold fiend | base melee |
| Crypt_Stalker | teal fiend | base melee |
| Crypt_Walker | teal fiend | base melee |
| Nerubian_Overseer | teal fiend | elite (bigger) |
| Anub'shiah | teal fiend | named, base |
| Tomb_Stalker | teal fiend | base |
| Necrofiend_(Scholomance) | teal fiend | base |
| Nerubis_Guard | teal fiend | base |
| Anub'ar_Crypt_Fiend | teal fiend | base (Northrend) |
| En'kilah_Crypt_Fiend | purple fiend, no abdomen hair | base (Northrend) |
| High_Priest_Talet-Kha | purple fiend | named, base |
| Tomb_Fiend | green fiend | base |
| Tomb_Horror | teal fiend | base |
| Tomb_Reaver | green fiend | base |
| Crypt_Reaver | gold/black, low | base (dark angle) |
| CryptFiendSots | concept art | base look |
| Crypt_Fiend_TCG | card art | base look |
| Excluded: Ahn'kahar_Watcher, Ahn'kahar_Web_Winder | living nerubians (another look) | |
| Excluded: Anub'Rekhan | crypt lord boss | |
| Excluded: Tuten'kash | boss | |
| Excluded: Crypt_Keeper_HS, Nerubian, Nerubian_female_early | Hearthstone / nerubian concept art | |
| Excluded: Necro_Stalker | a plain spider | |

Excluded 8 of 32 (a quarter: under the gate's third). The 24 left share one look (24/24): one model in many coats,
all melee. One core form; the elite overseer and the crypt lord boss are extras.

## Core look (seen in most of the group)
1. A gaunt, hunched human torso standing up out of a low spider body.
2. Six spindly legs wrapped in bands like a mummy's (purple in the commonest coat).
3. Pale bone plates at the knees, pointing up; pale hooked feet.
4. A great dark, hairy abdomen behind, bristling with quills.
5. Two long pale curved horns rising off the back over the abdomen.
6. A long beetle-like skull with a dark crest of quills, mandibles hanging under it, small glowing eyes.
7. Two arms ending in long pale talons, held forward.
8. An olive ribbed belly down the torso's front, a gold sash at the waist, heavy bone shoulders.

Silhouette: tall at the front (head above the arching knees), long and low behind (abdomen), wide (legs splayed).
Colours: main purple bands; supporting bone white with a lilac shade and violet-black hair; accents olive belly,
gold sash, green eyes. Colour variants: teal (variant-a), gold (variant-b); green and crimson also seen.
Poses: lunging rake with both talons; scuttling walk; slumping death.

## Base choice
| Base | Body plan | Silhouette | Rig | Clips | Parts | Props | Little new geometry | Total |
|---|---|---|---|---|---|---|---|---|
| Quaternius Easy Enemy Spider rig (silithid reaver's road) | 5 | 4 | 5 | 4 | 3 | 2 | 3 | 26 |
| KayKit Barbarian torso on new spider-leg bones (centaurkit road) | 4 | 4 | 3 | 2 | 4 | 3 | 2 | 22 |
| KayKit Rogue on its own, legs hidden | 1 | 1 | 5 | 3 | 4 | 3 | 1 | 18 |
KayKit has no spider body, so Quaternius's spider rig wins: its front pair moved up to the shoulders become the arms
(the attack lunges and swings them), the other six walk. Spider_Jump is a two-metre leap, so Hit is made from its
crouch; Spider_Death rolls onto the back (which would bury the torso), so Death is rekeyed into a forward slump with
the legs splayed.

## Familiarity and originality
A spider-centaur undead reads at once even to non-WoW players (drider, mummy). Our own: the name (Gravespinner
Fiend), our own shapes and paint (no Blizzard mesh or texture), a gold sash and crested beetle skull drawn our way.
