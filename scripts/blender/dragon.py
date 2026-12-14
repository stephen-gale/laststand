# Builds the Dragon (models/wyrm source GLB: the dragon peaks' boss, the Ember Wyrm) in Blender, headless, with
# scripts/blender/dragonkit.py, grown from the Drake's joints (scripts/blender/drake.py): a grown dragon, heavier in
# the chest and haunches, its neck longer and its head bigger, crowned with three pairs of horns swept back and a
# frill of spikes at the jaw, big blade-spikes down its back and a heavier spiked club on its tail, and wings broader
# still. A black dragon of the lava: charcoal scales with a deep red sheen, a molten orange belly and membranes like
# embers, glowing red-orange eyes.
#
#   python scripts/blender/dragon.py <out dir>
#
# Writes <out>/dragon.glb (Idle, Run, Bite, Hit, Death), <out>/dragon.blend and <out>/Dragon_texture.png.
import sys, os, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dragonkit import build, standard_parts, rgb
from mathutils import Vector
import drake

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = args[0]

P = copy.deepcopy(drake.P)
# a longer neck (each joint up the neck further from the chest) and the head with it
c = Vector(P['chest'])
P['neck'] = [tuple(c + (Vector(q) - c) * 1.2) for q in P['neck']]
shift = Vector(P['neck'][-1]) - Vector(drake.P['neck'][-1])
P['jaw'] = [tuple(Vector(q) + shift) for q in P['jaw']]
eye_c = Vector(drake.P['eye'][0]) + shift
P['head_len'] = 1.0
P['jaw'][1] = tuple(Vector(P['jaw'][0]) + (Vector(P['jaw'][1]) - Vector(P['jaw'][0])) * 1.18)
P['eye'] = (tuple(eye_c + Vector((0.05, -0.08, 0.01))), (0.075, 0.11, 0.05), 0.45)
# broader wings: each finger's tip and the wrist further out from the shoulder
w0 = Vector(P['wing'][0])
P['wing'] = [tuple(w0 + (Vector(q) - w0) * 1.15) for q in P['wing']]
P['fingers'] = [tuple(w0 + (Vector(q) - w0) * 1.22) for q in P['fingers']]

F = copy.deepcopy(drake.F)
sc = lambda keys, k: [(f, (r[0] * k, r[1] * k) if isinstance(r, tuple) else r * k) for f, r in keys]
F['trunk_r'] = sc(F['trunk_r'], 1.22)
F['head_r'] = sc(F['head_r'], 1.22)
F['jaw_r'] = sc(F['jaw_r'], 1.2)
F['back_r'] = [(a * 1.25, b * 1.25) for a, b in F['back_r']]
F['front_r'] = [(a * 1.25, b * 1.25) for a, b in F['front_r']]
F['claw'] = 0.14
F['teeth'] = [(0.42, 0.05), (0.51, 0.05), (0.6, 0.055), (0.69, 0.055), (0.78, 0.06), (0.86, 0.06), (0.94, 0.1)]
F['eye_r'] = (0.06, 0.12, 0.065); F['eye_at'] = (0.3, 0.37); F['brow'] = 1.15
F['horns'] = [((0.05, 0.14, 0.2), (-0.85, 0.34, 0.62), 0.1, (0, 0, 0.15)),       # the great horns
              ((0.0, 0.24, 0.1), (-0.7, 0.55, 0.3), 0.075, (0, 0, 0.1)),         # the second pair, out to the side
              ((-0.05, 0.27, -0.05), (-0.5, 0.58, -0.08), 0.055, None),           # the third, low
              ((0.25, 0.27, -0.12), (0.1, 0.48, -0.22), 0.04, None),             # jaw frill
              ((0.42, 0.23, -0.12), (0.3, 0.42, -0.2), 0.035, None),
              ((0.34, 0.2, 0.22), (0.12, 0.3, 0.42), 0.04, None)]                # a spike off each brow
F['spikes'] = [(0.2 + 0.03 * i, 0.18 + 0.2 * (1 - abs(i - 15) / 15), 0.09) for i in range(27)]
F['club'] = [(0.09, 0.26, 0.06, (-80, -40, 0, 40, 80, 120, -120)), (0.06, 0.18, 0.045, (-60, 0, 60))]
F['spar_r'] = (0.09, 0.045)
F['trunk_n'] = 36; F['trunk_sides'] = 14; F['wing_grid'] = (7, 4)

PAL = dict(main=rgb(70, 34, 32), light=rgb(120, 54, 42), dark=rgb(26, 14, 14), belly=rgb(255, 160, 54),
           belly_d=rgb(200, 70, 20), mem=rgb(236, 100, 30), mem_l=rgb(255, 178, 70), mem_d=rgb(96, 22, 12),
           horn=rgb(232, 212, 168), horn_d=rgb(40, 24, 20), horn_l=rgb(255, 246, 220), tooth=rgb(252, 246, 224),
           tooth_d=rgb(200, 180, 130), spike=rgb(244, 140, 54), spike_d=rgb(50, 18, 14), mouth=rgb(150, 40, 10))
A = dict(size=1.25, wing_spread=0, wing_fold=0.12, wing_sweep=0, run_flap=26, jaw_open=38, bite_flare=18, death_drop=0.6)

build('Dragon', P, PAL, A, lambda P: standard_parts(P, F), OUT, opts=dict(plates=34, belly_from=0.42, belly_to=0.86),
      eye_colour=(1.0, 0.35, 0.05))
