# Builds the Drake (models/drake source GLB) in Blender, headless, with scripts/blender/dragonkit.py: an adolescent
# dragon the size of a horse, lean and long-necked, on four legs, with wings broader than its body is long. A red
# drake: crimson scales darkening to maroon down the spine, gold belly plates, pale ivory wing membranes veined in
# rust, two horns swept back off the skull with a pair of cheek horns under them, a row of spikes down the neck and
# back, and the tail ending in a spiked club. Glowing yellow eyes.
#
#   python scripts/blender/drake.py <out dir> [variant]      (variant: black, blue; the default is red)
#
# Writes <out>/drake.glb (Idle, Run, Bite, Hit, Death), <out>/drake.blend and <out>/Drake_texture.png.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dragonkit import build, standard_parts, rgb

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = args[0]; VARIANT = args[1] if len(args) > 1 else 'red'

P = dict(
    hips=(0, 0.75, 1.25), mid=(0, 0.1, 1.32), chest=(0, -0.55, 1.42),
    neck=[(0, -0.55, 1.42), (0, -0.95, 1.78), (0, -1.2, 2.12), (0, -1.38, 2.42), (0, -1.55, 2.62)],
    head_dir=(0, -1, -0.22), head_len=0.85,
    jaw=[(0, -1.62, 2.5), (0, -2.3, 2.33)],
    tail=[(0, 0.75, 1.25), (0, 1.35, 1.1), (0, 1.95, 0.88), (0, 2.55, 0.65), (0, 3.15, 0.48), (0, 3.75, 0.38), (0, 4.3, 0.35)],
    back_leg=[(0.38, 0.75, 1.15), (0.54, 0.3, 0.8), (0.54, 0.72, 0.3), (0.54, 0.55, 0.3), (0.54, 0.3, 0.28)],
    front_leg=[(0.38, -0.5, 1.2), (0.48, -0.3, 0.8), (0.5, -0.52, 0.47), (0.5, -0.6, 0.3), (0.5, -0.85, 0.28)],
    wing=[(0.28, -0.35, 1.78), (1.15, -0.05, 2.35), (2.05, 0.05, 2.75)],
    fingers=[(3.15, 0.35, 2.95), (3.0, 1.15, 2.15), (2.35, 1.6, 1.7), (1.55, 1.6, 1.55)],
    wing_attach=(0.32, 0.9, 1.5),
    eye=((0.21, -1.86, 2.69), (0.065, 0.095, 0.045), 0.45),
)
# Low-slung, as a drake on the ground is: everything dropped by DROP (the legs' feet put back on the ground).
DROP = 0.25
def _drop(p): return (p[0], p[1], max(0.03, p[2] - DROP)) if p[2] > 0.1 else p
P = {k: ([_drop(q) for q in v] if isinstance(v, list) else (_drop(v) if k in ('hips', 'mid', 'chest', 'wing_attach') else v)) for k, v in P.items()}
P['eye'] = ((0.21, -1.86, 2.69 - DROP), (0.065, 0.095, 0.045), 0.45)
F = dict(
    trunk_r=[(0, (0.03, 0.03)), (0.05, (0.11, 0.1)), (0.09, (0.17, 0.15)), (0.14, (0.1, 0.1)), (0.35, (0.16, 0.17)),
             (0.5, (0.3, 0.33)), (0.57, (0.44, 0.47)), (0.68, (0.48, 0.55)), (0.78, (0.44, 0.55)), (0.84, (0.29, 0.33)),
             (0.92, (0.22, 0.24)), (1, (0.2, 0.22))],
    head_r=[(-0.15, (0.2, 0.21)), (0.05, (0.27, 0.27)), (0.25, (0.27, 0.25)), (0.42, (0.21, 0.18)), (0.7, (0.18, 0.14)),
            (0.92, (0.17, 0.13)), (1.0, (0.14, 0.1)), (1.04, (0.08, 0.06))],
    head_lift=[(-0.2, 0.04), (0.3, 0.07), (1.1, 0.0)],
    jaw_r=[(0, (0.16, 0.09)), (0.3, (0.15, 0.08)), (0.7, (0.12, 0.065)), (0.95, (0.09, 0.05)), (1.0, (0.05, 0.03))],
    jaw_scale=(1.2, 1.35), jaw_drop=0.03, eye_at=(0.3, 0.36), eye_r=(0.05, 0.1, 0.055), eye_tilt=14,
    teeth=[(0.45, 0.04), (0.55, 0.04), (0.64, 0.045), (0.73, 0.045), (0.82, 0.05), (0.92, 0.08)],
    horns=[((0.05, 0.12, 0.17), (-0.75, 0.3, 0.5), 0.075, (0, 0, 0.12)),
           ((0.02, 0.21, 0.02), (-0.45, 0.44, -0.04), 0.05, None),
           ((0.32, 0.17, 0.15), (0.16, 0.22, 0.3), 0.03, None)],
    spikes=[(0.2 + 0.034 * i, 0.12 + 0.13 * (1 - abs(i - 13) / 13), 0.06) for i in range(23)],
    club=[(0.09, 0.17, 0.045, (-75, -35, 0, 35, 75, 115, -115))],
    back_r=[(0.32, 0.38), (0.2, 0.22), (0.13, 0.13), (0.12, 0.08), (0.08, 0.05)],
    front_r=[(0.27, 0.3), (0.17, 0.17), (0.12, 0.12), (0.11, 0.08), (0.08, 0.05)],
    claw=0.11, spar_r=(0.07, 0.035), membrane_th=0.03,
)
PALETTES = {
    # The red drake (the Wetlands' and Grim Batol's): crimson, gold belly, ivory membranes.
    'red': dict(main=rgb(176, 34, 24), light=rgb(222, 78, 42), dark=rgb(86, 14, 14), belly=rgb(240, 190, 98),
                belly_d=rgb(176, 104, 42), mem=rgb(236, 214, 172), mem_l=rgb(252, 242, 214), mem_d=rgb(150, 58, 38),
                horn=rgb(232, 214, 170), horn_d=rgb(72, 36, 24), horn_l=rgb(255, 248, 222), tooth=rgb(252, 246, 224),
                tooth_d=rgb(200, 180, 130), spike=rgb(244, 164, 72), spike_d=rgb(112, 20, 16), mouth=rgb(84, 12, 16)),
    # The black drake (the Burning Steppes'): charcoal, ember-orange belly and membranes.
    'black': dict(main=rgb(52, 40, 40), light=rgb(92, 72, 64), dark=rgb(22, 16, 18), belly=rgb(250, 168, 70),
                  belly_d=rgb(190, 90, 30), mem=rgb(232, 96, 34), mem_l=rgb(255, 170, 70), mem_d=rgb(110, 28, 14),
                  horn=rgb(226, 206, 160), horn_d=rgb(40, 26, 20), horn_l=rgb(255, 244, 214), tooth=rgb(250, 244, 220),
                  tooth_d=rgb(190, 170, 120), spike=rgb(232, 120, 50), spike_d=rgb(40, 20, 18), mouth=rgb(90, 16, 12)),
    # The blue drake (Winterspring's and Azshara's): cobalt, pale icy belly and membranes.
    'blue': dict(main=rgb(40, 96, 196), light=rgb(90, 150, 230), dark=rgb(18, 36, 98), belly=rgb(222, 236, 248),
                 belly_d=rgb(130, 160, 200), mem=rgb(210, 220, 246), mem_l=rgb(244, 248, 255), mem_d=rgb(60, 80, 160),
                 horn=rgb(236, 230, 210), horn_d=rgb(40, 50, 90), horn_l=rgb(255, 255, 240), tooth=rgb(250, 250, 240),
                 tooth_d=rgb(190, 190, 170), spike=rgb(150, 200, 255), spike_d=rgb(24, 40, 110), mouth=rgb(60, 14, 30)),
}
EYES = {'red': (1.0, 0.82, 0.18), 'black': (1.0, 0.55, 0.08), 'blue': (0.55, 0.95, 1.0)}
A = dict(size=1.0, wing_spread=0, wing_fold=0.12, wing_sweep=0, run_flap=30, jaw_open=35, bite_flare=15, death_drop=0.5)

if __name__ == '__main__':
  name = 'Drake' if VARIANT == 'red' else f'Drake_{VARIANT}'
  build(name, P, PALETTES[VARIANT], A, lambda P: standard_parts(P, F), OUT, opts=dict(plates=34, belly_from=0.42, belly_to=0.84),
        eye_colour=EYES[VARIANT])
