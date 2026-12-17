# Renders public/icons/* and the home screen's logo (public/logo.webp) from the painted app icon: a sword planted in
# Goldmeadows grass at sunset, in a gold-trimmed frame (Steve's pick, 2026-12-17). art/icon-meadow.png (framed) and
# art/icon-meadow_bare.png (no frame, for the icons the phone crops itself) are painted by
# scripts/blender/app_icon_concepts.py, so the app icon and home match.
# Run from the repo root: python3 scripts/make-icon.py
from PIL import Image, ImageDraw

N = 1024
FRAMED = Image.open('art/icon-meadow.png').convert('RGB').resize((N, N), Image.LANCZOS)
BARE = Image.open('art/icon-meadow_bare.png').convert('RGB').resize((N, N), Image.LANCZOS)


def rounded(size: int) -> Image.Image:
    """The framed picture with its corners cut round the frame (for "any" icons and the home screen)."""
    mask = Image.new('L', (N * 2, N * 2), 0); ImageDraw.Draw(mask).rounded_rectangle([4, 4, N * 2 - 5, N * 2 - 5], N * 0.2, fill=255)
    out = FRAMED.convert('RGBA'); out.putalpha(mask.resize((N, N), Image.LANCZOS))
    return out.resize((size, size), Image.LANCZOS)


rounded(192).save('public/icons/icon-192.png')
rounded(512).save('public/icons/icon-512.png')
BARE.resize((512, 512), Image.LANCZOS).save('public/icons/maskable-512.png')  # the phone crops it (the pommel sits just inside the safe circle)
BARE.resize((180, 180), Image.LANCZOS).save('public/icons/apple-touch-icon.png')
rounded(360).save('public/logo.webp', quality=88)
print('icons and logo written')
