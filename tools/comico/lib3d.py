"""Libreria 3D low-poly per i video comici (Blender come modulo bpy, render EEVEE)."""
import bpy, math, bmesh
from mathutils import Vector, Euler

FPS = 24
RX, RY = 720, 1280
FONT_DIR = "/home/claude/wifi/fonts"

# ---------------------------------------------------------------- base
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

def reset(sky="#7fd3ff", sky_strength=0.9, samples=4, amb="#fff3e6"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.eevee.taa_render_samples = samples
    sc.render.resolution_x, sc.render.resolution_y = RX, RY
    sc.render.fps = FPS
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.render.image_settings.file_format = 'PNG'
    w = bpy.data.worlds.new("w"); sc.world = w
    bg = w.node_tree.nodes["Background"]
    nt = w.node_tree
    bg.inputs[0].default_value = (*srgb(sky), 1); bg.inputs[1].default_value = sky_strength
    amb_n = nt.nodes.new("ShaderNodeBackground"); amb_n.inputs[0].default_value = (*srgb(amb), 1); amb_n.inputs[1].default_value = 0.75
    lp = nt.nodes.new("ShaderNodeLightPath"); mix = nt.nodes.new("ShaderNodeMixShader")
    out = nt.nodes["World Output"]
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(amb_n.outputs[0], mix.inputs[1]); nt.links.new(bg.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    _MATS.clear()
    return sc

def sun(rot=(0.8, 0.1, 0.35), energy=3.4, angle=0.12, color="#fff6e8"):
    d = bpy.data.lights.new("sun", 'SUN'); d.energy = energy; d.angle = angle; d.color = srgb(color)
    o = bpy.data.objects.new("sun", d); o.rotation_euler = rot
    bpy.context.collection.objects.link(o); return o

def point(loc, energy=300, color="#ffffff", radius=0.3):
    d = bpy.data.lights.new("pt", 'POINT'); d.energy = energy; d.color = srgb(color); d.shadow_soft_size = radius
    o = bpy.data.objects.new("pt", d); o.location = loc
    bpy.context.collection.objects.link(o); return o

_MATS = {}
EXTRA = {}
def mat(hexc, emit=0.0, rough=0.85):
    key = (hexc, emit, rough)
    if key in _MATS: return _MATS[key]
    m = bpy.data.materials.new(f"m{len(_MATS)}")
    p = m.node_tree.nodes["Principled BSDF"]
    c = (*srgb(hexc), 1)
    p.inputs["Base Color"].default_value = c
    p.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in p.inputs: p.inputs["Specular IOR Level"].default_value = 0.25
    if emit:
        p.inputs["Emission Color"].default_value = c
        p.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = c
    _MATS[key] = m
    return m

def _fin(o, color, parent=None, emit=0.0, flat=True):
    if color: o.data.materials.append(mat(color, emit))
    if parent: o.parent = parent
    for poly in o.data.polygons: poly.use_smooth = not flat
    return o

def _link(me, name="o"):
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

def box(loc, size, color, parent=None, rot=(0, 0, 0), bevel=0.0, emit=0.0, name="box"):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=bevel, segments=1, affect='EDGES')
    bm.to_mesh(me); bm.free()
    o = _link(me, name); o.location = loc; o.rotation_euler = rot
    return _fin(o, color, parent, emit)

def ico(loc, r, color, parent=None, sub=2, scale=(1, 1, 1), emit=0.0, name="ico"):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    bm.to_mesh(me); bm.free()
    o = _link(me, name); o.location = loc; o.scale = scale
    return _fin(o, color, parent, emit)

def cyl(loc, r, depth, color, parent=None, seg=10, rot=(0, 0, 0), scale=(1, 1, 1), emit=0.0, r2=None, name="cyl"):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    bm.to_mesh(me); bm.free()
    o = _link(me, name); o.location = loc; o.rotation_euler = rot; o.scale = scale
    return _fin(o, color, parent, emit)

def empty(loc=(0, 0, 0), parent=None, rot=(0, 0, 0), name="e"):
    o = bpy.data.objects.new(name, None); o.location = loc; o.rotation_euler = rot
    bpy.context.collection.objects.link(o)
    if parent: o.parent = parent
    return o

def arc(loc, r_in, r_out, a0, a1, depth, color, parent=None, seg=16, rot=(math.pi / 2, 0, 0), emit=0.0):
    """settore di anello estruso (per il simbolo Wi-Fi)"""
    me = bpy.data.meshes.new("arc"); bm = bmesh.new()
    vs = []
    for i in range(seg + 1):
        a = a0 + (a1 - a0) * i / seg
        for rr in (r_in, r_out):
            for z in (-depth / 2, depth / 2):
                vs.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), z)))
    def V(i, j, k): return vs[i * 4 + j * 2 + k]
    for i in range(seg):
        bm.faces.new([V(i, 0, 0), V(i + 1, 0, 0), V(i + 1, 1, 0), V(i, 1, 0)])
        bm.faces.new([V(i, 0, 1), V(i, 1, 1), V(i + 1, 1, 1), V(i + 1, 0, 1)])
        bm.faces.new([V(i, 0, 0), V(i, 0, 1), V(i + 1, 0, 1), V(i + 1, 0, 0)])
        bm.faces.new([V(i, 1, 0), V(i + 1, 1, 0), V(i + 1, 1, 1), V(i, 1, 1)])
    for i in (0, seg):
        bm.faces.new([V(i, 0, 0), V(i, 1, 0), V(i, 1, 1), V(i, 0, 1)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = _link(me, "arc"); o.location = loc; o.rotation_euler = rot
    return _fin(o, color, parent, emit)

def text(body, loc, size, color, parent=None, rot=(math.pi / 2, 0, 0), font="LuckiestGuy-Regular.ttf", extrude=0.02, emit=0.0, align='CENTER'):
    cu = bpy.data.curves.new("t", 'FONT'); cu.body = body
    cu.font = bpy.data.fonts.load(f"{FONT_DIR}/{font}", check_existing=True)
    cu.size = size; cu.extrude = extrude; cu.align_x = align; cu.align_y = 'CENTER'
    o = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    o.data.materials.append(mat(color, emit))
    if parent: o.parent = parent
    return o

# ---------------------------------------------------------------- animazione
def key(o, path, frame, value, interp='BEZIER'):
    setattr(o, path, value) if not isinstance(value, (tuple, list)) else setattr(o, path, value)
    o.keyframe_insert(data_path=path, frame=frame)
    ad = o.animation_data
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            if fc.data_path == path:
                for kp in fc.keyframe_points:
                    if int(round(kp.co.x)) == int(frame): kp.interpolation = interp

def _fcurves(action):
    try:
        return list(action.fcurves)
    except AttributeError:
        out = []
        for layer in action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out.extend(cb.fcurves)
        return out

def keys(o, path, pairs, interp='BEZIER'):
    for f, v in pairs: key(o, path, f, v, interp)

def wobble(o, path, idx, f0, f1, amp, period, base=None):
    """oscillazione sinusoidale su un canale"""
    base = getattr(o, path)[idx] if base is None else base
    f = f0
    while f <= f1:
        v = list(getattr(o, path)); v[idx] = base + amp * math.sin((f - f0) / period * 2 * math.pi)
        setattr(o, path, v); o.keyframe_insert(data_path=path, index=idx, frame=f)
        f += max(1, int(period / 4))

# ---------------------------------------------------------------- camera
def camera(lens=32):
    cd = bpy.data.cameras.new("cam"); cd.lens = lens; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 24
    cd.clip_end = 500
    c = bpy.data.objects.new("cam", cd); bpy.context.collection.objects.link(c)
    t = empty(name="camtarget")
    tc = c.constraints.new('TRACK_TO'); tc.target = t; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
    bpy.context.scene.camera = c
    return c, t

def cam_move(c, t, segs):
    """segs: lista di (f0, f1, pos0, pos1, look0, look1[, lens]) — tagli netti tra segmenti"""
    starts = {s[0] for s in segs}
    for s in segs:
        f0, f1, p0, p1, l0, l1 = s[:6]
        if f1 in starts: f1 = f1 - 1   # taglio netto: il segmento successivo parte al fotogramma dopo
        key(c, "location", f0, p0, 'LINEAR'); key(c, "location", f1, p1, 'CONSTANT')
        key(t, "location", f0, l0, 'LINEAR'); key(t, "location", f1, l1, 'CONSTANT')
        if len(s) > 6:
            c.data.lens = s[6]; c.data.keyframe_insert("lens", frame=f0)
            ad = c.data.animation_data
            for fc in _fcurves(ad.action):
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    # easing morbido dentro ogni segmento
    for o in (c, t):
        for fc in _fcurves(o.animation_data.action):
            for kp in fc.keyframe_points:
                if kp.interpolation == 'LINEAR':
                    kp.interpolation = 'SINE'; kp.easing = 'EASE_IN_OUT'

def shake(c, f0, f1, amp=0.08):
    """scossa della camera tramite offset sul delta_location"""
    import random
    rnd = random.Random(f0)
    for f in range(f0, f1 + 1):
        k = 1 - (f - f0) / max(1, f1 - f0)
        c.delta_location = (rnd.uniform(-amp, amp) * k, 0, rnd.uniform(-amp, amp) * k)
        c.keyframe_insert("delta_location", frame=f)
    c.delta_location = (0, 0, 0); c.keyframe_insert("delta_location", frame=f1 + 1)

# ---------------------------------------------------------------- personaggi
SKIN = "#ffcfa0"
class Guy:
    pass

def face(head, expr, r, dark="#1a1412"):
    """espressione costruita con primitive sulla parte anteriore della testa (asse -Y)"""
    y = -r * 0.93
    E = lambda x, z, sx, sz, rot=0.0, col=dark: box((x, y, z), (sx, 0.05, sz), col, head, rot=(0, rot, 0), bevel=0.004)
    parts = []
    ex, ez = 0.13 * r / 0.38, 0.06 * r / 0.38
    if expr in ("neutral", "angry", "shock", "annoyed", "smug"):
        if expr == "shock":
            for s in (-1, 1):
                parts.append(ico((s * ex, y - 0.01, ez), 0.06 * r / 0.38, "#ffffff", head, sub=1, scale=(1, 0.4, 1.15)))
                parts.append(ico((s * ex, y - 0.035, ez), 0.032 * r / 0.38, dark, head, sub=1, scale=(1, 0.5, 1)))
        elif expr == "annoyed":
            for s in (-1, 1): parts.append(E(s * ex, ez - 0.01, 0.1, 0.035))
        elif expr == "smug":
            for s in (-1, 1): parts.append(E(s * ex, ez, 0.11, 0.03, rot=-s * 0.15))
        else:
            for s in (-1, 1): parts.append(E(s * ex, ez, 0.055, 0.11))
    if expr in ("scream", "happy", "laugh"):
        for s in (-1, 1):
            if expr == "scream":   # occhi a > <
                parts.append(E(s * ex, ez + 0.02, 0.1, 0.025, rot=s * 0.5))
                parts.append(E(s * ex, ez - 0.02, 0.1, 0.025, rot=-s * 0.5))
            else:                  # occhi a ^ ^
                parts.append(E(s * ex - 0.025, ez, 0.06, 0.025, rot=0.6))
                parts.append(E(s * ex + 0.025, ez, 0.06, 0.025, rot=-0.6))
    # sopracciglia
    if expr in ("angry", "scream"):
        for s in (-1, 1): parts.append(E(s * (ex + 0.01), ez + 0.12, 0.14, 0.035, rot=s * 0.35))
    elif expr in ("neutral", "annoyed", "smug"):
        for s in (-1, 1): parts.append(E(s * (ex + 0.01), ez + 0.12, 0.12, 0.028, rot=-s * 0.05 if expr != "annoyed" else s * 0.12))
    elif expr == "shock":
        for s in (-1, 1): parts.append(E(s * (ex + 0.01), ez + 0.16, 0.11, 0.028, rot=-s * 0.25))
    # bocca
    mz = -0.13 * r / 0.38
    if expr == "neutral": parts.append(E(0, mz, 0.12, 0.025))
    elif expr == "annoyed": parts.append(E(0.02, mz, 0.1, 0.022, rot=0.12))
    elif expr == "smug": parts.append(E(0.03, mz, 0.12, 0.022, rot=-0.25))
    elif expr == "angry":
        parts.append(box((0, y, mz), (0.2, 0.05, 0.08), dark, head))
        parts.append(box((0, y - 0.006, mz), (0.18, 0.05, 0.06), "#ffffff", head))
        for k in range(-2, 3): parts.append(box((k * 0.036, y - 0.012, mz), (0.008, 0.05, 0.06), dark, head))
        parts.append(box((0, y - 0.012, mz), (0.18, 0.05, 0.007), dark, head))
    elif expr == "scream":
        parts.append(ico((0, y + 0.02, mz - 0.03), 0.12 * r / 0.38, dark, head, sub=1, scale=(1.0, 0.35, 0.9)))
        parts.append(ico((0, y + 0.005, mz - 0.08), 0.06 * r / 0.38, "#c0392b", head, sub=1, scale=(1.2, 0.4, 0.5)))
    elif expr == "shock":
        parts.append(ico((0, y + 0.01, mz - 0.02), 0.045 * r / 0.38, dark, head, sub=1, scale=(1, 0.4, 1.3)))
    elif expr in ("happy", "laugh"):
        if expr == "laugh":
            parts.append(ico((0, y + 0.02, mz - 0.02), 0.11 * r / 0.38, dark, head, sub=1, scale=(1.1, 0.35, 0.7)))
            parts.append(box((0, y - 0.02, mz + 0.035), (0.2, 0.04, 0.035), "#ffffff", head))
        else:
            for k, (dx, dz, rt) in enumerate([(-0.07, 0.015, -0.5), (0, -0.005, 0), (0.07, 0.015, 0.5)]):
                parts.append(E(dx, mz + dz, 0.08, 0.026, rot=rt))
    return parts

def guy(loc=(0, 0, 0), rotz=0.0, shirt="#2ecc71", pants="#2c3e80", skin=SKIN, hair="#2b1d16",
        expr="neutral", hat=None, coat=False, old=False, beard=None, glasses=False, crown=False,
        headr=0.38, tie=None, sash=None, overall=None, scale=1.0, hairstyle="spiky"):
    g = Guy()
    root = empty(loc, rot=(0, 0, rotz), name="guy"); root.scale = (scale,) * 3
    g.root = root
    body = empty((0, 0, 0), root, name="body"); g.body = body
    # gambe
    g.legs = []
    for s in (-1, 1):
        hip = empty((s * 0.13, 0, 0.82), body, name="hip")
        box((0, 0, -0.38), (0.2, 0.22, 0.76), pants if not overall else overall, hip, bevel=0.02)
        box((0, -0.05, -0.78), (0.22, 0.32, 0.1), "#222226", hip, bevel=0.02)
        g.legs.append(hip)
    # busto
    torso_col = "#f4f6f7" if coat else (overall or shirt)
    g.torso = box((0, 0, 1.15), (0.56, 0.32, 0.7), torso_col, body, bevel=0.04)
    if overall:
        box((0, -0.165, 1.33), (0.4, 0.02, 0.3), shirt, body)
    if coat:
        box((0, -0.165, 1.2), (0.12, 0.02, 0.55), shirt, body)
    if tie:
        box((0, -0.17, 1.27), (0.07, 0.02, 0.34), tie, body)
        box((0, -0.17, 1.47), (0.24, 0.02, 0.06), "#ffffff", body)
    if sash:
        box((0, -0.17, 1.15), (0.1, 0.02, 0.8), sash, body, rot=(0, 0.6, 0))
    # braccia (pivot alla spalla)
    g.arms = []
    for s in (-1, 1):
        sh = empty((s * 0.36, 0, 1.43), body, name="shoulder")
        box((0, 0, -0.08), (0.18, 0.22, 0.22), torso_col, sh, bevel=0.03)
        box((0, 0, -0.33), (0.13, 0.15, 0.4), skin if not coat else "#f4f6f7", sh, bevel=0.02)
        box((0, 0, -0.58), (0.15, 0.17, 0.15), skin, sh, bevel=0.03)
        g.arms.append(sh)
    # collo + testa
    box((0, 0, 1.55), (0.16, 0.16, 0.12), skin, body)
    neck = empty((0, 0, 1.58), body, name="neck"); g.neck = neck
    head = empty((0, 0, headr * 0.95), neck, name="head"); g.head = head
    ico((0, 0, 0), headr, skin, head, sub=2, scale=(1, 0.95, 1.05))
    box((0, -headr * 0.97, -0.02), (0.07, 0.08, 0.12), skin, head, bevel=0.01)  # naso
    for s in (-1, 1): ico((s * headr * 0.98, 0, 0), headr * 0.16, skin, head, sub=1, scale=(0.5, 1, 1))
    # capelli
    if old:
        for s in (-1, 1): ico((s * headr * 0.82, 0.08, 0.06), headr * 0.33, "#e8e8e8", head, sub=1, scale=(0.6, 1, 0.9))
    elif hairstyle == "spiky" and hair:
        ico((0, 0.05, headr * 0.45), headr * 0.88, hair, head, sub=1, scale=(1.08, 1.05, 0.55))
        for k, (x, z, rr) in enumerate([(-0.15, 0.78, 0.4), (0.05, 0.85, -0.2), (0.2, 0.75, -0.5), (-0.02, 0.7, 0.1)]):
            box((x * headr / 0.38, -0.05 + 0.04 * k, z * headr), (0.22, 0.2, 0.14), hair, head, rot=(0.3, rr, 0.2 * k))
        box((0, -headr * 0.55, headr * 0.62), (headr * 1.6, 0.12, 0.16), hair, head, rot=(0.35, 0, 0))
    elif hairstyle == "bob" and hair:
        ico((0, 0.06, headr * 0.25), headr * 1.0, hair, head, sub=1, scale=(1.1, 1.05, 0.85))
        box((0, -headr * 0.62, headr * 0.55), (headr * 1.7, 0.15, 0.22), hair, head, rot=(0.25, 0, 0))
    elif hairstyle == "bald":
        pass
    if beard:
        box((0, -headr * 0.95, -0.12 * headr / 0.38), (0.22, 0.07, 0.06), beard, head, bevel=0.015)
    if glasses:
        for s in (-1, 1):
            box((s * 0.13 * headr / 0.38, -headr * 1.0, 0.06 * headr / 0.38), (0.15, 0.03, 0.11), "#111111", head, bevel=0.01)
            box((s * 0.13 * headr / 0.38, -headr * 1.01, 0.06 * headr / 0.38), (0.11, 0.03, 0.07), "#9ad7ff", head)
        box((0, -headr * 1.0, 0.08 * headr / 0.38), (0.08, 0.02, 0.02), "#111111", head)
    if hat == "cap":
        ico((0, 0.02, headr * 0.5), headr * 0.92, "#1f5fa8", head, sub=1, scale=(1.06, 1.06, 0.55))
        box((0, -headr * 0.95, headr * 0.48), (0.4, 0.3, 0.05), "#1f5fa8", head, rot=(-0.15, 0, 0))
    if hat == "helmet":
        ico((0, 0, headr * 0.35), headr * 1.06, "#556b2f", head, sub=1, scale=(1.05, 1.05, 0.75))
    if crown:
        g.crown = crown_obj((0, 0, headr * 1.05), head, r=headr * 0.62)
    g.headr = headr
    g.face = face(head, expr, headr)
    g.expr = expr
    return g

def set_expr(g, expr, frame=None):
    """cambia espressione: con frame, nasconde/mostra con keyframe di visibilità"""
    new = face(g.head, expr, g.headr)
    if frame is None:
        for p in g.face: bpy.data.objects.remove(p, do_unlink=True)
    else:
        for p in g.face: vis(p, frame, False)
        for p in new: vis(p, frame, True, start_hidden=True)
    g.face = new

def vis(o, frame, show, start_hidden=False):
    if start_hidden:
        o.hide_render = True; o.keyframe_insert("hide_render", frame=0)
    elif not show and not (o.animation_data and o.animation_data.action):
        o.hide_render = False; o.keyframe_insert("hide_render", frame=0)
    o.hide_render = not show; o.keyframe_insert("hide_render", frame=frame)
    for c in o.children: vis(c, frame, show, start_hidden)

def pose_arm(g, side, frame, rx=0.0, ry=0.0, rz=0.0, interp='BEZIER'):
    """side 0 = destra del personaggio (x negativa), 1 = sinistra. rx>0 porta il braccio in avanti"""
    key(g.arms[side], "rotation_euler", frame, (-rx, ry, rz), interp)

def pose_leg(g, side, frame, rx=0.0, interp='BEZIER'):
    key(g.legs[side], "rotation_euler", frame, (-rx, 0, 0), interp)

def bob(g, f0, f1, amp=0.03, period=12):
    wobble(g.body, "location", 2, f0, f1, amp, period, base=0)

def talk_head(g, f0, f1, amp=0.06, period=8):
    wobble(g.head, "rotation_euler", 0, f0, f1, amp, period, base=0)

# ---------------------------------------------------------------- oggetti
def crown_obj(loc, parent=None, r=0.25):
    e = empty(loc, parent, name="crown")
    cyl((0, 0, 0), r, r * 0.5, "#f5c518", e, seg=8)
    for k in range(6):
        a = k / 6 * 2 * math.pi
        cyl((r * 0.9 * math.cos(a), r * 0.9 * math.sin(a), r * 0.4), r * 0.16, r * 0.5, "#f5c518", e, seg=4, r2=0.0)
        ico((r * 0.9 * math.cos(a), r * 0.9 * math.sin(a), r * 0.05), r * 0.08, "#e74c3c", e, sub=1)
    return e

def router(loc, parent=None, s=1.0, rotz=0.0, leds="#2ecc71", blink=None):
    e = empty(loc, parent, rot=(0, 0, rotz), name="router"); e.scale = (s, s, s)
    box((0, 0, 0.06), (0.5, 0.32, 0.12), "#f0f0f0", e, bevel=0.03)
    box((0, 0, 0.005), (0.46, 0.28, 0.02), "#cfcfcf", e)
    for k, x in enumerate((-0.16, 0.16)):
        a = empty((x, 0.12, 0.12), e, rot=(0.15, (-0.25 if k == 0 else 0.25), 0))
        cyl((0, 0, 0.17), 0.025, 0.34, "#2d2d2d", a, seg=6)
    ledlist = []
    for k in range(5):
        l = box((-0.16 + k * 0.08, -0.162, 0.07), (0.035, 0.01, 0.025), leds, e, emit=4.0)
        ledlist.append(l)
    EXTRA[e.name] = ledlist
    return e

def phone(loc, parent=None, s=1.0, rot=(0, 0, 0), screen="#9fd8ff"):
    e = empty(loc, parent, rot=rot, name="phone"); e.scale = (s, s, s)
    box((0, 0, 0), (0.16, 0.025, 0.3), "#16161a", e, bevel=0.015)
    box((0, -0.014, 0), (0.14, 0.005, 0.27), screen, e, emit=2.5)
    return e

def wifi_symbol(loc, s=1.0, color="#ffffff", parent=None, rot=(math.pi / 2, 0, 0), bars=3, emit=1.5, grey="#7f8c8d"):
    e = empty(loc, parent, rot=rot, name="wifi"); e.scale = (s, s, s)
    a0, a1 = math.radians(45), math.radians(135)
    for k in range(3):
        col = color if k < bars else grey
        arc((0, 0, 0), 0.35 + k * 0.3, 0.55 + k * 0.3, a0, a1, 0.1, col, e, rot=(0, 0, 0), emit=emit if k < bars else 0)
    ico((0, 0.18, 0), 0.12, color, e, sub=1, emit=emit)
    return e

def bars_icon(loc, n_on=5, s=1.0, parent=None, on="#2ecc71", off="#7f8c8d", emit=2.0):
    e = empty(loc, parent, name="bars"); e.scale = (s, s, s)
    items = []
    for k in range(5):
        h = 0.2 + k * 0.18
        b = box((k * 0.22 - 0.44, 0, h / 2), (0.16, 0.12, h), on if k < n_on else off, e, emit=emit if k < n_on else 0, bevel=0.02)
        items.append(b)
    EXTRA[e.name] = items
    return e

def spinner(loc, s=1.0, parent=None, color="#ffffff"):
    e = empty(loc, parent, rot=(math.pi / 2, 0, 0), name="spinner"); e.scale = (s, s, s)
    for k in range(8):
        a = k / 8 * 2 * math.pi
        shade = "#%02x%02x%02x" % ((int(255 * (0.25 + 0.75 * k / 7)),) * 3)
        ico((0.4 * math.cos(a), 0.4 * math.sin(a), 0), 0.07 + 0.03 * k / 7, shade, e, sub=1, emit=1.0)
    return e

def spin(o, f0, f1, turns=1.0, axis=2, steps=True):
    r = list(o.rotation_euler)
    if steps:
        n = int((f1 - f0) / 3)
        for i in range(n + 1):
            r[axis] = -i * 2 * math.pi / 8; o.rotation_euler = r
            o.keyframe_insert("rotation_euler", index=axis, frame=f0 + i * 3)
            for fc in _fcurves(o.animation_data.action):
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    else:
        keys(o, "rotation_euler", [(f0, tuple(r)), (f1, tuple(r[:axis] + [r[axis] - turns * 2 * math.pi] + r[axis + 1:]))], 'LINEAR')

def couch(loc, color="#c0504d", rotz=0.0):
    e = empty(loc, rot=(0, 0, rotz), name="couch")
    box((0, 0, 0.25), (2.2, 0.9, 0.5), color, e, bevel=0.06)
    box((0, 0.38, 0.75), (2.2, 0.25, 0.7), color, e, bevel=0.06)
    for s in (-1, 1): box((s * 1.0, 0, 0.55), (0.25, 0.9, 0.4), color, e, bevel=0.06)
    for s in (-1, 1): box((s * 0.48, -0.05, 0.55), (0.9, 0.75, 0.15), "#d96a66", e, bevel=0.05)
    return e

def plant(loc, s=1.0):
    e = empty(loc, name="plant"); e.scale = (s, s, s)
    cyl((0, 0, 0.2), 0.18, 0.4, "#d35400", e, seg=8, r2=0.22)
    for k, (x, y, z) in enumerate([(0, 0, 0.75), (0.15, 0.05, 0.6), (-0.13, -0.04, 0.62), (0.03, -0.1, 0.95)]):
        ico((x, y, z), 0.22 - 0.02 * k, "#27ae60", e, sub=1)
    return e

def tree(loc, s=1.0):
    e = empty(loc, name="tree"); e.scale = (s, s, s)
    cyl((0, 0, 0.6), 0.12, 1.2, "#8e5a2b", e, seg=6)
    ico((0, 0, 1.6), 0.7, "#2ecc71", e, sub=1); ico((0.3, 0.1, 1.3), 0.45, "#27ae60", e, sub=1)
    return e

def building(loc, w, d, h, color, win="#bfe6ff", rotz=0.0, roof="#7f8c8d", rows=None, cols=None):
    e = empty(loc, rot=(0, 0, rotz), name="bld")
    box((0, 0, h / 2), (w, d, h), color, e, bevel=0.03)
    box((0, 0, h + 0.1), (w + 0.2, d + 0.2, 0.2), roof, e)
    rows = rows or max(1, int(h / 1.1)); cols = cols or max(1, int(w / 1.0))
    for r in range(rows):
        for c in range(cols):
            x = -w / 2 + (c + 0.5) * w / cols; z = 0.9 + r * (h - 1.2) / max(1, rows - 0.6)
            if z > h - 0.4: continue
            box((x, -d / 2 - 0.02, z), (w / cols * 0.5, 0.06, 0.55), win, e)
            box((x, -d / 2 - 0.04, z - 0.33), (w / cols * 0.62, 0.1, 0.07), "#ecf0f1", e)
    return e

def tank(loc, rotz=0.0, s=1.0, color="#5b7f3a"):
    e = empty(loc, rot=(0, 0, rotz), name="tank"); e.scale = (s, s, s)
    for sd in (-1, 1):
        box((sd * 0.95, 0, 0.35), (0.5, 3.2, 0.7), "#2f2f2f", e, bevel=0.15)
    box((0, 0, 0.85), (2.0, 3.0, 0.6), color, e, bevel=0.08)
    tur = empty((0, 0.1, 1.15), e, name="turret"); EXTRA[e.name] = tur
    box((0, 0, 0.25), (1.3, 1.5, 0.55), color, tur, bevel=0.1)
    cyl((0, -1.5, 0.28), 0.12, 2.0, "#4a6b2e", tur, seg=8, rot=(math.pi / 2, 0, 0))
    return e

def satellite(loc, s=1.0, rot=(0, 0, 0)):
    e = empty(loc, rot=rot, name="sat"); e.scale = (s, s, s)
    box((0, 0, 0), (0.8, 0.8, 1.0), "#f1c40f", e, bevel=0.05)
    for sd in (-1, 1):
        box((sd * 1.4, 0, 0), (1.8, 0.05, 0.8), "#2e5fa8", e, bevel=0.02)
        box((sd * 0.5, 0, 0), (0.25, 0.06, 0.06), "#95a5a6", e)
    cyl((0, -0.5, 0.2), 0.35, 0.15, "#ecf0f1", e, seg=12, rot=(math.pi / 2, 0, 0), r2=0.1)
    return e

def money_bill(loc, rot, parent=None, s=1.0):
    o = box(loc, (0.5 * s, 0.25 * s, 0.01), "#58b368", parent, rot=rot)
    return o

def coin(loc, parent=None, s=1.0, rot=(0, 0, 0)):
    return cyl(loc, 0.18 * s, 0.05 * s, "#f5c518", parent, seg=10, rot=rot)

def window_frame(loc, w, h, parent=None, sky="#bfe9ff"):
    e = empty(loc, parent, name="window")
    box((0, 0, 0), (w, 0.1, h), sky, e, emit=0.6)
    for (x, z, sx, sz) in [(0, h / 2, w + 0.15, 0.12), (0, -h / 2, w + 0.15, 0.12), (-w / 2, 0, 0.12, h), (w / 2, 0, 0.12, h), (0, 0, 0.07, h), (0, 0, w, 0.07)]:
        box((x, -0.06, z), (sx, 0.08, sz), "#ffffff", e)
    return e

# ---------------------------------------------------------------- ambienti
def living_room(wall="#3fa9f5", floor_a="#f6e7c8", floor_b="#e9c98f"):
    """soggiorno: parete posteriore a y=3, parete sinistra a x=-4, pavimento a scacchi"""
    for i in range(-6, 7):
        for j in range(-4, 5):
            box((i * 1.0, j * 1.0 - 0.5, -0.05), (1.0, 1.0, 0.1), floor_a if (i + j) % 2 == 0 else floor_b)
    box((0, 3.1, 2.5), (14, 0.2, 5), wall)
    box((-4.6, 0, 2.5), (0.2, 10, 5), wall)
    box((0, 2.98, 0.08), (14, 0.06, 0.16), "#ffffff")
    window_frame((1.6, 2.98, 2.4), 1.8, 1.5)
    # mobile tv + mensola router
    box((-2.4, 2.6, 0.4), (2.0, 0.6, 0.8), "#8e5a2b", bevel=0.03)
    box((-2.4, 2.75, 1.65), (1.8, 0.12, 1.05), "#1d1d22", bevel=0.02)
    box((-2.4, 2.68, 1.65), (1.65, 0.02, 0.9), "#2c3e50", emit=0.3)
    plant((-3.9, 2.4, 0))
    # quadro
    box((3.4, 2.98, 2.6), (1.1, 0.06, 0.8), "#f39c12")
    box((3.4, 2.95, 2.6), (0.9, 0.06, 0.6), "#fdebd0")
    ico((3.4, 2.92, 2.55), 0.18, "#e74c3c", sub=1, scale=(1, 0.3, 1))
    # lampada
    cyl((3.3, 1.8, 0.8), 0.06, 1.6, "#2d2d2d", seg=6)
    cyl((3.3, 1.8, 1.7), 0.35, 0.4, "#f9e79f", seg=8, r2=0.2)

def hallway(wall="#f39c6b"):
    for i in range(-5, 6):
        for j in range(-4, 4):
            box((i, j - 0.5, -0.05), (1, 1, 0.1), "#e67e22" if (i + j) % 2 else "#f5cba7")
    box((-3.7, 3.1, 2.5), (6.0, 0.2, 5), wall); box((3.7, 3.1, 2.5), (6.0, 0.2, 5), wall)
    box((0, 3.1, 3.8), (1.4, 0.2, 2.4), wall)
    e = empty((0, 2.95, 0), name="door")
    for (x, z, sx, sz) in [(-0.75, 1.3, 0.12, 2.6), (0.75, 1.3, 0.12, 2.6), (0, 2.6, 1.62, 0.14)]:
        box((x, 2.98, z), (sx, 0.14, sz), "#ffffff")
    return e

def outdoor(ground="#9be15d", sky_objects=True):
    box((0, 0, -0.1), (300, 300, 0.2), ground)
    if sky_objects:
        for (x, y, z, s) in [(-12, 60, 20, 3), (15, 70, 25, 4), (40, 80, 18, 3.5), (-35, 75, 28, 4)]:
            cloud((x, y, z), s)

def cloud(loc, s=1.0):
    e = empty(loc, name="cloud"); e.scale = (s, s, s)
    for (x, z, r) in [(0, 0, 1), (1.1, -0.2, 0.75), (-1.1, -0.25, 0.7), (0.5, 0.45, 0.7)]:
        ico((x, 0, z), r, "#ffffff", e, sub=1, emit=0.25)
    return e

def road(y=0, length=200, w=6):
    box((0, y, 0.01), (length, w, 0.05), "#5d6d7e")
    for x in range(-int(length / 2), int(length / 2), 4):
        box((x, y, 0.045), (2, 0.18, 0.02), "#ffffff")
