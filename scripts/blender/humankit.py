# Shared pieces for the human factions dressed on the Redmask Cutthroat's body (human.blend / human_caster.blend):
# a cloth cap laid over the head (a pirate's headscarf), a tabard laid on the body (the Crimson Oath's), an eye patch.
# Each piece is fitted by casting rays at the finished meshes, so it follows the grounded head and the slim body.
import math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import gnollkit as K
from gnollkit import V, Part, swatch_uv


def tree_of(ob):
    mw = ob.matrix_world
    return BVHTree.FromPolygons([mw @ v.co for v in ob.data.vertices], [tuple(p.vertices) for p in ob.data.polygons])


def head_cap(part, sw, head, centre, front_deg, back_deg, bones, off=0.035, na=24, nt=7):
    """A cap over the head: rays cast in from outside towards `centre`, from the crown down to `front_deg` from the top
    over the brow and `back_deg` at the nape, a little proud of whatever they hit. u runs round (0 = the face)."""
    tree = tree_of(head)
    c = V(*centre)
    def lim(a):  # (a = 0 is the face; the cap's lower edge falls from the brow to the nape)
        t = 0.5 - 0.5 * math.cos(a)
        return math.radians(front_deg + (back_deg - front_deg) * t)
    def at(a, f):
        th = lim(a) * f
        d = V(math.sin(th) * math.sin(a), -math.sin(th) * math.cos(a), math.cos(th))
        hit, nrm, _, _ = tree.ray_cast(c + d * 2.0, -d)
        p = hit if hit is not None else c + d * 0.4
        return p + d * off, d
    verts, faces, fuv = [], [], []
    verts.append(tuple(at(0, 0)[0])); fuv_top = swatch_uv(sw, 0.5, 1.0)
    for i in range(1, nt + 1):
        for k in range(na):
            verts.append(tuple(at(2 * math.pi * k / na, i / nt)[0]))
    ring = lambda i, k: 1 + (i - 1) * na + k % na
    for k in range(na):
        faces.append((0, ring(1, k), ring(1, k + 1))); fuv.append([fuv_top, swatch_uv(sw, k / na, 1 - 1 / nt), swatch_uv(sw, (k + 1) / na, 1 - 1 / nt)])
        for i in range(1, nt):
            faces.append((ring(i, k), ring(i + 1, k), ring(i + 1, k + 1), ring(i, k + 1)))
            fuv.append([swatch_uv(sw, k / na, 1 - i / nt), swatch_uv(sw, k / na, 1 - (i + 1) / nt), swatch_uv(sw, (k + 1) / na, 1 - (i + 1) / nt), swatch_uv(sw, (k + 1) / na, 1 - i / nt)])
    # (a hem: the edge turned in a little, so the cloth has thickness from below)
    n0 = len(verts)
    for k in range(na):
        p, d = at(2 * math.pi * k / na, 1.0); verts.append(tuple(p - d * off * 1.4))
    for k in range(na):
        faces.append((ring(nt, k), n0 + k, n0 + (k + 1) % na, ring(nt, k + 1))); fuv.append([swatch_uv(sw, 0.5, 0.02)] * 4)
    part.add(verts, faces, fuv, bones)
    return lambda a, f: at(a, f)


def tabard(part, sw, body, rows, w, front=True, off=0.025, flare=0.0, u0=0.0, u1=1.0, v0=0.0, v1=1.0, uvs=True):
    """A cloth panel laid on the body's front (or back): `rows` a list of (z, {bone: weight}) from the top down, its
    half-width w (a number or a list per row); each row's three points cast at the body, a little proud, and never
    tucking in under the row above (it hangs straight over the belt). `flare` pushes the lower rows out."""
    tree = tree_of(body)
    sgn = -1 if front else 1
    pts, ws = [], []
    prev = None
    for j, (z, bw) in enumerate(rows):
        hw = w[j] if isinstance(w, (list, tuple)) else w
        row = []
        for x in (-hw, 0.0, hw):
            o = V(x, sgn * 2.0, z)
            hit, _, _, _ = tree.ray_cast(o, V(0, -sgn, 0))
            y = (hit.y if hit is not None else sgn * 0.25) + sgn * off
            row.append(y)
        y = sgn * max(abs(v) for v in row)
        if prev is not None and abs(y) < abs(prev): y = prev
        y += sgn * flare * j / max(1, len(rows) - 1)
        prev = y
        for x in (-hw, 0.0, hw):
            pts.append(V(x, y, z)); ws.append(bw)
    n = len(rows)
    verts = [tuple(p) for p in pts] + [tuple(p - V(0, sgn * 0.02, 0)) for p in pts]
    W = ws + ws
    faces, fuv = [], []
    vv = lambda j: v1 - (v1 - v0) * j / (n - 1)
    uu = lambda k: u0 + (u1 - u0) * k / 2 if front else u1 - (u1 - u0) * k / 2
    inner = len(pts)
    for j in range(n - 1):
        for k in range(2):
            a, b = j * 3 + k, (j + 1) * 3 + k
            q = (a, a + 1, b + 1, b) if front else (a, b, b + 1, a + 1)
            faces.append(q)
            fuv.append([swatch_uv(sw, uu(k), vv(j)), swatch_uv(sw, uu(k + 1), vv(j)), swatch_uv(sw, uu(k + 1), vv(j + 1)), swatch_uv(sw, uu(k), vv(j + 1))] if front
                       else [swatch_uv(sw, uu(k), vv(j)), swatch_uv(sw, uu(k), vv(j + 1)), swatch_uv(sw, uu(k + 1), vv(j + 1)), swatch_uv(sw, uu(k + 1), vv(j))])
            qi = tuple(reversed([inner + i for i in q])); faces.append(qi); fuv.append([swatch_uv(sw, 0.5, 0.5)] * 4)
    for j in range(n - 1):  # (the side edges)
        for k in (0, 2):
            a, b = j * 3 + k, (j + 1) * 3 + k
            faces.append((a, b, inner + b, inner + a)); fuv.append([swatch_uv(sw, 0.02, 0.5)] * 4)
    e = (n - 1) * 3
    for k in range(2):
        faces.append((e + k, e + k + 1, inner + e + k + 1, inner + e + k)); fuv.append([swatch_uv(sw, 0.5, v0 + 0.01)] * 4)
    part.add(verts, faces, fuv, W)


def eye_centre(head, swatch=(0, 2), side=-1):
    """The middle of one eye (side -1: his right, +1: his left): the head's faces on the eye swatch, at the front."""
    uv = head.data.uv_layers.active.data; mw = head.matrix_world
    pts = []
    for p in head.data.polygons:
        u = sum(uv[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uv[i].uv.y for i in p.loop_indices) / p.loop_total
        c = mw @ p.center
        if (3 - int(v * 4), int(u * 8)) == swatch and c.y < -0.1 and c.x * side > 0.02: pts.append(c)
    return sum(pts, Vector()) / len(pts) if pts else None


def emblem_sun(u, v, cu, cv, s, rays=7):
    """An original crest: a rising sun (a half disc on a bar, rays fanned above), centred (cu, cv), size s."""
    x, y = (u - cu) / s, (v - cv) / s
    r = np.sqrt(x * x + y * y)
    disc = (r < 0.42) & (y > -0.05)
    bar = (np.abs(y + 0.12) < 0.06) & (np.abs(x) < 0.8)
    ang = np.arctan2(y, x)
    ray = (y > 0.02) & (r > 0.52) & (r < 0.95) & (np.abs(((ang / math.pi) * rays) % 1 - 0.5) < 0.18)
    return (disc | bar | ray) * 1.0
