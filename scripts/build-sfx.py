#!/usr/bin/env python3
"""Builds the game's premium sound effects into one sprite: public/sounds/sfx.ogg plus public/sounds/sfx.json.

The sources are the Sonniss #GameAudioGDC bundles (royalty-free, no credit needed, but not to be handed on "as sound
effects"), kept only in the private repo stephen-gale/questfall-sound-src (Ogg copies, one folder per bundle part and
library; docs/sounds.md says what is there). So the raw recordings never enter this public repo: only the trimmed
takes the game plays, packed end to end into one file (sfx.json gives each cue's takes as [start, length] in seconds,
which src/ui/audio.ts slices back out). One CC0 sound (OpenGameArt's Bow.wav) comes from CC0 (a folder holding it).

Usage: python3 scripts/build-sfx.py SRC CC0
  SRC  a clone of stephen-gale/questfall-sound-src
  CC0  a folder holding Bow.wav (OpenGameArt "battle sound effects", CC0; zuujis-cc0/opengameart-sound-effect-12)

Each cue is a list of takes (the game picks one at random each time); each take is one source, or several layered
(a list of layers). A source is (file name fragment, options):
  take=k   the k-th separate take in a multi-take recording (cut at its silences)
  at=s     start at s seconds          len=s   keep s seconds (else to the end of the take, at most MAXLEN)
  hit=pre  start pre seconds before the loudest moment (skips a long whoosh before an impact)
  gain=db  this layer's level against the others  delay=s   start the layer s seconds in
  rate=r   resample (r>1 higher and shorter)
Every take is faded, normalised to -1 dB peak and written mono 44.1 kHz; loudness against other sounds is set in
audio.ts (play's volume).
"""
import glob, json, os, subprocess, sys
import numpy as np

SRC, CC0 = sys.argv[1], sys.argv[2]
OUT = os.path.join(os.path.dirname(__file__), '..', 'public', 'sounds')
SR = 44100
MAXLEN = 2.5
GAP = 0.12  # silence between takes in the sprite (so a slice never bleeds into the next)

_index = None


def find(frag):
    global _index
    if _index is None:
        _index = sorted(glob.glob(os.path.join(SRC, '**', '*.ogg'), recursive=True)) + sorted(glob.glob(os.path.join(CC0, '*')))
    hits = [f for f in _index if frag in os.path.basename(f)]
    assert hits, f'no source matches {frag!r}'
    return hits[0]


_cache = {}


def load(f):
    if f not in _cache:
        raw = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
        _cache[f] = np.frombuffer(raw, np.float32).copy()
    return _cache[f]


def takes(x, thr_db=-35, gap=0.12, minlen=0.12):
    """The separate takes in a recording: runs above the threshold, split at gaps of silence (as (start, end))."""
    hop = 256; n = len(x) // hop
    env = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)); on = env > env.max() * 10 ** (thr_db / 20)
    out, i, g = [], 0, int(gap * SR / hop)
    while i < n:
        if not on[i]: i += 1; continue
        j = last = i
        while j < n and j - last < g:
            if on[j]: last = j
            j += 1
        a, b = max(0, i - 4) * hop, min(len(x), (last + 6) * hop)
        if b - a >= minlen * SR: out.append((a, b))
        i = j
    return out


def trim_tail(x, thr_db=-50):
    """Cut the quiet tail: everything after the sound last rises above thr_db below its peak."""
    hop = 256; n = len(x) // hop
    if n < 2: return x
    env = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1))
    loud = np.nonzero(env > env.max() * 10 ** (thr_db / 20))[0]
    return x[:min(len(x), (loud[-1] + 2) * hop)] if len(loud) else x


def layer(frag, take=None, at=None, len=None, hit=None, gain=0.0, delay=0.0, rate=1.0, tail=-50):
    x = load(find(frag))
    if take is not None:
        a, b = takes(x)[take]; x = x[a:b + int(0.4 * SR)]  # (a little past the take's end: room for the tail fade)
    if at is not None: x = x[int(at * SR):]
    if hit is not None:
        k = int(np.argmax(np.abs(x))); x = x[max(0, k - int(hit * SR)):]
    else:  # start at the sound, not the silence before it
        on = np.nonzero(np.abs(x) > np.abs(x).max() * 0.02)[0]
        if len_ok(on): x = x[max(0, on[0] - int(0.005 * SR)):]
    x = x[:int((len if len is not None else MAXLEN) * SR)]
    x = trim_tail(x, tail)
    if rate != 1.0:
        idx = np.arange(0, len_(x) - 1, rate); x = np.interp(idx, np.arange(len_(x)), x).astype(np.float32)
    x = x * 10 ** (gain / 20) / (np.abs(x).max() + 1e-9)
    return np.concatenate([np.zeros(int(delay * SR), np.float32), x])


len_ok = lambda a: a.size > 0
len_ = lambda a: a.shape[0]


def make(take):
    """One take: a single source or a list of layers, mixed, faded and normalised."""
    parts = [layer(*s) if isinstance(s, str) else layer(s[0], **s[1]) for s in (take if isinstance(take, list) else [take])]
    y = np.zeros(max(len_(p) for p in parts), np.float32)
    for p in parts: y[:len_(p)] += p
    fi, fo = min(len_(y), int(0.003 * SR)), min(len_(y), int(0.06 * SR))
    y[:fi] *= np.linspace(0, 1, fi); y[-fo:] *= np.linspace(1, 0, fo)
    return y * 10 ** (-1 / 20) / (np.abs(y).max() + 1e-9)


S = lambda frag, **o: (frag, o)  # a source with options

# ---------------------------------------------------------------------------------------------------------------
# The cues. Library names in docs/sounds.md. Keys are the sample keys audio.ts plays.
DD_IMPACTS = 'SWSH_SWING IMPACTS Quick Heavy'
AXE = 'Long Two-Handed Axe Flesh Hit'
SHIELD = 'Metal Shield Block Hits'
CUES = {
    # Melee: swings (David Dumais Weapon Swings and Melee Weapons, Gorification), hits on flesh, blocks, parries.
    'p_swing': [S('NormalSwings39'), S('HighSwings15'), S('Swing 3 Large 03'), S('metal knife swing - 4'), S('metal knife swing - 5'),
                S('whoosh_weapon_knife_swing_04')],
    'p_swingHeavy': [S('LowSwings31', len=0.9), S('DesignedSwings12', len=0.8), S('SWING SCRAPE Swift', len=0.8)],
    'p_hit': [S(AXE, take=0, hit=0.01, len=0.5), S(AXE, take=1, hit=0.01, len=0.5), S(AXE, take=2, hit=0.01, len=0.5), S(AXE, take=4, hit=0.01, len=0.5),
              S('from flesh - medium - 14', len=0.4), S('medium metal blade wet impact', len=0.5), S('crunchy flesh impact', hit=0.01, len=0.4),
              S('Sword Slash Impact V2 Assorted 18', hit=0.02, len=0.5)],
    'p_hitHeavy': [S('flesh and bone crunch - hard - 5', hit=0.01, len=0.6), S(DD_IMPACTS, take=1, hit=0.02, len=0.6),
                   S(DD_IMPACTS, take=4, hit=0.02, len=0.6), S(DD_IMPACTS, take=9, hit=0.02, len=0.6), S('GORESplt_Gore Designed', len=0.8)],
    'p_crit': [S('bone break wet juicy - hard - 2', len=0.8, hit=0.01, tail=-70)],
    'p_block': [S(SHIELD, take=k, hit=0.005, len=0.55) for k in range(5)] + [S('punch_blocked_02')],
    'p_parry': [S('METAL SWING HIT Weapon Swing To Metallic', hit=0.01, len=1.1), S('large metal knife ring - 8', len=1.0)],
    # The Warrior's moves.
    'p_charge': [[S('Whip By', len=1.0), S('Active Yell 19', gain=-4, delay=0.02)]],
    'p_chargeHit': [[S('4 x Punch, Body 02', take=k, len=0.45), S('GORESplt_Gore Designed', gain=-6, len=0.6)] for k in range(4)],
    'p_thunderclap': [[S('explosion_large_no_tail_03'), S('Impact - Large Space 02', gain=-3)]],
    'p_whirlwind': [S('WINDDsgn_Wind, Rush, Whoosh, Long x5 01', len=0.9)],
    'p_hammerJustice': [[S('anvil_impact_005', len=1.2), S('flesh and bone crunch - hard - 5', gain=-6, len=0.5)]],
    # Projectiles: cast_<missile> when it flies, land_<missile> where it lands (missileOf in audio.ts).
    'cast_arcaneBolt': [S('W_a_P_Spell_Whoosh_19', hit=0.2, len=0.9)],
    'land_arcaneBolt': [S('Magic_Spells_Impact_Creation20', hit=0.03, len=1.0)],
    'cast_fireBlast': [S('FIREWhsh_Whoosh Fire Deep Growl', hit=0.25, len=1.0)],
    'land_fireBlast': [S('explosion_med_long_tail_01', len=1.4)],
    'cast_frostbolt': [S('CastShort_Ice_General24', hit=0.2, len=1.2)],
    'land_frostbolt': [S('Magic_Spells_Impact_Ice13', hit=0.03, len=1.2)],
    'cast_missiles': [S('CastShort_Push14', len=1.1)],
    'land_missiles': [S('Magic_Explosion_Short19', len=1.0)],
    'cast_ignite': [S('mountain_dweller_texture_fire_whoosh_003', hit=0.25, len=1.0)],
    'land_ignite': [S('Explosion Small Blast Enemy Death', len=1.0)],
    'cast_iceLance': [S('GLASMvmt_Whoosh Glass Crystal', hit=0.25, len=1.0)],
    'land_iceLance': [S('Ice Crack hammer pull short', len=1.2)],
    'cast_pyroblast': [[S('FIREWhsh_Whoosh Fire Deep Growl', hit=0.35, len=1.4, rate=0.85), S('Whoosh,Sound Design,Blast,Watery', gain=-6, len=1.2)]],
    'land_pyroblast': [[S('explosion_large_08', len=1.8), S('explosion_med_long_tail_01', gain=-4, len=1.4)]],
    'cast_holy': [S('MAGAngl_Magic Light Spell Enchantment Potion Effect Tonal Bright 03', hit=0.2, len=1.1)],
    'land_holy': [S('Impact Hit Rapid Chord Reverb', hit=0.03, len=1.3)],
    'cast_shadow': [S('CastLong_Combo_Dark02', hit=0.25, len=1.1)],
    'land_shadow': [S('Monster Tentacle Modulated Creature Shadow', hit=0.05, len=1.0)],
    'cast_lightning': [S('CastShort_Electricity_General08', len=1.0)],
    'land_lightning': [S('ArcDesign15', hit=0.02, len=0.7)],
    'cast_waterbolt': [S('water_blast_projectile_spell_03')],
    'land_waterbolt': [S('Magic_Spells_Impact_Water_Low23', len=1.3)],
    'cast_hex': [S('GAMEMisc_Magic Creation 23', hit=0.25, len=1.2)],
    'land_hex': [S('Scary ghost impact effect', hit=0.03, len=1.4)],
    'cast_rock': [S('mountain_dweller_tool_axe_whoosh_impact_003', len=0.5)],
    'land_rock': [S('Rock_Impact_Slide_Various_Garbage_MONO_09'), S('Designed Rocks - RAW08', take=0, hit=0.02, len=1.0)],
    'cast_bow': [[S('Bow.wav'), S('PARTICLES_WHOOSH_Arrow 01', gain=-8, delay=0.03, len=0.6)]],
    'land_bow': [S('Arrow Hit Rattle', hit=0.01, len=0.7)],
    'cast_throw': [S('whoosh_weapon_knife_swing_04'), S('metal knife swing - 17')],
    # Loot and the town.
    'u_drop': [S('Ting Coins')],
    'u_epicDrop': [[S('Impact - Dark Bass 05', len=1.2), S('Power Up Bright Positive Successful', gain=-2, delay=0.05),
                    S('Magic Christmas Bells 2', at=6.72, len=2.2, gain=-5, delay=0.15)]],
    'u_pickup': [S('Money,Coins,Handle', hit=0.04)],
    'u_sell': [S('Drop In Cash Register')],
    'u_equip': [S('CLOTHFlp_Action Inventory Open Flip')],
    'u_learn': [S('Antique Books Flicking Through Pages 11', len=1.0)],
    'u_shrine': [S('MAGAngl_Magic Light Spell Enchantment Potion Effect Tonal Bright 03', len=2.2)],
    'u_hearthed': [S('Magic_Transformation03')],
    'u_bossRises': [S('Braam 035', len=3.6, tail=-40)],
    'u_die': [S('voice_male_b_death_low_09', len=2.4)],
}
# Cues that are another cue's takes (no second copy in the sprite).
ALIAS = {
    'cast_fireball': 'cast_fireBlast', 'land_fireball': 'land_fireBlast', 'cast_arcaneShot': 'cast_bow', 'land_arcaneShot': 'land_arcaneBolt',
    'cast_killShot': 'cast_bow', 'land_killShot': 'p_hitHeavy', 'land_throw': 'p_hit', 'cast_moonfire': 'cast_holy', 'land_moonfire': 'land_holy',
    'cast_hammer': 'p_swingHeavy', 'land_hammer': 'p_hammerJustice',
}


def main():
    sprite, index, t = [], {}, 0.0
    for cue, tks in CUES.items():
        index[cue] = []
        for tk in tks:
            y = make(tk)
            index[cue].append([round(t, 4), round(len_(y) / SR, 4)])
            sprite += [y, np.zeros(int(GAP * SR), np.float32)]
            t += len_(y) / SR + GAP
        print(f'{cue}: {len(tks)} take(s)')
    for a, b in ALIAS.items(): index[a] = index[b]
    x = np.concatenate(sprite)
    subprocess.run(['ffmpeg', '-v', 'quiet', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libvorbis', '-q:a', '4',
                    os.path.join(OUT, 'sfx.ogg')], input=x.astype(np.float32).tobytes(), check=True)
    json.dump(index, open(os.path.join(OUT, 'sfx.json'), 'w'), separators=(',', ':'))
    print(f'sfx.ogg: {t:.1f} s, {os.path.getsize(os.path.join(OUT, "sfx.ogg")) // 1024} KB')


main()
