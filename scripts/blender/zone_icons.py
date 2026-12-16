"""Each wild zone's icon for the flight master's list (Steve, 2026-12-16: "give each zone an icon to help with
recognition"), painted the same way as the ability icons (ability_icons.py's kit): the zone's symbol from game-icons
(CC BY, credited; `zone_<kind>` in src/ui/gameIcons.ts, listed in scripts/icons.py) raised into a painted relief over a
dark backdrop glowing in the zone's colour, through the Kuwahara filter.

    python3.11 scripts/blender/zone_icons.py -- <unused> <out dir> [zone ...]

Writes <out dir>/<zone>.png at 512 px; the game takes them as 96 px webp in public/zones/ (system python3 with PIL):
    python3 -c "import glob,os;from PIL import Image;[Image.open(f).convert('RGB').resize((96,96),Image.LANCZOS).save('public/zones/'+os.path.basename(f)[:-4]+'.webp',quality=88) for f in glob.glob('<out dir>/*.png')]"
"""
import bpy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ability_icons import reset, backdrop, lights, glyph, solid, star, ring, rgb, OUT, ONLY

# zone: (backdrop glow, backdrop dark, rim light, the symbol's colour, its glow, extras)
ZONE_ICONS = {
    'plains':      ('#e0b040', '#2e2004', '#fff0b0', '#f0c860', 0.15, None),  # the Goldmeadows (Elwynn, Westfall): wheat
    'barrens':     ('#d8a050', '#2c1806', '#ffe0a0', '#7cc46a', 0.1, None),   # the Sunparched Wilds: an oasis palm
    'haunted':     ('#5a6ab0', '#0a0c22', '#c0ccff', '#b8bcd0', 0.1, None),   # Duskpine (Silverpine, Duskwood): a wolf howling at the moon
    'canyons':     ('#d0603a', '#2c0c06', '#ffc0a0', '#e8a070', 0.05, None),  # Skyspire (Stonetalon, Thousand Needles): a harpy
    'moonwood':    ('#7a5ad8', '#140a30', '#d0c0ff', '#c8b8f0', 0.25, None),  # Mistvale (Ashenvale): an owl of the night woods
    'jungle':      ('#3aa84a', '#06240c', '#b0ffb0', '#f0902a', 0.05, None),  # Thornmaw (Stranglethorn): a tiger
    'swamp':       ('#8a7a3a', '#1a1606', '#e0e0a0', '#8ab84a', 0.05, None),  # the Weeping Fen: a frog
    'hinterlands': ('#4aa0a0', '#06201e', '#c0fff0', '#e8d8b0', 0.05, None),  # the Verdant Fells (Hinterlands): a gryphon
    'forest':      ('#5aa040', '#0a2008', '#d0ffb0', '#6aa83a', 0.05, None),  # the Highbough Wilds (Feralas): a great oak
    'desert':      ('#e09030', '#2e1404', '#ffd890', '#c88a3a', 0.05, None),  # the Sunscorch Expanse (Tanaris): a scorpid
    'cove':        ('#2a8ac8', '#04182c', '#b0e8ff', '#a8b8c8', 0.05, None),  # the Sorrowtide Coast (Azshara): an anchor
    'crater':      ('#e05a2a', '#2c0a04', '#ffb890', '#6a9a40', 0.05, None),  # Emberfern Crater (Un'Goro): a devilsaur
    'felwood':     ('#5ad03a', '#0a2006', '#c8ffa0', '#9af060', 0.9, None),   # the Jadeblight Weald (Felwood): a corrupted tree, fel-lit
    'peaks':       ('#e0401a', '#300604', '#ffa070', '#5a3430', 0.05, None),  # the Ashen Steppes (Burning Steppes): a black dragon
    'plague':      ('#9ab030', '#18200a', '#e8ff90', '#d8d8b8', 0.05, None),  # the Blighted Marches (Plaguelands): a skull
    'snow':        ('#6ac0f0', '#06203a', '#e0f8ff', '#e8f8ff', 0.4, None),   # Dun Khaldar (Winterspring): a snowflake
}

def tidy(cu, eps=1e-3):
    """Each outline rebuilt without doubled points (where a segment ends where the next begins, or the outline closes on
    its start): the importer keeps them, and filling a shape with a zero-length edge can leave a stray sliver, a thin
    line across the icon. Scraps of fewer than three points are dropped."""
    shapes = []
    for sp in cu.splines:
        pts = [[p.co.copy(), p.handle_left.copy(), p.handle_right.copy()] for p in sp.bezier_points]
        out = []
        for q in pts:
            if out and (q[0] - out[-1][0]).length < eps: out[-1][2] = q[2]  # (merged: the first's way in, the second's way out)
            else: out.append(q)
        if len(out) > 1 and (out[0][0] - out[-1][0]).length < eps: out[0][1] = out[-1][1]; out.pop()
        if len(out) >= 3: shapes.append(out)
    cu.splines.clear()
    for pts in shapes:
        sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1); sp.use_cyclic_u = True
        for p, (co, hl, hr) in zip(sp.bezier_points, pts):
            p.handle_left_type = p.handle_right_type = 'FREE'; p.co, p.handle_left, p.handle_right = co, hl, hr


os.makedirs(OUT, exist_ok=True)
for k, (hot, dark, rim, col, glow, extra) in ZONE_ICONS.items():
    if ONLY and k not in ONLY: continue
    sc = reset()
    backdrop(rgb(hot), rgb(dark)); lights(rgb(rim))
    o = glyph(f'zone_{k}', 3.0, solid(f'zone_{k}', rgb(col), 0.45, glow), depth=0.2)
    tidy(o.data)
    if extra: extra()
    sc.render.filepath = os.path.join(OUT, k + '.png')
    bpy.ops.render.render(write_still=True)
    print('wrote', k)
