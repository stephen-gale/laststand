#!/usr/bin/env python3
"""The Mage's cloth in each class of gear (Linen … Archmage's, after WoW's cloths): the KayKit Mage's palette texture
with her violet robe, magenta trim and navy underskirt recoloured to the class's (skin, hair, her hat's gold band and
the boots stay). src/ui/gearLook.ts puts each worn piece's texture on its part of the Mage.
Usage: python3 scripts/make-cloth.py <mage_texture.png>   (Adventurers pack: Characters/gltf/mage_texture.png)
Writes public/models/cloth_0.webp … cloth_5.webp (256 × 256)."""
import sys
from PIL import Image

SRC = sys.argv[1]
# The swatch grid: 8 columns × 4 rows. The Mage's robe (body, sleeves, hat), its trim (the cape, the hat's lining) and
# her underskirt.
ROBE = [(0, 1), (1, 1)]
TRIM = [(2, 1), (1, 2)]
UNDER = [(7, 1)]
# Each class: robe light → dark, trim light → dark, underskirt light → dark.
BRACKETS = [
    ('Linen', ('#c8bc9c', '#5a5038'), ('#9a7a54', '#3a2a18'), ('#7a6a50', '#2a2216')),         # undyed linen, brown trim
    ('Woollen', ('#8a8a7a', '#2e2e28'), ('#5a7a4a', '#1a2a12'), ('#5a5448', '#1a1814')),       # grey wool, moss trim
    ('Silken', ('#4a7ad0', '#0e1e4a'), ('#d8dce8', '#5a6070'), ('#2a3a6a', '#0a1020')),        # deep blue silk, silver trim
    ('Mageweave', ('#8a62d0', '#24104a'), ('#e0408a', '#4a0a2a'), ('#3a2a6a', '#100a24')),     # violet (her own), magenta
    ('Runecloth', ('#c83a3a', '#3a0808'), ('#e8b850', '#6a4210'), ('#3a1a2a', '#10060c')),     # crimson, gold trim
    ('Archmage\'s', ('#f4f0e8', '#8a8478'), ('#f0c860', '#7a5214'), ('#3a4a8a', '#0e1430')),   # white and gold
]

def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def lerp(a, b, t): return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))

src = Image.open(SRC).convert('RGB')
W, H = src.size
cw, ch = W // 8, H // 4
for n, (name, robe, trim, under) in enumerate(BRACKETS):
    im = src.copy()
    px = im.load()
    for cells, (light, dark) in ((ROBE, robe), (TRIM, trim), (UNDER, under)):
        lo, hi = hexrgb(dark), hexrgb(light)
        for cx, cy in cells:
            box = [(x, y) for x in range(cx * cw, (cx + 1) * cw) for y in range(cy * ch, (cy + 1) * ch)]
            lum = {p: sum(px[p]) / 765 for p in box}
            a, b = min(lum.values()), max(lum.values())
            for p in box: px[p] = lerp(lo, hi, 0.35 + 0.65 * (lum[p] - a) / (b - a or 1))
    im.resize((256, 256), Image.LANCZOS).save(f'public/models/cloth_{n}.webp', quality=90)
    print(name, f'cloth_{n}.webp')
