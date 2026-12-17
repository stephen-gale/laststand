#!/usr/bin/env python3
"""Builds the zone music into public/sounds/music_<ground>[_N].ogg from CC0 tracks on OpenGameArt.

Steve (2026-12-17): music like WoW's, "very subtle and can sometimes be mistaken for just ambience". So every track
here is slow, soft and drum-free (strings, pads, piano, flute; picked by mood for each zone, and checked for steady
beats on spectrograms), and the game plays one now and then with long silences between (audio.ts, `setMusic`).

Sources: the zuujis-cc0 GitHub mirrors of OpenGameArt's CC0 music (github.com/zuujis-cc0/opengameart-music[-N]),
cloned into MIRROR as r-music[-N] (a blobless clone and `git checkout HEAD -- <path>` of the files below is enough).
Credits in public/sounds/CREDITS.md and on the Credits screen (main.ts).
Usage: python3 scripts/build-music.py MIRROR
Each is cut to at most CAP seconds (fading out over the last FADE), levelled to -20 LUFS, and written as stereo
Ogg Vorbis at 32 kHz, 40 kbps (soft pads don't need more).
"""
import subprocess, sys, os, glob

MIRROR = sys.argv[1]
OUT = os.path.join(os.path.dirname(__file__), '..', 'public', 'sounds')
CAP, FADE = 210, 12

# ground[_N]: (file in the mirror, seconds to start at). Several to a ground play in turn, one at a time.
MUSIC = {
    # The city (Stormwind's calm strings): Wolfgang_'s At Home and Holizna's Quiet Village.
    'town': ('r-music-57/at-home-orchestral/cinematic-calm.wav', 0),
    'town_2': ('r-music-22/quiet-village-collection/quiet_village/Quiet Village/02 HoliznaCC0 - Quiet Village 3.ogg', 0),
    # The Goldmeadows (Elwynn's open fields).
    'plains': ('r-music-8/sunset-plains/sunset_plains.wav', 0),  # Yoiyami
    'plains_2': ('r-music-46/among-mountains/relaxing_not_looped.wav', 0),  # 1khaled_khalil1
    'plains_3': ('r-music-60/springs-pastorales/spring_-_pastorale_ii_0.ogg', 0),  # Spring Spring
    # The Highbough Wilds (Ashenvale's old forest).
    'forest': ('r-music-40/shades-of-a-forest/shades_of_a_forest.flac', 0),  # Tsorthan Grove
    'forest_2': ('r-music-30/cathedral-in-the-forest-ambient-loop/forest_2_0.ogg', 0),  # congusbongus
    'forest_3': ('r-music/a-dreamy-forest/forest_1.wav', 0),  # Sen
    # Mistvale (Moonglade / Teldrassil: night elves).
    'moonwood': ('r-music-38/mists-in-the-elven-lands/08_mists_in_the_elven_lands.flac', 0),  # The Oracle
    'moonwood_2': ('r-music-6/moonlit-lullaby-for-the-lost/moonlit_lullaby_for_the_lost.flac', 0),  # Tsorthan Grove
    'moonwood_3': ('r-music-52/moonlit-clouds/moonlit_clouds.wav', 0),  # Tsorthan Grove
    'cave': ('r-music-48/dark-cavern-ambient/dark_cavern_ambient_001.ogg', 0),  # Paul Wortmann
    'cave_2': ('r-music-29/ancient-caverns-horror-ambient-loop/caverns_0.ogg', 0),  # congusbongus
    'crypt': ('r-music-29/ambience-of-a-fallen-age/ruins_of_an_ancient_culture_.wav', 0),  # Umplix
    'crypt_2': ('r-music-28/a-lurking-evil-horror-ambience/evil_0.ogg', 0),  # congusbongus
    # Duskpine Forest (Duskwood / Silverpine).
    'haunted': ('r-music-55/the-forest-of-no-memory/the_forest_of_no_memory.wav', 0),  # Tsorthan Grove
    'haunted_2': ('r-music-50/haunted-memories/haunted_memories.wav', 0),  # Umplix
    'haunted_3': ('r-music-5/lanterns-in-the-hollowed-forest/lanterns_in_the_hollowed_forest.flac', 0),  # Tsorthan Grove
    'swamp': ('r-music-29/ambience-of-a-fallen-age/a_forgotten_world.wav', 0),  # Umplix
    'swamp_2': ('r-music-22/pale-season/pale_season.flac', 0),  # Tsorthan Grove
    'desert': ('r-music-73/caught-in-the-desert-plains/telosdesert_0.ogg', 0),  # Tozan
    'desert_2': ('r-music-37/lost-in-the-desert/lost_in_the_desert.mp3', 0),  # Eldritch Grim
    # Dun Khaldar (Dun Morogh's snow).
    'snow': ('r-music-37/mevalian-winter/mevalian_winter.flac', 0),  # Tsorthan Grove
    'snow_2': ('r-music-51/kingdom-of-icereach/kingdom_of_icereach.mp3', 0),  # Tsorthan Grove
    'snow_3': ('r-music-24/sleep-snow/sleep_snow.flac', 0),  # Tsorthan Grove
    # The Ashen Steppes (Burning Steppes).
    'peaks': ('r-music-29/ambience-of-a-fallen-age/entering_the_volcano.wav', 0),  # Umplix
    'peaks_2': ('r-music-29/ambience-of-a-fallen-age/the_abyss.wav', 0),  # Umplix
    'jungle': ('r-music-18/jungle-sway-1/junglesway1_0.ogg', 0),  # Tozan
    'jungle_2': ('r-music-37/kothari-forest-glade-area/kothariforestgladearea_0.ogg', 0),  # Tozan
    'cove': ('r-music-53/shores-of-imagination/high_tide_0.flac', 0),  # Tsorthan Grove
    'cove_2': ('r-music-20/merchants-and-sea-salt/merchants_and_sea_salt.wav', 0),  # NBJDLukasAbsolute
    'canyons': ('r-music-29/ambientloading-screen-game-music-pack/monoliths.mp3', 0),  # SpringySpringo
    'canyons_2': ('r-music-67/unexplored-short-ver-orchestra-music/Unexplored short ver.mp3', 0),  # TAD
    # The Verdant Fells (the Hinterlands).
    'hinterlands': ('r-music-4/first-light-particles-%E2%80%93-cc0-atmospheric-pianoambient-track/first_light_particles_0.wav', 0),  # Yoiyami
    'hinterlands_2': ('r-music-80/grasslands-theme/DST-GrassLands.mp3', 0),  # DST
    # The Jadeblight Weald (Felwood).
    'felwood': ('r-music-44/the-winged-forest/the_winged_forest.mp3', 0),  # Tsorthan Grove
    'felwood_2': ('r-music-29/ambientloading-screen-game-music-pack/caller_0.mp3', 0),  # SpringySpringo
}

for old in glob.glob(os.path.join(OUT, 'music_*.ogg')):
    os.remove(old)
for k, (f, start) in MUSIC.items():
    src = os.path.join(MIRROR, f)
    dur = float(subprocess.run(['ffprobe', '-v', 'quiet', '-show_entries', 'format=duration', '-of', 'csv=p=0', src],
                               capture_output=True, text=True).stdout) - start
    length = min(dur, CAP)
    fade = f'afade=t=in:d=4,afade=t=out:st={length - FADE:.2f}:d={FADE}' if dur > CAP else 'afade=t=in:d=2,areverse,afade=t=in:d=3,areverse'
    subprocess.run(['ffmpeg', '-v', 'quiet', '-y', '-ss', str(start), '-t', f'{length:.2f}', '-i', src, '-ac', '2',
                    '-af', f'{fade},loudnorm=I=-20:TP=-2:LRA=11', '-ar', '32000', '-c:a', 'libvorbis', '-b:a', '40k',
                    os.path.join(OUT, f'music_{k}.ogg')], check=True)
    print('music', k, f'{length:.0f}s')
