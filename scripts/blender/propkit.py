# The landmarks' kit: scenery built from primitives in headless Blender and hand-painted in vertex colours (dark in
# the crevices and at the foot, lighter on top, blotched with noise), so a piece reads WoW-style without a texture.
# Each piece is built in metres, standing on the ground at the origin, its front toward -Y (the game's +Z).
#
#   from propkit import Kit
#   k = Kit('lm_dragon_skeleton'); k.tube([...], [...], BONE); ...; k.export(out_dir)
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, noise

def rgb(h):
    """A colour from hex, in linear light (what Blender and glTF keep)."""
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

class Paint:
    """How a part is painted: its colour, darker toward its foot and in its hollows, lighter on faces turned up,
    blotched with noise. `glow` makes it a light of its own (lava, a moonwell's water, a plague vat)."""
    def __init__(self, base, top=None, dark=0.55, blotch=0.18, freq=1.3, up=0.18, glow=None, smooth=False, edge=0.0, var=None, refine=True):
        self.base = rgb(base) if isinstance(base, str) else base
        self.top = (rgb(top) if isinstance(top, str) else top) if top else None
        self.refine = refine
        self.var = (rgb(var) if isinstance(var, str) else var) if var else None  # (a second colour it drifts toward in patches)
        self.dark, self.blotch, self.freq, self.up, self.glow, self.smooth, self.edge = dark, blotch, freq, up, glow, smooth, edge

class Kit:
    def __init__(self, name, seed=1):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.name, self.r, self.parts = name, random.Random(seed), []
        self.lo_z, self.hi_z = 0.0, 1.0

    # ---- primitives (each returns a bmesh in world space, painted at export) ----
    def _add(self, bm, paint, foot=None):
        self.parts.append((bm, paint, foot))
        return bm

    def box(self, size, loc=(0, 0, 0), rot=(0, 0, 0), paint=None, taper=1.0, jitter=0.0, bevel=0.0, foot=None):
        """A box `size` (x, y, z), standing on loc (its foot at loc.z), turned by rot (degrees, XYZ); `taper` shrinks its top."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co.z += 0.5
            if v.co.z > 0.5: v.co.x *= taper; v.co.y *= taper
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, affect='EDGES')
        self._place(bm, loc, rot)
        if jitter: self._jitter(bm, jitter)
        return self._add(bm, paint, foot)

    def cyl(self, r1, r2, h, loc=(0, 0, 0), rot=(0, 0, 0), n=8, paint=None, jitter=0.0, cap=True, rings=1, foot=None):
        """A tapered cylinder (a cone if r2 is 0), its foot at loc, up its own Z."""
        bm = bmesh.new()
        rows = []
        for k in range(rings + 1):
            t = k / rings; r = r1 + (r2 - r1) * t
            rows.append([bm.verts.new((math.cos(a) * r, math.sin(a) * r, h * t)) for a in (i / n * math.tau for i in range(n))])
        for a, b in zip(rows, rows[1:]):
            for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        if cap:
            bm.faces.new(list(reversed(rows[0])))
            if r2 > 1e-4: bm.faces.new(rows[-1])
        if r2 <= 1e-4:
            for v in rows[-1][1:]: v.co = rows[-1][0].co.copy()
            bmesh.ops.remove_doubles(bm, verts=rows[-1], dist=1e-5)
        self._place(bm, loc, rot)
        if jitter: self._jitter(bm, jitter)
        return self._add(bm, paint, foot)

    def ball(self, r, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), paint=None, sub=1, jitter=0.0, foot=None):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
        for v in bm.verts: v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))
        self._place(bm, loc, rot)
        if jitter: self._jitter(bm, jitter)
        return self._add(bm, paint, foot)

    def rock(self, r, loc=(0, 0, 0), scale=(1, 1, 0.7), paint=None, rough=0.28, sink=0.25, sub=1):
        """A boulder: an icosphere knocked about by noise, sunk a little into the ground."""
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
        o = Vector((self.r.random() * 50, self.r.random() * 50, self.r.random() * 50))
        for v in bm.verts:
            d = 1 + rough * noise.noise(v.co * (1.6 / r) + o)
            v.co = Vector((v.co.x * scale[0] * d, v.co.y * scale[1] * d, v.co.z * scale[2] * d))
        loc = Vector(loc)
        self._place(bm, (loc.x, loc.y, loc.z + r * scale[2] * (0.5 - sink)), (self.r.random() * 40 - 20, self.r.random() * 40 - 20, self.r.random() * 360))
        return self._add(bm, paint, None)

    def tube(self, pts, radii, paint=None, n=7, cap=True, flat=None, twist=0.0, spin=0.0):
        """A tube along a polyline: bones, ribs, horns, tails, branches, ropes. `radii` one per point (or one for all);
        `flat` squashes its section (x across, y along the up side)."""
        pts = [Vector(p) for p in pts]
        if not isinstance(radii, (list, tuple)): radii = [radii] * len(pts)
        bm = bmesh.new(); rows = []
        prev_side = None
        for k, p in enumerate(pts):
            d = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
            up = Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((1, 0, 0))
            side = d.cross(up).normalized()
            if prev_side is not None and side.dot(prev_side) < 0: side = -side
            prev_side = side
            nrm = side.cross(d).normalized()
            row = []
            for i in range(n):
                a = i / n * math.tau + twist * k + spin
                sx, sy = math.cos(a), math.sin(a)
                if flat: sx *= flat[0]; sy *= flat[1]
                row.append(bm.verts.new(p + (side * sx + nrm * sy) * radii[k]))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        if cap:
            if radii[0] > 1e-4: bm.faces.new(list(reversed(rows[0])))
            if radii[-1] > 1e-4: bm.faces.new(rows[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        return self._add(bm, paint, None)

    def plane(self, size, loc=(0, 0, 0), rot=(0, 0, 0), paint=None, sub=0, sag=0.0, jitter=0.0):
        """A flat sheet (a sail, a net, hide, water): size (x, y), `sag` bows its middle down."""
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=sub + 1, y_segments=sub + 1, size=0.5)
        for v in bm.verts:
            v.co.z -= sag * (1 - (2 * v.co.x) ** 2) * (1 - (2 * v.co.y) ** 2)
            v.co.x *= size[0]; v.co.y *= size[1]
        self._place(bm, loc, rot)
        if jitter: self._jitter(bm, jitter)
        return self._add(bm, paint, None)

    def disc(self, r, loc=(0, 0, 0), n=16, paint=None, rot=(0, 0, 0)):
        bm = bmesh.new()
        vs = [bm.verts.new((math.cos(i / n * math.tau) * r, math.sin(i / n * math.tau) * r, 0)) for i in range(n)]
        bm.faces.new(vs)
        self._place(bm, loc, rot)
        return self._add(bm, paint, None)

    # ---- helpers ----
    def _place(self, bm, loc, rot):
        m = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(math.radians(rot[2]), 4, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 4, 'Y') @ Matrix.Rotation(math.radians(rot[0]), 4, 'X')
        bmesh.ops.transform(bm, matrix=m, verts=bm.verts[:])

    def _jitter(self, bm, amt):
        o = Vector((self.r.random() * 50, self.r.random() * 50, self.r.random() * 50))
        for v in bm.verts: v.co += Vector((noise.noise(v.co * 2.1 + o), noise.noise(v.co * 2.1 + o + Vector((9, 0, 0))), noise.noise(v.co * 2.1 + o + Vector((0, 9, 0))) * 0.6)) * amt

    def transform(self, bm, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
        """Move a part already made (e.g. to pose a group): scale, then turn, then shift."""
        bmesh.ops.transform(bm, matrix=Matrix.Scale(scale, 4), verts=bm.verts[:])
        self._place(bm, loc, rot)

    def mark(self):
        """Where the parts list is now: build a group of parts, then `group(start)` to move them together."""
        return len(self.parts)

    def group(self, start, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
        for bm, _, _ in self.parts[start:]: self.transform(bm, loc, rot, scale)

    def mirror_x(self, start):
        """Copy the parts since `start`, mirrored across X = 0."""
        for bm, paint, foot in list(self.parts[start:]):
            c = bm.copy()
            bmesh.ops.transform(c, matrix=Matrix.Scale(-1, 4, (1, 0, 0)), verts=c.verts[:])
            bmesh.ops.reverse_faces(c, faces=c.faces[:])
            self.parts.append((c, paint, foot))

    # ---- painting and export ----
    def _paint(self, obj, paint, z0, z1):
        """Painted by hand, as near as a script gets: the part's colour (toward `top` up it), darker in its hollows and
        lighter on its edges (from how each vertex sits among its neighbours), blotched with noise, shaded dark where it
        meets the ground and lit on faces turned up."""
        me = obj.data
        attr = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
        base, top = Vector(paint.base), Vector(paint.top) if paint.top else None
        off = Vector((self.r.random() * 99, self.r.random() * 99, self.r.random() * 99))
        # (Cavity: how far each vertex sits above or below the average of its neighbours, along its normal.)
        nb = [[] for _ in me.vertices]
        for e in me.edges:
            a, b = e.vertices; nb[a].append(b); nb[b].append(a)
        cav = []
        for v in me.vertices:
            if not nb[v.index]: cav.append(0.0); continue
            avg = sum((me.vertices[j].co for j in nb[v.index]), Vector()) / len(nb[v.index])
            ln = sum(((me.vertices[j].co - v.co).length for j in nb[v.index])) / len(nb[v.index])
            cav.append(max(-1.0, min(1.0, (v.co - avg).dot(v.normal) / max(1e-4, ln) * 2.2)))
        for poly in me.polygons:
            n = poly.normal
            fn = noise.noise(poly.center * paint.freq + off)  # (a blotch per face, soft over the surface)
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index; v = me.vertices[vi].co
                h = max(0.0, min(1.0, (v.z - z0) / max(0.01, z1 - z0)))
                c = base.lerp(top, h) if top else base.copy()
                if paint.var: c = c.lerp(paint.var, max(0.0, min(1.0, 0.5 + fn * 1.4)))
                vn = noise.noise(v * paint.freq * 2.3 + off) + 0.5 * noise.noise(v * paint.freq * 6 + off)
                shade = paint.dark + (1 - paint.dark) * min(1.0, h * 1.5)  # (dark at its own foot)
                shade *= 0.62 + 0.38 * min(1.0, max(0.0, v.z + 0.15) / 0.9)  # (and where it meets the ground)
                shade *= 1 + paint.blotch * (fn * 0.8 + vn * 0.6)
                shade *= 1 + paint.up * n.z  # (lit from above)
                shade *= 1 + (0.35 + paint.edge) * cav[vi]  # (edges caught by the light, hollows in shadow)
                c = Vector([max(0.0, min(1.0, x * shade)) for x in c])
                attr.data[li].color = (c.x, c.y, c.z, 1.0)

    @staticmethod
    def _refine(bm, size=0.45, passes=3):
        """Cut long edges, so the paint has vertices to vary across (a big flat face would be one colour)."""
        for _ in range(passes):
            long = [e for e in bm.edges if e.calc_length() > size]
            if not long: break
            bmesh.ops.subdivide_edges(bm, edges=long, cuts=1, use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])

    def export(self, out_dir, fix_ground=False):
        mats = {}
        def mat_for(paint):
            key = ('glow', paint.glow) if paint.glow else ('body',)
            if key in mats: return mats[key]
            name = f'{self.name}_glow' if paint.glow and len([k for k in mats if k[0] == 'glow']) == 0 else (f'{self.name}_glow{len(mats)}' if paint.glow else self.name)
            m = bpy.data.materials.new(name); m.use_nodes = True
            nt = m.node_tree; bsdf = nt.nodes['Principled BSDF']
            ca = nt.nodes.new('ShaderNodeVertexColor'); ca.layer_name = 'Col'
            nt.links.new(ca.outputs['Color'], bsdf.inputs['Base Color'])
            bsdf.inputs['Roughness'].default_value = 0.92; bsdf.inputs['Metallic'].default_value = 0.0
            if paint.glow:
                bsdf.inputs['Emission Color'].default_value = (*rgb(paint.glow[0]), 1); bsdf.inputs['Emission Strength'].default_value = paint.glow[1]
            mats[key] = m
            return m
        zs = [v.co.z for bm, _, _ in self.parts for v in bm.verts]
        z0, z1 = min(0.0, min(zs)), max(zs)
        objs = []
        for i, (bm, paint, foot) in enumerate(self.parts):
            paint = paint or Paint('#888888')
            if not paint.glow and not paint.smooth and paint.refine: self._refine(bm, 0.6)
            me = bpy.data.meshes.new(f'p{i}'); bm.to_mesh(me); bm.free()
            for p in me.polygons: p.use_smooth = paint.smooth
            o = bpy.data.objects.new(f'p{i}', me); bpy.context.scene.collection.objects.link(o)
            # (Each part's own gradient runs over its own height, but never lighter than the whole piece's top.)
            pz = [v.co.z for v in me.vertices]
            lo, hi = min(pz), max(pz)
            self._paint(o, paint, min(lo, z0 + (hi - lo) * 0.0), max(hi, lo + 0.5))
            me.materials.append(mat_for(paint))
            objs.append(o)
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.name = self.name
        tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
        os.makedirs(out_dir, exist_ok=True)
        path = f'{out_dir}/{self.name}.glb'
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_apply=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, use_selection=False)
        print('EXPORTED', path, 'triangles', tris, 'height', round(z1, 2))
        return path
