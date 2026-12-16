# Puts pieces of Quaternius's Ultimate Modular Men outfits (CC0; models branch modular_men/) on our KayKit-rig
# humanoids. The pack's men are full-grown (1.8 m, long legs, small heads) and ours are KayKit-shaped (short legs, big
# heads), so a piece can't simply be parented: each vertex is carried from the pack's rig to ours bone segment by
# bone segment (trunk, upper and lower arms, upper and lower legs, feet). Along a segment it keeps its place between
# the joints; across it, its distance from the bone is scaled by how much thicker our body is there than the pack's
# outfit; feet go box to box. The segments are blended by the vertex's own skin weights, so joints stay smooth. Then
# anything left inside our body is pushed out to just above its surface, and the weights are renamed onto our bones.
#
#   import outfitkit as O
#   ob = O.transfer(gltf_path, 'King_Legs', rig, [body meshes], keep=['Metal', 'Metal_Dark'], swatches={...}, material=mat)
#
# keep: the pack materials whose faces are kept (the rest are cut away, e.g. the cloth under a greave); swatches: each
# kept material's atlas swatch (gnollkit.swatch_uv), every face's UVs set to that swatch's middle.
import bpy, bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import gnollkit as K

# The pack's bones -> ours (fingers go to the hand).
BONES = {'Root': 'hips', 'Body': 'hips', 'Hips': 'hips', 'Abdomen': 'spine', 'Torso': 'spine', 'Chest': 'chest', 'Neck': 'chest',
         'Head': 'head', 'Shoulder': 'chest', 'UpperArm': 'upperarm', 'LowerArm': 'lowerarm', 'Wrist': 'hand',
         'UpperLeg': 'upperleg', 'LowerLeg': 'lowerleg', 'Foot': 'foot', 'PT': 'foot'}
FINGERS = ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb')


def our_bone(name):
    base, _, side = name.partition('.')
    if base.rstrip('1234') in FINGERS: return f'hand.{side.lower()}'
    b = BONES.get(base)
    return None if b is None else (f'{b}.{side.lower()}' if side else b)


def segment_of(name):
    """Which segment a pack bone moves with."""
    base, _, side = name.partition('.')
    s = side.lower()
    if base in ('UpperArm',): return f'uarm.{s}'
    if base in ('LowerArm', 'Wrist') or base.rstrip('1234') in FINGERS: return f'larm.{s}'
    if base == 'UpperLeg': return f'uleg.{s}'
    if base == 'LowerLeg': return f'lleg.{s}'
    if base in ('Foot', 'PT'): return f'foot.{s}'
    return 'trunk'


def _pack_rig(path):
    """Imports a pack character; returns its rig and meshes (in rest pose)."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    rig = next(o for o in new if o.type == 'ARMATURE')
    return rig, new


def _world_verts(obs):
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for o in obs:
        e = o.evaluated_get(dg); m = e.to_mesh()
        out += [o.matrix_world @ v.co for v in m.vertices]
        e.to_mesh_clear()
    return np.array([tuple(v) for v in out])


def transfer(path, mesh_name, rig, body, keep=None, swatches=None, material=None, margin=0.012, name=None, cut=None):
    """Carries `mesh_name` from the pack file `path` onto `rig` (ours), fitted round the `body` meshes. `cut(v)` may
    say which faces (by their centre, in our space after fitting) to drop as well."""
    prs = rig.data.pose_position
    rig.data.pose_position = 'REST'
    bpy.context.view_layer.update()
    acts = set(bpy.data.actions)
    src_rig, new = _pack_rig(path)
    src_rig.data.pose_position = 'REST'
    for o in new:
        if o.type == 'MESH' and o.animation_data: o.animation_data_clear()
    bpy.context.view_layer.update()
    ob = next(o for o in new if o.type == 'MESH' and o.name.split('.')[0] == mesh_name)
    for o in new:
        if o is not ob and o is not src_rig: bpy.data.objects.remove(o)

    # Keep only the wanted materials' faces.
    if keep is not None:
        idx = {k for k, m in enumerate(ob.data.materials) if m and m.name.split('.')[0] in keep}
        bm = bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in idx], context='FACES')
        bm.to_mesh(ob.data); bm.free()
    for ca in list(ob.data.color_attributes): ob.data.color_attributes.remove(ca)

    S = {b.name: (src_rig.matrix_world @ b.head_local, src_rig.matrix_world @ b.tail_local) for b in src_rig.data.bones}
    T = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
    # Segment lines (axis index, source start/end, target start/end).
    segs = {'trunk': (2, S['Hips'][0], S['Neck'][0], T['hips'][0], T['head'][0])}
    for s in 'lr':
        u = s.upper()
        segs[f'uarm.{s}'] = (0, S[f'UpperArm.{u}'][0], S[f'UpperArm.{u}'][1], T[f'upperarm.{s}'][0], T[f'upperarm.{s}'][1])
        segs[f'larm.{s}'] = (0, S[f'LowerArm.{u}'][0], S[f'Wrist.{u}'][0], T[f'lowerarm.{s}'][0], T[f'wrist.{s}'][0])
        segs[f'uleg.{s}'] = (2, S[f'UpperLeg.{u}'][0], S[f'UpperLeg.{u}'][1], T[f'upperleg.{s}'][0], T[f'upperleg.{s}'][1])
        segs[f'lleg.{s}'] = (2, S[f'LowerLeg.{u}'][0], S[f'LowerLeg.{u}'][1], T[f'lowerleg.{s}'][0], T[f'lowerleg.{s}'][1])

    # Per-vertex segment weights.
    me = ob.data
    gname = {g.index: g.name for g in ob.vertex_groups}
    V0 = np.array([tuple(ob.matrix_world @ v.co) for v in me.vertices])
    W = []
    for v in me.vertices:
        w = {}
        for g in v.groups:
            if g.weight > 1e-4: w[segment_of(gname[g.group])] = w.get(segment_of(gname[g.group]), 0) + g.weight
        W.append(w)

    # Our body's points, sorted to segments by their own skin weights (for the thickness).
    tb = _world_verts(body)
    tw = []
    for o in body:
        names = {g.index: g.name for g in o.vertex_groups}
        for v in o.data.vertices:
            best = max(v.groups, key=lambda g: g.weight, default=None)
            tw.append(names.get(best.group, '') if best else '')
    tw = np.array(tw)
    TSEG = {'trunk': ('hips', 'spine', 'chest'), 'uarm': ('upperarm',), 'larm': ('lowerarm', 'wrist', 'hand'),
            'uleg': ('upperleg',), 'lleg': ('lowerleg',), 'foot': ('foot', 'toes')}

    def tpts(seg):
        kind, _, s = seg.partition('.')
        names = [f'{b}.{s}' if s else b for b in TSEG[kind]]
        return tb[np.isin(tw, names)]

    def spts(seg):
        return V0[np.array([max(w, key=w.get) == seg if w else False for w in W])]

    def radial(pts, ax, a, b):
        """RMS distance from the a-b line per cross axis."""
        if len(pts) == 0: return None
        a, b = np.array(a), np.array(b)
        t = np.clip((pts[:, ax] - a[ax]) / (b[ax] - a[ax]), -0.5, 1.5)
        line = a[None] + t[:, None] * (b - a)[None]
        d = pts - line
        return np.sqrt(np.mean(d ** 2, axis=0)) + 1e-4

    maps = {}
    for seg, (ax, s0, s1, t0, t1) in segs.items():
        rs, rt = radial(spts(seg), ax, s0, s1), radial(tpts(seg), ax, t0, t1)
        k = np.ones(3) if rs is None or rt is None else np.clip(rt / rs, 0.4, 3.0)
        maps[seg] = (ax, np.array(s0), np.array(s1), np.array(t0), np.array(t1), k)
    for s in 'lr':
        sp, tp = spts(f'foot.{s}'), tpts(f'foot.{s}')
        if len(sp) and len(tp): maps[f'foot.{s}'] = ('box', sp.min(0), sp.max(0), tp.min(0), tp.max(0), None)

    def carry(p, seg):
        m = maps.get(seg) or maps['trunk']
        if m[0] == 'box':
            _, lo, hi, tlo, thi, _ = m
            return tlo + (p - lo) / np.maximum(hi - lo, 1e-4) * (thi - tlo)
        ax, s0, s1, t0, t1, k = m
        t = (p[ax] - s0[ax]) / (s1[ax] - s0[ax])
        on_s, on_t = s0 + t * (s1 - s0), t0 + t * (t1 - t0)
        out = on_t + k * (p - on_s)
        out[ax] = on_t[ax]
        return out

    V1 = np.array([sum((carry(p, seg) * x for seg, x in w.items()), np.zeros(3)) / max(sum(w.values()), 1e-6) if w else p
                   for p, w in zip(V0, W)])

    # Push out of our body.
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    for o in body:
        e = o.evaluated_get(dg); m = e.to_mesh()
        tmp = bmesh.new(); tmp.from_mesh(m); tmp.transform(o.matrix_world)
        tm = bpy.data.meshes.new('_t'); tmp.to_mesh(tm); tmp.free(); bm.from_mesh(tm); bpy.data.meshes.remove(tm)
        e.to_mesh_clear()
    tree = BVHTree.FromBMesh(bm); bm.free()
    for i, p in enumerate(V1):
        hit = tree.find_nearest(Vector(p))
        if hit[0] is None: continue
        loc, nrm = hit[0], hit[1]
        d = (Vector(p) - loc).dot(nrm)
        if d < margin: V1[i] = np.array(loc + nrm * margin)

    inv = ob.matrix_world.inverted()
    for v, p in zip(me.vertices, V1): v.co = inv @ Vector(p)

    if cut:
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if cut(ob.matrix_world @ f.calc_center_median())], context='FACES')
        bm.to_mesh(me); bm.free()

    # Our bones' weights.
    new_groups = {}
    for v in me.vertices:
        acc = {}
        for g in v.groups:
            b = our_bone(gname[g.group])
            if b: acc[b] = acc.get(b, 0) + g.weight
        for b, x in acc.items():
            if b not in new_groups: new_groups[b] = []
            new_groups[b].append((v.index, x))
    for g in list(ob.vertex_groups): ob.vertex_groups.remove(g)
    for b, lst in new_groups.items():
        g = ob.vertex_groups.new(name=b)
        for i, x in lst: g.add([i], x, 'REPLACE')

    # UVs to the swatches, one material.
    if swatches:
        uv = me.uv_layers.active or me.uv_layers.new()
        for poly in me.polygons:
            mname = me.materials[poly.material_index].name.split('.')[0] if me.materials else ''
            sw = swatches.get(mname)
            if sw is None: continue
            for li in poly.loop_indices: uv.data[li].uv = K.swatch_uv(sw, 0.5, 0.5)
    if material is not None:
        me.materials.clear(); me.materials.append(material)

    mw = ob.matrix_world.copy()
    ob.parent = rig; ob.matrix_world = mw
    for m in list(ob.modifiers): ob.modifiers.remove(m)
    mod = ob.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
    bpy.data.objects.remove(src_rig)
    for a in [a for a in bpy.data.actions if a not in acts]: bpy.data.actions.remove(a)
    ob.name = name or f'MM_{mesh_name}'
    rig.data.pose_position = prs
    return ob
