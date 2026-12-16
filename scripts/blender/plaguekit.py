# The plague's marks, painted over a beast's atlas (the plagued bear and plagued boar: bear.py, boar.py). Classic's
# diseased beasts (Diseased Grizzly, Mange, the Angerclaws, Plagued Swine, Hamhide) are the healthy model in a sickly
# skin: round sores with dark-red rims and yellow-green pus, raw red gashes down the flanks with pale rib bars showing
# through, a washed-out greyish-violet coat. All painted, no new geometry: the beast's world position and normal are
# baked into the atlas (so a mark runs across UV seams unbroken), and the marks laid on in numpy.
import numpy as np


def bake_vec(bpy, mats, img, which):
    """Bakes the surface's world 'Position' (as p * 0.25 + 0.5) or 'Normal' (n * 0.5 + 0.5) into img; returns (RES, RES, 3).
    The caller selects the parts, sets the active object and the rest pose first."""
    for m in mats:
        nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
        geo = N('ShaderNodeNewGeometry')
        ma = N('ShaderNodeVectorMath'); ma.operation = 'MULTIPLY_ADD'
        k = 0.25 if which == 'Position' else 0.5
        L(geo.outputs[which], ma.inputs[0]); ma.inputs[1].default_value = (k, k, k); ma.inputs[2].default_value = (0.5, 0.5, 0.5)
        em = N('ShaderNodeEmission'); L(ma.outputs[0], em.inputs[0])
        L(em.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
        t = N('ShaderNodeTexImage'); t.image = img; nt.nodes.active = t
    bpy.context.scene.cycles.samples = 1
    bpy.ops.object.bake(type='EMIT')
    res = img.size[0]
    a = np.array(img.pixels[:], dtype=np.float32).reshape(res, res, 4)[..., :3]
    k = 0.25 if which == 'Position' else 0.5
    return (a - 0.5) / k


def _noise3(pos, scale, seed):
    """Cheap smooth 3D noise in -1..1: a few random plane waves (enough to make an edge ragged)."""
    rng = np.random.default_rng(seed); n = np.zeros(pos.shape[:2], np.float32)
    for _ in range(6):
        d = rng.normal(size=3); d /= np.linalg.norm(d)
        n += np.sin(pos @ (d * scale * rng.uniform(0.7, 1.4)).astype(np.float32) + rng.uniform(0, 6.3))
    return n / 6 ** 0.5


def _spots(pos, valid, n, rmin, rmax, rng, keep_out=None, spread=1.6):
    pts = pos[valid]
    cand = pts[rng.choice(len(pts), size=min(len(pts), n * 40), replace=False)]
    if keep_out is not None: cand = cand[[not keep_out(p) for p in cand]]
    centres, radii = [], []
    for p in cand:
        r = rng.uniform(rmin, rmax)
        if all(np.linalg.norm(p - c) > (r + rc) * spread for c, rc in zip(centres, radii)):
            centres.append(p); radii.append(r)
        if len(centres) == n: break
    d = np.full(pos.shape[:2], 9.0, np.float32)
    for c, r in zip(centres, radii):
        d = np.minimum(d, np.linalg.norm(pos - c, axis=-1) / r)
    return d


def sores(pos, valid, n, rmin, rmax, seed=5, keep_out=None):
    """Plague sores: n ragged dark-red patches picked on the valid surface, each crowded with small raised blisters.
    Returns (patch, rim, blister, pit): the patch's raw red, its dark ragged edge, the blisters' pus, their dark tips."""
    rng = np.random.default_rng(seed)
    d = _spots(pos, valid, n, rmin, rmax, rng, keep_out)
    d = d + 0.3 * _noise3(pos, 2.4 / rmin, seed + 1) + 0.15 * _noise3(pos, 6.0 / rmin, seed + 2)  # (a ragged edge)
    patch = np.clip((1.05 - d) / 0.4, 0, 1)
    rim = np.clip(1 - np.abs(d - 0.95) / 0.3, 0, 1) * (1 - patch * 0.6)
    # Blisters: a few raised bumps in each patch, swelling from its raw red to a pale yellow top.
    db = _spots(pos, valid & (d < 0.8), n * 4, rmin * 0.3, rmin * 0.52, rng, spread=1.25)
    blister = np.clip((1.0 - db) / 0.7, 0, 1) ** 0.8 * patch
    pit = np.clip((0.14 - db) / 0.08, 0, 1) * patch
    v = valid.astype(np.float32)
    return patch * v, rim * v, blister * v, pit * v


def gashes(pos, nrm, valid, f_axis, f0, f1, z0, z1, count, width, slant=0.45, seed=3):
    """Raw claw-rake stripes down the flanks (the sides only, not the back or belly) between f0..f1 along f_axis and
    z0..z1 high, leaning back by slant, each a different length. Returns (gash, bar): the red wound, and a pale rib bar
    down the middle of each."""
    rng = np.random.default_rng(seed)
    f = pos @ np.asarray(f_axis, np.float32) + slant * pos[..., 2]
    side = np.clip((np.abs(nrm[..., 0]) - 0.4) / 0.3, 0, 1)
    period = (f1 - f0) / count
    k = np.clip(np.floor((f - f0) / period), 0, count - 1).astype(int)
    lo = z0 + rng.uniform(0, 0.25, count)[k] * (z1 - z0); hi = z1 - rng.uniform(0, 0.25, count)[k] * (z1 - z0)
    z = pos[..., 2]; fade = 0.12 * (z1 - z0)
    win = (np.clip((f - f0) / 0.05, 0, 1) * np.clip((f1 - f) / 0.05, 0, 1)
           * np.clip((z - lo) / fade, 0, 1) * np.clip((hi - z) / fade, 0, 1))
    ph = np.abs(((f - f0) / period) % 1.0 - 0.5) * period  # distance to the nearest stripe's middle
    taper = np.clip(np.minimum(z - lo, hi - z) / (0.35 * (z1 - z0)), 0.35, 1)  # (narrower at the ends)
    w = width * taper
    gash = np.clip((w - ph) / (w * 0.5), 0, 1) * win * side * valid
    bar = np.clip((w * 0.3 - ph) / (w * 0.15), 0, 1) * win * side * valid
    return gash, bar


def mix(a, b, t): return a * (1 - t) + b * t


def overlay(col, ao, marks, gash, bar, P):
    """Lays the marks on an atlas already painted (col, with its occlusion ao). marks = sores()'s four masks; P holds
    rim, raw, pus, pit, wound, bone."""
    patch, rim, blister, pit = marks
    ao = ao if ao.ndim == 3 else ao[..., None]
    col = mix(col, P['wound'] * ao, gash[..., None] * 0.92)
    col = mix(col, P['bone'] * ao, bar[..., None])
    col = mix(col, P['rim'] * ao, rim[..., None] * 0.6)
    col = mix(col, P['raw'] * ao, patch[..., None] * 0.85)
    col = mix(col, P['pus'] * ao, blister[..., None] * 0.95)
    col = mix(col, P['pit'] * ao, pit[..., None] * 0.8)
    return np.clip(col, 0, 1)
