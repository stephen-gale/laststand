# Builds the Dragon Whelp (models/whelp source GLB) in Blender, headless, with scripts/blender/dragonkit.py: a dragon
# hatchling half a man's height, all head and chest: a big rounded skull with a short snout and a toothy grin, huge
# glowing eyes, two horns swept back, a chest held up off short legs, a thin tail with a little spade at its end, and
# wings raised in a V, bigger than it needs. A red whelp: bright crimson, an orange-gold belly, orange membranes.
#
#   python scripts/blender/whelp.py <out dir> [variant]      (variant: black, green; the default is red)
#
# Writes <out>/whelp.glb (Idle, Run, Bite, Hit, Death), <out>/whelp.blend and <out>/Whelp_texture.png.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dragonkit import build, standard_parts, rgb

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = args[0]; VARIANT = args[1] if len(args) > 1 else 'red'

P = dict(
    hips=(0, 0.3, 0.52), mid=(0, 0.05, 0.63), chest=(0, -0.2, 0.78),
    neck=[(0, -0.2, 0.78), (0, -0.3, 0.95), (0, -0.36, 1.08)],
    head_dir=(0, -1, -0.12), head_len=0.6,
    jaw=[(0, -0.42, 0.99), (0, -0.93, 0.92)],
    tail=[(0, 0.3, 0.52), (0, 0.6, 0.38), (0, 0.9, 0.27), (0, 1.2, 0.2), (0, 1.5, 0.19), (0, 1.75, 0.24)],
    back_leg=[(0.2, 0.3, 0.48), (0.29, 0.08, 0.3), (0.29, 0.28, 0.12), (0.29, 0.2, 0.03), (0.29, 0.04, 0.02)],
    front_leg=[(0.2, -0.16, 0.66), (0.27, -0.14, 0.4), (0.28, -0.28, 0.15), (0.28, -0.32, 0.03), (0.28, -0.45, 0.02)],
    wing=[(0.15, -0.08, 0.95), (0.45, 0.06, 1.25), (0.8, 0.1, 1.55)],
    fingers=[(1.28, 0.28, 1.78), (1.22, 0.62, 1.3), (0.95, 0.76, 1.0), (0.6, 0.7, 0.88)],
    wing_attach=(0.18, 0.36, 0.72),
    eye=((0.245, -0.6, 1.18), (0.05, 0.065, 0.045), 0.5),
)
F = dict(
    trunk_r=[(0, (0.02, 0.02)), (0.05, (0.05, 0.04)), (0.3, (0.08, 0.08)), (0.5, (0.15, 0.16)), (0.62, (0.27, 0.28)),
             (0.74, (0.3, 0.31)), (0.85, (0.25, 0.28)), (0.93, (0.17, 0.18)), (1, (0.16, 0.17))],
    head_r=[(-0.15, (0.23, 0.24)), (0.05, (0.31, 0.3)), (0.28, (0.31, 0.29)), (0.45, (0.24, 0.2)), (0.7, (0.2, 0.15)),
            (0.92, (0.19, 0.14)), (1.0, (0.16, 0.11)), (1.04, (0.09, 0.07))],
    head_lift=[(-0.2, 0.03), (0.3, 0.06), (1.1, 0.0)],
    jaw_r=[(0, (0.15, 0.08)), (0.3, (0.14, 0.07)), (0.7, (0.12, 0.06)), (0.95, (0.09, 0.05)), (1.0, (0.04, 0.03))],
    jaw_scale=(1.25, 1.4), jaw_drop=0.03, eye_at=(0.3, 0.37), eye_r=(0.045, 0.085, 0.06), eye_tilt=10, brow=0.8,
    teeth=[(0.5, 0.028), (0.6, 0.028), (0.7, 0.03), (0.8, 0.03), (0.9, 0.045)],
    horns=[((0.08, 0.11, 0.17), (-0.55, 0.19, 0.42), 0.055, (0, 0, 0.07)),
           ((0.12, 0.23, 0.0), (-0.22, 0.36, 0.04), 0.035, None)],
    spikes=[(0.45 + 0.04 * i, 0.05 + 0.03 * (1 - abs(i - 7) / 7), 0.03) for i in range(13)],
    club=[(0.05, 0.08, 0.03, (-90, 90))],
    back_r=[(0.17, 0.21), (0.11, 0.12), (0.075, 0.075), (0.075, 0.05), (0.05, 0.03)],
    front_r=[(0.13, 0.15), (0.085, 0.085), (0.065, 0.065), (0.065, 0.045), (0.045, 0.03)],
    claw=0.06, spar_r=(0.045, 0.022), membrane_th=0.02, wing_grid=(5, 3), sag=0.3, trunk_n=24,
)
PALETTES = {
    'red': dict(main=rgb(200, 40, 28), light=rgb(236, 96, 50), dark=rgb(104, 16, 14), belly=rgb(255, 196, 92),
                belly_d=rgb(214, 110, 40), mem=rgb(246, 150, 52), mem_l=rgb(255, 214, 110), mem_d=rgb(150, 34, 20),
                horn=rgb(236, 220, 180), horn_d=rgb(60, 30, 22), horn_l=rgb(255, 250, 230), tooth=rgb(255, 250, 232),
                tooth_d=rgb(210, 190, 140), spike=rgb(250, 170, 80), spike_d=rgb(120, 20, 16), mouth=rgb(90, 12, 16)),
    # The black whelp (Redridge's and the Burning Steppes'): near-black brown, tan-orange belly, orange membranes.
    'black': dict(main=rgb(54, 40, 34), light=rgb(96, 72, 58), dark=rgb(22, 16, 14), belly=rgb(244, 170, 90),
                  belly_d=rgb(176, 96, 40), mem=rgb(240, 132, 44), mem_l=rgb(255, 196, 96), mem_d=rgb(110, 34, 16),
                  horn=rgb(226, 210, 170), horn_d=rgb(36, 24, 20), horn_l=rgb(255, 246, 220), tooth=rgb(250, 244, 222),
                  tooth_d=rgb(190, 170, 120), spike=rgb(220, 120, 50), spike_d=rgb(36, 20, 16), mouth=rgb(90, 16, 12)),
    # The green whelp (Feralas's and the Swamp of Sorrows'): leaf green, yellow belly, yellow-green membranes.
    'green': dict(main=rgb(54, 150, 48), light=rgb(120, 200, 70), dark=rgb(20, 70, 26), belly=rgb(246, 230, 110),
                  belly_d=rgb(170, 150, 50), mem=rgb(200, 210, 80), mem_l=rgb(246, 246, 150), mem_d=rgb(40, 100, 30),
                  horn=rgb(236, 226, 190), horn_d=rgb(40, 50, 26), horn_l=rgb(255, 255, 230), tooth=rgb(255, 252, 232),
                  tooth_d=rgb(200, 190, 140), spike=rgb(230, 220, 90), spike_d=rgb(24, 60, 22), mouth=rgb(70, 16, 20)),
}
EYES = {'red': (1.0, 0.85, 0.2), 'black': (0.4, 1.0, 0.3), 'green': (1.0, 0.95, 0.3)}
A = dict(size=0.45, wing_spread=8, wing_fold=0.08, wing_sweep=0, run_flap=30, jaw_open=40, bite_flare=20, death_drop=0.22)

name = 'Whelp' if VARIANT == 'red' else f'Whelp_{VARIANT}'
build(name, P, PALETTES[VARIANT], A, lambda P: standard_parts(P, F), OUT,
      opts=dict(plates=26, belly_from=0.5, belly_to=0.95, scale_rows=40, scale_cols=12), eye_colour=EYES[VARIANT])
