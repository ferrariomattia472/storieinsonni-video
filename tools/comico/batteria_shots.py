"""Scene del video 'La batteria all'1%'. Uso: python3 shots.py <riga> [still|anim] [frames] [f1,f2]"""
import sys, json, math, random
sys.path.insert(0, '/home/claude/batt')
from lib3d import *
from mathutils import Vector
from lib3d import _fcurves

BASE = "/home/claude/batt"
# protagonista: lo stesso del video del Wi-Fi
P_SHIRT, P_PANTS, P_HAIR = "#27c46b", "#2c3e80", "#2b1d16"

def P(loc=(0, 0, 0), rotz=0.0, expr="annoyed", **kw):
    a = dict(shirt=P_SHIRT, pants=P_PANTS, hair=P_HAIR)
    a.update(kw)
    return guy(loc, rotz, expr=expr, **a)

def MOM(loc=(0, 0, 0), rotz=0.0, expr="neutral"):
    return guy(loc, rotz, shirt="#e84393", pants="#6d4c41", hair="#7f4f24", hairstyle="bob", expr=expr, glasses=True)

def TIZIO(loc=(0, 0, 0), rotz=0.0, expr="smug"):
    g = guy(loc, rotz, shirt="#f5f6fa", pants="#34495e", hairstyle="bald", beard="#3d2b1f", expr=expr, skin="#e0ac69")
    sunglasses(g)
    return g

def sunglasses(g):
    r = g.headr
    for s in (-1, 1):
        box((s * 0.13, -r, 0.06), (0.17, 0.03, 0.1), "#111111", g.head, bevel=0.01)
    box((0, -r, 0.08), (0.36, 0.02, 0.03), "#111111", g.head)

def sit(g, seat_h=0.5):
    g.body.location.z = seat_h - 0.82 + 0.05
    for l in g.legs: l.rotation_euler = (-math.pi / 2 * 0.95, 0, 0)

def hold_phone_front(g, side=0, f=1, screen="#9fd8ff"):
    pose_arm(g, side, f, rx=1.25, ry=0.0, rz=(0.35 if side == 0 else -0.35))
    return phone((0, -0.06, -0.62), g.arms[side], rot=(0.3, 0, 0), screen=screen)

def arms_up(g, f=1, spread=2.5):
    pose_arm(g, 0, f, rx=0.2, ry=spread); pose_arm(g, 1, f, rx=0.2, ry=-spread)

def hands_hips(g, f=1):
    pose_arm(g, 0, f, rx=-0.3, ry=0.9, rz=0.0); pose_arm(g, 1, f, rx=-0.3, ry=-0.9, rz=0.0)

def run(g, f0, f1, period=8, amp=0.85, arms=True):
    f = f0; k = 0
    while f <= f1:
        s = 1 if k % 2 else -1
        pose_leg(g, 0, f, rx=s * amp); pose_leg(g, 1, f, rx=-s * amp)
        if arms: pose_arm(g, 0, f, rx=-s * 0.9); pose_arm(g, 1, f, rx=s * 0.9)
        f += period // 2; k += 1
    wobble(g.body, "location", 2, f0, f1, 0.05, period / 2, base=0)

def fly(o, f0, f1, p0, p1, h=2.0, spin=(6, 4, 0), steps=8):
    for i in range(steps + 1):
        k = i / steps; f = f0 + (f1 - f0) * k
        loc = tuple(p0[j] + (p1[j] - p0[j]) * k for j in range(3))
        loc = (loc[0], loc[1], loc[2] + h * 4 * k * (1 - k))
        key(o, "location", int(f), loc, 'LINEAR')
        key(o, "rotation_euler", int(f), (spin[0] * k, spin[1] * k, spin[2] * k), 'LINEAR')

# ------------------------------------------------------------------ oggetti
def battery(loc, pct, s=1.0, parent=None, label=True, blink=None):
    """icona batteria luminosa rivolta verso la camera (-Y)"""
    e = empty(loc, parent, name="batt"); e.scale = (s, s, s)
    box((0, 0, 0), (1.3, 0.1, 0.66), "#1b1b1f", e, bevel=0.05)
    box((0.72, 0, 0), (0.12, 0.1, 0.28), "#1b1b1f", e, bevel=0.02)
    box((0, -0.03, 0), (1.16, 0.06, 0.52), "#2d3436", e)
    col = "#ff3b3b" if pct <= 10 else ("#f1c40f" if pct < 50 else "#2ecc71")
    w = max(0.07, 1.1 * pct / 100)
    fill = box((-0.55 + w / 2, -0.07, 0), (w, 0.04, 0.46), col, e, emit=4.0)
    if blink:
        f0, f1, per = blink
        f = f0; on = True
        while f <= f1:
            vis(fill, f, on); on = not on; f += per
    if label:
        text(f"{pct}%", (0, -0.06, -0.85), 0.62, col, e, emit=2.5)
    EXTRA[e.name] = fill
    return e

def rod(p0, p1, r, col, parent=None, emit=0.0, seg=6):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    rot = d.to_track_quat('Z', 'Y').to_euler()
    return cyl(tuple((p0 + p1) / 2), r, d.length, col, parent, seg=seg, rot=tuple(rot), emit=emit)

def bolt(p0, p1, n=7, seed=0, col="#fff7a8", r=0.06, parent=None, jag=0.5):
    rnd = random.Random(seed)
    e = empty((0, 0, 0), parent, name="bolt")
    p0, p1 = Vector(p0), Vector(p1)
    pts = [p0]
    for k in range(1, n):
        q = p0 + (p1 - p0) * (k / n)
        pts.append(q + Vector((rnd.uniform(-jag, jag), rnd.uniform(-jag, jag) * 0.3, rnd.uniform(-jag, jag) * 0.3)))
    pts.append(p1)
    for a, b in zip(pts[:-1], pts[1:]):
        rod(a, b, r, col, e, emit=8.0)
        rod(a, b, r * 2.6, "#7fe8ff", e, emit=2.0)
    return e

def sparks(center, f0, f1, n=14, seed=1, r=1.0, parent=None, cols=("#fff36b", "#7fe8ff", "#ffffff"), size=0.05):
    rnd = random.Random(seed)
    for i in range(n):
        o = ico(center, size * rnd.uniform(0.7, 1.4), rnd.choice(cols), parent, sub=1, emit=7)
        s = rnd.randint(f0, max(f0, f1 - 8))
        a = rnd.uniform(0, 2 * math.pi); b = rnd.uniform(-0.6, 1.2)
        p1 = (center[0] + r * math.cos(a) * math.cos(b), center[1] + r * math.sin(a) * math.cos(b) * 0.6, center[2] + r * math.sin(b))
        keys(o, "location", [(s, center), (s + 8, p1)], 'LINEAR')
        keys(o, "scale", [(s - 1, (0.001,) * 3), (s, (1, 1, 1)), (s + 8, (0.001,) * 3)])
        if s - 1 > 0: key(o, "scale", 0, (0.001,) * 3)

def fire(loc, s, f0, f1, parent=None, seed=3):
    rnd = random.Random(seed)
    for k in range(7):
        col = ("#ff7a00", "#ffb400", "#ffe066", "#ff4d00")[k % 4]
        o = ico((loc[0] + rnd.uniform(-0.6, 0.6) * s, loc[1] + rnd.uniform(-0.3, 0.3) * s, loc[2] + (0.2 + 0.25 * k / 7) * s),
                s * (0.45 - 0.035 * k), col, parent, sub=1, emit=5, scale=(1, 1, 1.5))
        keys(o, "scale", [(0, (0.001,) * 3), (f0, (0.001,) * 3), (f0 + 6, (1, 1, 1.5))])
        if f1 > f0 + 8: wobble(o, "scale", 2, f0 + 7, f1, 0.4, 5 + k, base=1.5)

def smoke(loc, f0, f1, n=6, seed=4, parent=None, s=1.0):
    rnd = random.Random(seed)
    for i in range(n):
        o = ico(loc, 0.25 * s, "#95a5a6", parent, sub=1)
        st = f0 + i * max(1, (f1 - f0) // n)
        p1 = (loc[0] + rnd.uniform(-0.4, 0.4) * s, loc[1], loc[2] + 1.6 * s)
        keys(o, "location", [(st, loc), (st + 24, p1)], 'LINEAR')
        keys(o, "scale", [(0, (0.001,) * 3), (st - 1, (0.001,) * 3), (st, (0.5,) * 3), (st + 24, (1.8,) * 3)])

def nokia(loc, parent=None, s=1.0, rot=(0, 0, 0)):
    e = empty(loc, parent, rot=rot, name="nokia"); e.scale = (s, s, s)
    box((0, 0, 0), (0.17, 0.07, 0.42), "#34495e", e, bevel=0.03)
    box((0, -0.036, 0.09), (0.12, 0.01, 0.1), "#a8e063", e, emit=1.2)
    for r in range(3):
        for c in range(3):
            box((-0.045 + c * 0.045, -0.038, -0.04 - r * 0.045), (0.03, 0.01, 0.025), "#bdc3c7", e)
    cyl((0.06, 0, 0.24), 0.015, 0.08, "#2d3436", e, seg=6)
    return e

def nokia_charger(loc, parent=None, s=1.0, rot=(0, 0, 0)):
    e = empty(loc, parent, rot=rot, name="charger"); e.scale = (s, s, s)
    box((0, 0, 0), (0.22, 0.16, 0.2), "#2d3436", e, bevel=0.03)           # trasformatore
    for x in (-0.05, 0.05): box((x, 0, 0.14), (0.02, 0.04, 0.09), "#bdc3c7", e)
    rod((0, 0, -0.1), (0.05, -0.05, -0.45), 0.012, "#2d3436", e)
    cyl((0.05, -0.05, -0.5), 0.025, 0.1, "#2d3436", e, seg=8)
    cyl((0.05, -0.05, -0.57), 0.008, 0.05, "#bdc3c7", e, seg=6)             # spinotto sottile
    return e

def socket(loc, parent=None, s=1.0):
    e = empty(loc, parent, name="socket"); e.scale = (s, s, s)
    box((0, 0, 0), (0.3, 0.05, 0.3), "#f5f6fa", e, bevel=0.03)
    for x in (-0.05, 0.05): box((x, -0.03, 0), (0.025, 0.02, 0.06), "#2d3436", e)
    return e

def money(loc, parent=None, s=1.0, rot=(0, 0, 0), label="10"):
    e = empty(loc, parent, rot=rot, name="bill"); e.scale = (s, s, s)
    box((0, 0, 0), (0.5, 0.01, 0.25), "#58b368", e)
    text(label, (0, -0.012, -0.06), 0.16, "#1e5631", e)
    return e

def cape(g, col="#e74c3c"):
    c = empty((0, 0.19, 1.45), g.body, name="cape")
    box((0, 0.02, -0.55), (0.62, 0.03, 1.15), col, c, bevel=0.01)
    c.rotation_euler = (-0.18, 0, 0)
    return c

def hero(g):
    cape(g)
    battery((0, -0.175, 1.22), 100, s=0.25, parent=g.body, label=False)
    box((0, 0, 0.84), (0.58, 0.34, 0.1), "#f1c40f", g.body)  # cintura
    # mascherina
    r = g.headr
    box((0, -r * 0.97, 0.06), (0.42, 0.04, 0.12), "#e74c3c", g.head, bevel=0.01)

def asteroid(loc, r=2.0, col="#7f6a55", parent=None, seed=2, emit=0.0):
    e = empty(loc, parent, name="ast")
    ico((0, 0, 0), r, col, e, sub=2, scale=(1.1, 1, 0.9), emit=emit)
    rnd = random.Random(seed)
    for _ in range(10):
        th = rnd.uniform(0.3, 2.8); ph = rnd.uniform(0, 2 * math.pi)
        p = (r * 0.97 * math.sin(th) * math.cos(ph), r * 0.97 * math.sin(th) * math.sin(ph), r * 0.85 * math.cos(th))
        ico(p, r * rnd.uniform(0.12, 0.25), "#5a4a3c" if col == "#7f6a55" else "#aab2bd", e, sub=1, scale=(1, 1, 0.5))
    return e

def stars(n=220, rad=120, seed=3):
    rnd = random.Random(seed)
    for _ in range(n):
        a = rnd.uniform(0, 2 * math.pi); b = rnd.uniform(-0.2, 1.2)
        loc = (rad * math.cos(a) * math.cos(b), rad * math.sin(a) * math.cos(b) + 40, rad * math.sin(b))
        ico(loc, rnd.uniform(0.15, 0.4), "#ffffff", sub=1, emit=6)

def earth(loc, r=8):
    e = empty(loc, name="earth")
    ico((0, 0, 0), r, "#2f86eb", e, sub=3)
    rnd = random.Random(5)
    for _ in range(14):
        th = rnd.uniform(0, math.pi); ph = rnd.uniform(0, 2 * math.pi)
        p = (r * 0.93 * math.sin(th) * math.cos(ph), r * 0.93 * math.sin(th) * math.sin(ph), r * 0.93 * math.cos(th))
        ico(p, rnd.uniform(1.2, 2.6), "#4cc35a", e, sub=1, scale=(1, 1, 0.6))
    return e

def lamppost(loc, on_until=None):
    e = empty(loc, name="lamp")
    cyl((0, 0, 2.0), 0.08, 4.0, "#2d3436", e, seg=8)
    box((0, -0.35, 4.0), (0.12, 0.8, 0.1), "#2d3436", e)
    box((0, -0.7, 3.9), (0.4, 0.4, 0.15), "#2d3436", e, bevel=0.03)
    ico((0, -0.7, 3.78), 0.15, "#4b4b4b", e, sub=1)
    b = ico((0, -0.7, 3.77), 0.17, "#ffe9a0", e, sub=1, emit=8)
    if on_until is not None:
        vis(b, on_until, False)
    return e

def night_block(x, y, w, d, h, col="#2c3e50", seed=1, win="#ffd66b"):
    rnd = random.Random(seed)
    box((x, y, h / 2), (w, d, h), col, bevel=0.03)
    wins = []
    rows = max(1, int(h / 0.9)); cols = max(1, int(w / 0.8))
    for r in range(rows):
        for c in range(cols):
            if rnd.random() < 0.2: continue
            wx = x - w / 2 + (c + 0.5) * w / cols; wz = 0.6 + r * (h - 0.9) / max(1, rows - 0.5)
            if wz > h - 0.3: continue
            wins.append(box((wx, y - d / 2 - 0.02, wz), (w / cols * 0.5, 0.04, 0.45), win, emit=3.0))
    return wins

def night(sky="#141c40", amb="#5f73c2", amb_k=0.45, sun_e=0.8):
    sc = reset(sky=sky, sky_strength=0.7, amb=amb)
    set_amb(amb_k)
    return sun(energy=sun_e, color="#a9b8ff", rot=(0.9, 0.1, -0.4))

def set_amb(v, frame=None):
    nodes = bpy.context.scene.world.node_tree.nodes
    amb = [n for n in nodes if n.type == 'BACKGROUND' and n.name != "Background"][0]
    amb.inputs[1].default_value = v
    if frame is not None: amb.inputs[1].keyframe_insert("default_value", frame=frame)

def key_energy(light, pairs):
    for f, v in pairs:
        light.data.energy = v; light.data.keyframe_insert("energy", frame=f)
    for fc in _fcurves(light.data.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

def crowd(n=14, seed=7, center=(0, 0), spread=(5, 3), phones=True, face=None, phone_fwd=False):
    rnd = random.Random(seed)
    shirts = ["#e74c3c", "#9b59b6", "#f1c40f", "#e67e22", "#1abc9c", "#3498db", "#fd79a8", "#ffffff", "#00b894"]
    hairs = ["#2b1d16", "#f1c27d", "#7f4f24", "#111111", "#c0392b", "#dddddd"]
    gs = []
    for i in range(n):
        x = center[0] + rnd.uniform(-spread[0], spread[0]); y = center[1] + rnd.uniform(-spread[1], spread[1])
        rz = math.pi + rnd.uniform(-0.3, 0.3) if face is None else math.atan2(face[0] - x, -(face[1] - y)) + math.pi * 0
        if face is not None:
            dx, dy = face[0] - x, face[1] - y
            rz = math.atan2(dx, -dy)
        g = guy((x, y, 0), rotz=rz, shirt=rnd.choice(shirts), pants=rnd.choice(["#2c3e80", "#34495e", "#6d4c41"]),
                hair=rnd.choice(hairs), hairstyle=rnd.choice(["spiky", "bob", "bald"]), expr=rnd.choice(["happy", "shock", "laugh"]),
                skin=rnd.choice([SKIN, "#d9a066", "#8d5524", "#f6d5b8"]), old=rnd.random() < 0.15)
        if phones:
            if phone_fwd:
                pose_arm(g, 1, 1, rx=1.4, ry=0, rz=-0.2)
            else:
                pose_arm(g, 1, 1, rx=0.3, ry=-2.6)
            phone((0, -0.06, -0.65), g.arms[1])
        gs.append(g)
    return gs

def street(cx=0):
    outdoor(); road(y=-3, w=5)
    box((0, -0.3, 0.06), (200, 1.6, 0.12), "#d5dbdb")
    for x in (-9, -4.5, 4.5, 9):
        tree((x, 0.4, 0), s=1.1)

def bar_building(loc=(6, 2.2, 0), parent=None):
    e = empty(loc, parent, name="bar")
    box((0, 0, 1.75), (5, 3.5, 3.5), "#f6b93b", e, bevel=0.04)
    box((0, 0, 3.6), (5.3, 3.8, 0.2), "#b33939", e)
    box((0, -1.78, 1.1), (1.2, 0.06, 2.2), "#6e4424", e)          # porta
    box((-1.6, -1.78, 1.6), (1.3, 0.06, 1.1), "#bfe6ff", e, emit=0.3)
    box((1.6, -1.78, 1.6), (1.3, 0.06, 1.1), "#bfe6ff", e, emit=0.3)
    for k in range(6):  # tendone a strisce
        box((-2.1 + k * 0.84, -2.05, 2.55), (0.84, 0.6, 0.08), "#e74c3c" if k % 2 else "#ffffff", e, rot=(0.35, 0, 0))
    box((0, -1.8, 3.05), (2.0, 0.08, 0.6), "#2d3436", e)
    text("BAR", (0, -1.86, 2.88), 0.5, "#ffd400", e, emit=2.0)
    return e

def bar_room():
    for i in range(-6, 7):
        for j in range(-4, 5):
            box((i, j - 0.5, -0.05), (1, 1, 0.1), "#2d3436" if (i + j) % 2 else "#dfe6e9")
    box((0, 3.1, 2.5), (14, 0.2, 5), "#e58e26")
    box((0, 3.0, 0.6), (14, 0.06, 1.2), "#a0522d")
    # bancone
    box((-1.8, 1.6, 0.55), (3.2, 0.8, 1.1), "#6e4424", bevel=0.03)
    box((-1.8, 1.6, 1.13), (3.4, 0.95, 0.08), "#3d2b1f", bevel=0.02)
    for k in range(7):  # bottiglie sulla mensola
        x = -3.2 + k * 0.42
        cyl((x, 2.85, 2.1), 0.08, 0.4, ("#27ae60", "#c0392b", "#f39c12", "#8e44ad")[k % 4], seg=8, emit=0.4)
    box((-1.8, 2.9, 1.88), (3.4, 0.3, 0.06), "#3d2b1f")
    box((2.2, 2.98, 3.2), (1.8, 0.06, 0.7), "#2d3436")
    text("BAR", (2.2, 2.94, 3.0), 0.5, "#ffd400", emit=2.0)
    # tavolino
    cyl((2.4, 1.0, 0.75), 0.5, 0.06, "#6e4424", seg=12); cyl((2.4, 1.0, 0.37), 0.06, 0.75, "#2d3436", seg=6)

def couch(loc, color="#c0504d", rotz=0.0):
    e = empty(loc, rot=(0, 0, rotz), name="couch")
    box((0, 0, 0.25), (2.2, 0.9, 0.5), color, e, bevel=0.06)
    box((0, 0.38, 0.75), (2.2, 0.25, 0.7), color, e, bevel=0.06)
    for s in (-1, 1): box((s * 1.0, 0, 0.55), (0.25, 0.9, 0.4), color, e, bevel=0.06)
    cush = [box((s * 0.48, -0.05, 0.55), (0.9, 0.75, 0.15), "#d96a66", e, bevel=0.05) for s in (-1, 1)]
    EXTRA[e.name] = cush
    return e

def power_plant():
    for x in (-3.2, 3.2):
        cyl((x, 7, 3.5), 2.2, 7.0, "#bdc3c7", seg=16, r2=1.6)
        cyl((x, 7, 7.05), 1.65, 0.15, "#95a5a6", seg=16)
    box((0, 4.5, 1.5), (4, 2.5, 3), "#7f8c8d", bevel=0.04)
    box((0, 3.2, 2.3), (1.6, 0.08, 0.5), "#f1c40f")
    text("ALTA TENSIONE", (0, 3.14, 2.18), 0.22, "#2d3436")
    for x in (-5.5, -2.5, 2.5, 5.5):  # tralicci
        e = empty((x, 1.5, 0))
        for s in (-1, 1): rod((s * 0.5, 0, 0), (0, 0, 4.5), 0.05, "#636e72", e)
        box((0, 0, 3.8), (1.6, 0.08, 0.08), "#636e72", e)
    socket((0, 3.2, 1.0), s=4.0)

# ------------------------------------------------------------------ righe
def L0(N, final=False):  # Hai il telefono all'uno per cento.
    reset(); sun(); living_room()
    couch((0, 0.9, 0))
    g = P((0, 0.55, 0), expr="annoyed"); sit(g, 0.55)
    hold_phone_front(g, 0, screen="#ff6b6b")
    pose_arm(g, 1, 1, rx=0.2, rz=-0.1)
    battery((0, 0.2, 3.0), 1, s=0.7, blink=(1, N, 6))
    set_expr(g, "shock", int(N * 0.55))
    talk_head(g, 1, N, 0.04, 14)
    c, t = camera(35)
    cam_move(c, t, [(1, N, (0.3, -4.6, 2.2), (0.1, -3.2, 2.1), (0, 0.5, 1.6), (0, 0.5, 1.95))])

def L1(N):  # Cerchi il caricabatterie. Sparito.
    reset(); sun(); living_room()
    cc = couch((0, 1.4, 0))
    g = P((0, 0.1, 0), expr="annoyed")
    for k, cu in enumerate(EXTRA[cc.name]):
        f0 = int(N * (0.12 + 0.2 * k))
        key(cu, "location", f0, cu.location.copy())
        fly(cu, f0, f0 + 14, tuple(cu.location), (cu.location.x + (-2.6 if k == 0 else 2.6), -1.5, 0.1), h=2.2, spin=(4, 3, 1))
    for k, f in enumerate([1, int(N * 0.25), int(N * 0.5), int(N * 0.7)]):
        key(g.neck, "rotation_euler", f, (0, 0, (0.5, -0.5, 0.5, 0)[k]))
        pose_arm(g, k % 2, f, rx=1.0, rz=0.3 * (1 if k % 2 == 0 else -1))
        pose_arm(g, 1 - k % 2, f, rx=0.0)
    set_expr(g, "shock", int(N * 0.72))
    q = text("?", (0, 0.1, 2.75), 0.8, "#ffd400", emit=1.5)
    keys(q, "scale", [(int(N * 0.72) - 1, (0.001,) * 3), (int(N * 0.72) + 5, (1, 1, 1))])
    c, t = camera(32)
    cam_move(c, t, [(1, N, (0, -4.8, 1.9), (0, -4.3, 2.0), (0, 0.5, 1.4), (0, 0.5, 1.6))])

def L2(N):  # Tua madre ti dà quello del Nokia.
    reset(); sun(); living_room()
    m = MOM((0.75, 0.3, 0), rotz=-0.55, expr="happy")
    g = P((-0.75, 0.3, 0), rotz=0.55, expr="annoyed")
    pose_arm(m, 0, 1, rx=0.1); pose_arm(m, 0, int(N * 0.3), rx=1.35, rz=0.2)
    nokia_charger((0, -0.08, -0.62), m.arms[0], s=1.4, rot=(-1.3, 0, 0))
    set_expr(g, "angry", int(N * 0.6))
    talk_head(m, 1, N, 0.05, 9)
    c, t = camera(32)
    cam_move(c, t, [(1, N, (0, -4.3, 1.8), (0, -3.9, 1.8), (0, 0.3, 1.5), (0, 0.3, 1.5))])

def L3(N):  # Lo infili lo stesso. Prende fuoco.
    reset(); sun(); living_room()
    g = P((0, 0, 0), expr="neutral")
    pose_arm(g, 0, 1, rx=1.35, rz=0.45); pose_arm(g, 1, 1, rx=1.35, rz=-0.45)
    ph = phone((0, -0.06, -0.62), g.arms[0], rot=(0.25, 0, -0.4), screen="#ff6b6b")
    nokia_charger((0, -0.06, -0.7), g.arms[1], s=0.8, rot=(0.25, 0, 0.6))
    k0 = int(N * 0.48)
    fire((0, 0, 0.05), 0.4, k0, N, parent=ph)
    smoke((0, 0, 0.3), k0 + 4, N, parent=ph, s=0.5)
    set_expr(g, "shock", k0 + 2); set_expr(g, "scream", k0 + 10)
    c, t = camera(34)
    cam_move(c, t, [(1, N, (0.35, -2.5, 1.85), (0.3, -2.2, 1.85), (0, -0.4, 1.6), (0, -0.4, 1.65))])
    shake(c, k0, k0 + 10, 0.05)

def L4(N):  # Corri al bar sotto casa.
    reset(); sun(); street()
    bar_building((7, 2.2, 0))
    for x in (-8, 14): building((x, 4.5, 0), 4, 3, 6, "#74b9ff" if x < 0 else "#a29bfe")
    g = P((-5, -0.6, 0), rotz=math.pi / 2, expr="scream")
    keys(g.root, "location", [(1, (-5, -0.6, 0)), (N, (4.5, -0.6, 0))], 'LINEAR')
    run(g, 1, N, 8, 0.9)
    ph = phone((0, -0.06, -0.62), g.arms[0], screen="#ff6b6b")
    c, t = camera(30)
    cam_move(c, t, [(1, N, (-5.5, -6.5, 1.7), (3.0, -6.5, 1.7), (-4.5, -0.6, 1.2), (5.0, -0.6, 1.4))])

def L5(N):  # L'unica presa ce l'ha un tizio con tre telefoni.
    reset(); sun(); bar_room()
    socket((0.9, 2.97, 0.6))
    tz = TIZIO((0.9, 1.9, 0), rotz=0.0, expr="smug")
    sit(tz, 0.65)
    cyl((0.9, 2.0, 0.32), 0.25, 0.65, "#c0392b", seg=10)  # sgabello
    for k, (x, z) in enumerate([(0.45, 1.25), (1.35, 1.25), (0.9, 1.75)]):
        ph = phone((x, 1.6 - 0.05 * k, z), rot=(0.2, 0, 0.3 * (k - 1)), screen="#5cff7a")
        rod((x, 1.62, z - 0.15), (0.9 + 0.03 * (k - 1), 2.94, 0.6), 0.012, "#ecf0f1")
    pose_arm(tz, 0, 1, rx=0.9, rz=0.6); pose_arm(tz, 1, 1, rx=0.9, rz=-0.6)
    g = P((-1.4, -0.3, 0), rotz=2.4, expr="shock")
    talk_head(tz, 1, N, 0.04, 16)
    c, t = camera(30)
    cam_move(c, t, [(1, N, (-2.4, -2.8, 2.2), (-2.0, -2.3, 2.0), (0.6, 1.6, 1.3), (0.8, 1.7, 1.4))])

def L6(N):  # Gli offri dieci euro. Ne vuole cento.
    reset(); sun(); bar_room()
    socket((1.4, 2.97, 0.6))
    tz = TIZIO((0.9, 1.0, 0), rotz=-math.pi / 2 + 0.25, expr="smug")
    g = P((-0.9, 1.0, 0), rotz=math.pi / 2 - 0.25, expr="happy")
    pose_arm(g, 1, 1, rx=0.2); pose_arm(g, 1, int(N * 0.18), rx=1.4, rz=-0.2)
    money((0, -0.08, -0.62), g.arms[1], s=1.0, rot=(-1.3, 0, 0), label="10")
    k1 = int(N * 0.55)
    pose_arm(tz, 0, 1, rx=0.0); pose_arm(tz, 0, k1, rx=0.3, ry=2.3)
    sign = empty((0, 0, 0), name="sign")
    box((0.9, 0.3, 2.75), (1.1, 0.05, 0.6), "#ffffff", sign, bevel=0.02)
    text("100", (0.9, 0.26, 2.58), 0.45, "#e74c3c", sign)
    keys(sign, "scale", [(k1 - 1, (0.001,) * 3), (k1 + 5, (1, 1, 1))])
    set_expr(g, "shock", k1 + 3)
    wobble(tz.head, "rotation_euler", 2, k1, N, 0.25, 10, base=0)
    c, t = camera(30)
    cam_move(c, t, [(1, N, (0, -3.6, 1.85), (0, -3.3, 1.9), (0, 1.0, 1.6), (0, 1.0, 1.8))])

def L7(N):  # Gli stacchi la spina. Ti insegue.
    reset(); sun(); bar_room()
    socket((0.9, 2.97, 0.6))
    tz = TIZIO((1.2, 1.9, 0), rotz=0.0, expr="smug"); cyl((1.2, 2.0, 0.32), 0.25, 0.65, "#c0392b", seg=10)
    sit(tz, 0.65)
    g = P((-0.2, 2.0, 0), rotz=0.0, expr="angry")
    k0 = int(N * 0.3); k1 = int(N * 0.5)
    pose_arm(g, 0, 1, rx=-0.6); pose_arm(g, 0, k0, rx=-1.2, rz=-0.3)
    plug = box((0, 0, -0.66), (0.1, 0.1, 0.14), "#ecf0f1", g.arms[0])
    # il tizio si alza e insegue; tu scappi verso la camera a sinistra
    keys(g.root, "location", [(k0, (-0.2, 2.0, 0)), (N, (-2.6, -1.4, 0))], 'LINEAR')
    keys(g.root, "rotation_euler", [(k0, (0, 0, 0)), (k0 + 4, (0, 0, 0.6))])
    run(g, k0, N, 8, 0.9, arms=False)
    key(tz.body, "location", k1, tuple(tz.body.location))
    key(tz.body, "location", k1 + 4, (0, 0, 0))
    for l in tz.legs:
        key(l, "rotation_euler", k1, tuple(l.rotation_euler)); key(l, "rotation_euler", k1 + 4, (0, 0, 0))
    set_expr(tz, "angry", k1)
    keys(tz.root, "location", [(k1 + 4, (1.2, 1.9, 0)), (N, (-0.6, 0.2, 0))], 'LINEAR')
    keys(tz.root, "rotation_euler", [(k1 + 2, (0, 0, 0)), (k1 + 6, (0, 0, 0.75))])
    run(tz, k1 + 5, N, 8, 0.9)
    set_expr(g, "scream", k1)
    c, t = camera(28)
    cam_move(c, t, [(1, N, (0.2, -3.5, 2.2), (-0.6, -4.2, 2.2), (0.2, 1.8, 1.2), (-1.3, 0.3, 1.2))])

def L8(N):  # Scappi con la presa ancora attaccata al muro.
    reset(); sun(); street()
    bar_building((0, 10, 0))
    for x in (-7, 7): building((x, 10, 0), 4, 3, 6, "#74b9ff" if x < 0 else "#a29bfe")
    g = P((0.5, 6, 0), rotz=0.0, expr="scream")
    keys(g.root, "location", [(1, (0.5, 6, 0)), (N, (0.5, -1.0, 0))], 'LINEAR')
    run(g, 1, N, 8, 0.9, arms=False)
    pose_arm(g, 0, 1, rx=-0.7, rz=0.3); pose_arm(g, 1, 1, rx=0.9)
    # pezzo di muro trascinato con la presa
    w = empty((0, 0, 0), name="wallchunk")
    box((0, 0, 0.45), (1.1, 0.35, 0.9), "#f6b93b", w, bevel=0.04, rot=(0.1, 0.05, 0.1))
    box((0.2, 0.0, 0.2), (0.5, 0.37, 0.3), "#d98c4a", w)
    socket((0, -0.2, 0.55), w, s=1.0)
    keys(w, "location", [(1, (-0.3, 7.6, 0)), (N, (-0.3, 0.6, 0))], 'LINEAR')
    wobble(w, "rotation_euler", 1, 1, N, 0.15, 6, base=0)
    tz = TIZIO((-1.0, 9.5, 0), rotz=0.0, expr="angry")
    keys(tz.root, "location", [(1, (-1.0, 9.5, 0)), (N, (-1.0, 2.8, 0))], 'LINEAR')
    run(tz, 1, N, 8, 0.9)
    pose_arm(tz, 0, 1, rx=1.3)
    c, t = camera(30)
    cam_move(c, t, [(1, N, (1.6, 2.0, 1.7), (1.6, -5.0, 1.7), (0.0, 8.0, 1.0), (0.0, 1.0, 1.0))])
    # cavo dalla mano al muro (statico rispetto al gruppo): lo leghiamo al pezzo di muro
    cab = empty((0, 0, 0), w)
    rod((0, -0.2, 0.55), (0.75, -1.3, 0.85), 0.02, "#ecf0f1", cab)

def L9(N):  # Il muro viene giù. Il bar pure.
    reset(); sun(); street()
    b = bar_building((0, 5, 0))
    for x in (-7, 7): building((x, 5.5, 0), 4, 3, 6, "#74b9ff" if x < 0 else "#a29bfe")
    k0 = int(N * 0.28)
    keys(b, "location", [(k0, (0, 5, 0)), (k0 + 14, (0, 5.4, -3.2))])
    keys(b, "rotation_euler", [(k0, (0, 0, 0)), (k0 + 14, (0.35, 0.15, 0))])
    keys(b, "scale", [(k0 + 12, (1, 1, 1)), (k0 + 16, (1.05, 1.0, 0.001))])
    dust((0, 4.0, 0.5), k0 + 4, N, n=18)
    g = P((-0.8, -0.8, 0), rotz=math.pi * 0.85, expr="shock")
    tz = TIZIO((0.9, -0.6, 0), rotz=math.pi * 1.1, expr="shock")
    c, t = camera(28)
    cam_move(c, t, [(1, N, (0.3, -6.5, 1.6), (0.3, -7.2, 1.8), (0, 3, 1.8), (0, 3, 1.4))])
    shake(c, k0 + 6, k0 + 22, 0.12)

def dust(center, f0, f1, n=14, seed=2, r1=3.5):
    rnd = random.Random(seed)
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        o = ico(center, rnd.uniform(0.5, 1.0), "#ecf0f1", sub=1, emit=0.15)
        p1 = (center[0] + r1 * math.cos(a), center[1] + r1 * math.sin(a) * 0.6, center[2] + rnd.uniform(0.3, 2.5))
        keys(o, "location", [(f0, center), (f1, p1)])
        keys(o, "scale", [(0, (0.001,) * 3), (f0 - 1, (0.001,) * 3), (f0, (0.2,) * 3), (f0 + 4, (1.3,) * 3), (f1, (0.4,) * 3)])

def night_street(off_wave=None, n_lamps=6):
    """strada di sera: lampioni e case con finestre accese; off_wave=(f0, df) spegne in sequenza"""
    box((0, 0, -0.1), (300, 300, 0.2), "#2f4f2f"); road(y=-3, w=5)
    box((0, -0.3, 0.06), (200, 1.6, 0.12), "#7f8c8d")
    lamps = []
    for k in range(n_lamps):
        x = -9 + k * 3.6
        f_off = None if off_wave is None else off_wave[0] + int(abs(x) / 3.6 * off_wave[1])
        lamps.append(lamppost((x, 0.4, 0), on_until=f_off if (off_wave and abs(x) > 0.5) else None))
    wins_all = []
    for k, (x, h, col) in enumerate([(-9, 6, "#34495e"), (-4, 8, "#2c3e50"), (2, 7, "#3d3d6b"), (7.5, 9, "#2c3e50")]):
        ws = night_block(x, 5, 4, 3, h, col, seed=k)
        if off_wave:
            for w in ws: vis(w, off_wave[0] + int(abs(x) / 3.6 * off_wave[1]) + 2, False)
        wins_all += ws
    return lamps, wins_all

def L10(N):  # Ti attacchi a un lampione. Il quartiere va al buio.
    night()
    k0 = int(N * 0.5)
    night_street(off_wave=(k0, 3))
    lamppost((0, 0.4, 0))
    # il tuo lampione resta acceso fino alla fine
    g = P((0.25, 0.0, 0), rotz=-0.9, expr="happy")
    pose_arm(g, 0, 1, rx=1.2, rz=0.9); pose_arm(g, 1, 1, rx=1.2, rz=-0.9)
    ph = phone((0, -0.06, -0.62), g.arms[0], screen="#ff6b6b")
    rod((0.02, 0.32, 0.6), (0.35, -0.25, 1.05), 0.015, "#ecf0f1")
    set_expr(g, "shock", k0 + 6)
    c, t = camera(28)
    cam_move(c, t, [(1, N, (1.6, -3.6, 1.6), (2.4, -6.5, 2.4), (0, 0.3, 1.5), (0, 2.0, 2.6))])

def L11(N):  # Due per cento.
    night(amb_k=0.35)
    night_street(n_lamps=0)
    g = P((0, 0, 0), expr="happy")
    hold_phone_front(g, 0, screen="#ffcf6b")
    point((0, -0.9, 1.7), 60, "#ffd9a0")
    battery((0.0, -0.2, 2.95), 2, s=0.5)
    c, t = camera(36)
    cam_move(c, t, [(1, N, (0, -3.2, 2.1), (0, -2.7, 2.1), (0, 0, 2.0), (0, 0, 2.15))])

def L12(N):  # Ti attacchi alla centrale elettrica.
    night(sky="#2c2f6b", amb_k=0.55, sun_e=1.4)
    box((0, 0, -0.1), (300, 300, 0.2), "#3d5a3d")
    power_plant()
    g = P((-0.6, 0.4, 0), rotz=-0.3, expr="laugh")
    pose_arm(g, 1, 1, rx=1.0, rz=-0.6)
    phone((0, -0.06, -0.62), g.arms[1], screen="#ffcf6b")
    rod((-0.25, 0.1, 1.0), (0, 3.0, 1.0), 0.05, "#2d3436")
    k0 = int(N * 0.3)
    sparks((0, 3.0, 1.0), k0, N, n=30, r=1.6, size=0.07)
    c, t = camera(26)
    cam_move(c, t, [(1, N, (1.2, -3.0, 1.5), (1.4, -5.0, 2.2), (-0.3, 1.5, 1.4), (0, 3.0, 2.6))])

def L13(N):  # Mezza Italia al buio. Tre per cento.
    night(sky="#0d1330", amb_k=0.3)
    box((0, 0, -0.1), (300, 300, 0.2), "#1e2b1e")
    rnd = random.Random(11)
    k0 = int(N * 0.12)
    for i in range(9):
        for j in range(5):
            x = -12 + i * 3.0; y = 2 + j * 3.2; h = rnd.uniform(2.5, 7)
            ws = night_block(x, y, 2.2, 2.2, h, rnd.choice(["#2c3e50", "#34495e", "#3d3d6b"]), seed=i * 10 + j)
            if x < 0.5:
                for w in ws: vis(w, k0 + int((x + 12) * 1.6) + rnd.randint(0, 3), False)
    battery((0, 0, 9.5), 3, s=2.6)
    c, t = camera(28)
    cam_move(c, t, [(1, N, (0, -16, 9), (0, -14.5, 8.5), (0, 6, 3.5), (0, 6, 4.0))])

def L14(N):  # Arriva l'esercito. Cazzo.
    night(sky="#2c2f6b", amb_k=0.6, sun_e=1.6)
    box((0, 0, -0.1), (300, 300, 0.2), "#3d5a3d")
    power_plant()
    for k, x in enumerate((-2.3, 2.3)):
        tk = tank((x, 6, 0), rotz=0.0, s=0.8)
        keys(tk, "location", [(1, (x * 1.4, 8, 0)), (N, (x * 1.4, 2.4, 0))], 'LINEAR')
        for s in (-1, 1): ico((s * 0.7, -1.6, 0.9), 0.15, "#fff3b0", tk, sub=1, emit=6)
    for k in range(6):
        sd = guy((-5 + k * 2, 4, 0), rotz=0.0, shirt="#556b2f", pants="#556b2f", hat="helmet", expr="angry", hairstyle="bald")
        keys(sd.root, "location", [(1, (-5 + k * 2, 4, 0)), (N, (-5 + k * 2, 0.6, 0))], 'LINEAR')
        run(sd, 1, N, 10, 0.6)
    g = P((0.3, -1.6, 0), rotz=0.0, expr="shock")
    keys(g.root, "rotation_euler", [(1, (0, 0, math.pi)), (int(N * 0.3), (0, 0, math.pi)), (int(N * 0.4), (0, 0, 0))])
    set_expr(g, "scream", int(N * 0.55))
    c, t = camera(26)
    cam_move(c, t, [(1, N, (0.3, -5.6, 2.0), (0.3, -5.0, 2.0), (0.3, 2.5, 1.7), (0.3, 2.5, 1.6))])

def roof_storm(flash=()):
    s = night(sky="#1b1f33", amb="#7a86b0", amb_k=0.5, sun_e=1.0)
    box((0, 1, -0.2), (12, 8, 0.4), "#7f8c8d")
    box((0, 1, -5), (12, 8, 9.6), "#57606f")
    for x in (-4, 4): box((x, 4, 0.6), (1, 1, 1.2), "#636e72")       # comignoli
    box((2.5, 3.5, 0.9), (0.08, 0.08, 1.8), "#2d3436")                 # antenna
    for k in range(10): night_block(-14 + k * 3.2, 14, 2.6, 2.6, random.Random(k).uniform(3, 9), seed=k)
    rain = empty((0, 0, 0), name="rain")
    rnd = random.Random(9)
    for i in range(160):
        box((rnd.uniform(-7, 7), rnd.uniform(-3, 8), rnd.uniform(0, 18)), (0.02, 0.02, 0.5), "#a9c7ff", rain, emit=0.6)
    keys(rain, "location", [(1, (0, 0, 0)), (200, (0, 0, -40))], 'LINEAR')
    if flash:
        pairs = [(1, 1.0)]
        for f in flash: pairs += [(f, 9.0), (f + 2, 1.0), (f + 4, 6.0), (f + 6, 1.0)]
        key_energy(s, pairs)
    return s

def L15(N):  # Scappi sul tetto in mezzo al temporale.
    roof_storm(flash=(int(N * 0.4),))
    g = P((-3.5, 0.5, 0), rotz=math.pi / 2, expr="scream")
    keys(g.root, "location", [(1, (-3.5, 0.5, 0)), (N, (1.5, 0.5, 0))], 'LINEAR')
    run(g, 1, N, 8, 0.9, arms=False)
    pose_arm(g, 0, 1, rx=0.2, ry=2.6); pose_arm(g, 1, 1, rx=0.2, ry=-2.6)
    phone((0, -0.06, -0.65), g.arms[1], screen="#ffcf6b")
    c, t = camera(28)
    cam_move(c, t, [(1, N, (-3.2, -3.2, 1.6), (1.3, -3.2, 1.8), (-3.0, 0.5, 1.4), (1.5, 0.5, 1.5))])

def L16(N):  # Ti prende un fulmine in pieno.
    k0 = int(N * 0.3)
    roof_storm(flash=(k0,))
    g = P((0, 0.5, 0), expr="shock")
    arms_up(g, 1, 2.6)
    phone((0, -0.06, -0.65), g.arms[1], screen="#ffcf6b")
    b = bolt((0.3, 2.0, 14), (0.25, 0.4, 2.5), n=9, seed=4, r=0.07)
    vis(b, k0 - 1, False); vis(b, k0, True); vis(b, k0 + 6, False); vis(b, k0 + 8, True); vis(b, k0 + 12, False)
    gl = ico((0, 0.5, 1.4), 0.9, "#7fe8ff", sub=2, emit=3.0)
    vis(gl, 1, False); vis(gl, k0, True); vis(gl, k0 + 6, False)
    sparks((0, 0.5, 1.5), k0, N, n=40, r=2.2, size=0.07)
    set_expr(g, "scream", k0)
    c, t = camera(26)
    cam_move(c, t, [(1, N, (0, -5.0, 2.0), (0, -4.2, 2.4), (0, 0.5, 2.2), (0, 0.5, 2.8))])
    shake(c, k0, k0 + 14, 0.15)

def L17(N):  # Cento per cento. Anche tu.
    night(sky="#3b4b8a", amb="#c0c8ff", amb_k=0.7, sun_e=2.0)
    box((0, 1, -0.2), (12, 8, 0.4), "#7f8c8d")
    for x in (-4, 4): box((x, 4, 0.6), (1, 1, 1.2), "#636e72")
    for k in range(10): night_block(-14 + k * 3.2, 14, 2.6, 2.6, random.Random(k).uniform(3, 9), seed=k)
    g = P((0, 0.5, 0), expr="smug", hair="#111111")
    for k in range(5):  # capelli dritti
        box((-0.2 + k * 0.1, 0.5, 2.55 + 0.05 * (k % 2)), (0.06, 0.06, 0.35), "#111111", rot=(0, (k - 2) * 0.2, 0))
    hands_hips(g)
    battery((0, 0.4, 3.8), 100, s=0.6)
    k1 = int(N * 0.55)
    sparks((0, 0.5, 1.3), 1, N, n=24, r=1.4)
    set_expr(g, "laugh", k1)
    c, t = camera(32)
    cam_move(c, t, [(1, N, (0, -5.0, 2.1), (0, -4.3, 2.3), (0, 0.5, 2.1), (0, 0.5, 2.5))])

def L18(N):  # Ora ti escono scintille dalle dita.
    night(sky="#3b4b8a", amb="#c0c8ff", amb_k=0.6, sun_e=1.6)
    box((0, 1, -0.2), (12, 8, 0.4), "#7f8c8d")
    for k in range(10): night_block(-14 + k * 3.2, 14, 2.6, 2.6, random.Random(k).uniform(3, 9), seed=k)
    g = P((0, 0.5, 0), expr="shock")
    pose_arm(g, 0, 1, rx=1.3, rz=0.5); pose_arm(g, 1, 1, rx=1.3, rz=-0.5)
    key(g.neck, "rotation_euler", 1, (0.35, 0, 0))
    for side in (0, 1):
        sparks((0, 0, -0.68), 1, N, n=26, seed=side + 3, r=0.6, parent=g.arms[side], size=0.04)
        point((0, 0, -0.7), 15, "#7fe8ff")
    set_expr(g, "laugh", int(N * 0.55))
    c, t = camera(34)
    cam_move(c, t, [(1, N, (0.4, -2.6, 2.0), (0.2, -2.2, 2.05), (0, 0.0, 1.55), (0, 0.0, 1.6))])

def city_day():
    outdoor(); road(y=-3, w=5)
    for k, (x, h, col) in enumerate([(-10, 8, "#74b9ff"), (-5, 11, "#ff7675"), (0, 9, "#fdcb6e"), (5, 12, "#a29bfe"), (10, 7, "#55efc4")]):
        building((x, 8, 0), 4, 3, h, col)

def L19(N):  # Diventi un supereroe: Power Bank Man.
    reset(sky="#7fd3ff"); sun(); city_day()
    g = P((0, 0, 0), expr="smug")
    hero(g)
    hands_hips(g)
    k1 = int(N * 0.45)
    set_expr(g, "happy", k1)
    keys(g.root, "location", [(1, (0, 0, 0)), (k1, (0, 0, 0)), (k1 + 10, (0, 0, 0.5))])
    wobble(g.body, "location", 2, k1 + 10, N, 0.06, 18, base=0)
    sparks((0, 0, 1.3), k1, N, n=24, r=1.6)
    c, t = camera(26)
    cam_move(c, t, [(1, N, (0.8, -4.0, 0.6), (0.4, -3.2, 0.7), (0, 0, 1.8), (0, 0, 2.2))])

def L20(N):  # Ricarichi i telefoni di tutta la città.
    reset(sky="#7fd3ff"); sun(); city_day()
    gs = crowd(12, seed=5, center=(0, 0.5), spread=(5, 1.6))
    g = P((0, 3.0, 3.6), expr="laugh", rotz=0.0)
    hero(g)
    pose_arm(g, 0, 1, rx=1.0, ry=0.6); pose_arm(g, 1, 1, rx=1.0, ry=-0.6)
    wobble(g.root, "location", 2, 1, N, 0.12, 20, base=3.6)
    for k, h in enumerate(gs):
        x, y, _ = h.root.location
        f0 = 2 + int(k * (N - 14) / len(gs))
        b = bolt((0, 2.7, 4.4), (x - 0.3 * math.cos(h.root.rotation_euler.z), y, 2.2), n=6, seed=k, r=0.035, jag=0.35)
        vis(b, 1, False, start_hidden=True); vis(b, f0, True); vis(b, f0 + 5, False)
        sparks((x, y, 2.3), f0, f0 + 10, n=5, seed=k, r=0.6)
    c, t = camera(28)
    cam_move(c, t, [(1, N, (0, -7.5, 2.4), (0, -7.0, 3.0), (0, 1.5, 2.5), (0, 1.5, 3.0))])

def space():
    reset(sky="#05051a", sky_strength=0.3); sun(rot=(0.6, 0.2, 0.8), energy=3.0)
    stars()

def L21(N):  # Un asteroide punta dritto sulla Terra.
    space()
    earth((0, 22, -9), r=9)
    a = asteroid((0, 0, 0), r=2.0)
    keys(a, "location", [(1, (14, 34, 18)), (N, (4, 26, 6))], 'LINEAR')
    keys(a, "rotation_euler", [(1, (0, 0, 0)), (N, (1.5, 1.0, 0.5))], 'LINEAR')
    for k in range(5):
        f = ico((0, 0, 0), 1.4 - k * 0.2, ("#ff7675", "#fdcb6e", "#e17055", "#fab1a0", "#ffeaa7")[k], a, sub=1, emit=3)
        f.location = (0.9 + k * 0.7, 0.6 + k * 0.5, 0.9 + k * 0.7)
    c, t = camera(30)
    cam_move(c, t, [(1, N, (0, -6, 2), (0, -5, 2.5), (2, 26, 2), (3.5, 26, 4.5))])

def L22(N):  # Lo fermi a mani nude.
    space()
    earth((-6, 30, -16), r=9)
    g = P((0, 0, 0), expr="angry")
    hero(g)
    g.root.rotation_euler = (0, 0, math.pi)  # di spalle: guarda l'asteroide
    pose_arm(g, 0, 1, rx=1.5, rz=0.25); pose_arm(g, 1, 1, rx=1.5, rz=-0.25)
    k0 = int(N * 0.35)
    a = asteroid((0, 0, 0), r=2.2)
    keys(a, "location", [(1, (3, 12, 6)), (k0, (0, 3.2, 1.6))], 'LINEAR')
    keys(a, "location", [(k0 + 1, (0, 3.3, 1.6)), (N, (0, 3.25, 1.6))])
    keys(g.root, "location", [(k0, (0, 0, 0)), (k0 + 4, (0, -0.4, 0)), (k0 + 10, (0, -0.2, 0))])
    sparks((0, 1.2, 1.5), k0, N, n=40, r=2.0, size=0.08)
    c, t = camera(28)
    cam_move(c, t, [(1, N, (2.5, -4.5, 1.2), (2.2, -4.2, 1.4), (0, 2, 1.6), (0, 2, 1.6))])
    shake(c, k0, k0 + 14, 0.15)

def L23(N):  # Lo ricarichi e diventa una luna.
    space()
    earth((-4, 26, -12), r=9)
    k0 = int(N * 0.45)
    a = asteroid((3, 16, 5), r=2.4)
    m = asteroid((3, 16, 5), r=2.4, col="#ecf0f1", emit=0.4, seed=7)
    vis(a, k0, False); vis(m, k0, True, start_hidden=True)
    gl = ico((3, 16, 5), 3.2, "#7fe8ff", sub=2, emit=2.0)
    vis(gl, 1, False, start_hidden=True); vis(gl, k0 - 6, True); vis(gl, k0 + 4, False)
    g = P((-0.8, 0, 0), expr="happy")
    hero(g)
    pose_arm(g, 1, 1, rx=0.4, ry=-2.4)
    b = bolt((-0.4, 0.2, 2.5), (2.5, 14.5, 4.6), n=10, seed=2, r=0.05)
    vis(b, 1, False, start_hidden=True); vis(b, int(N * 0.12), True); vis(b, k0, False)
    set_expr(g, "laugh", k0)
    c, t = camera(30)
    cam_move(c, t, [(1, N, (-1.5, -5.0, 1.8), (-1.8, -5.8, 2.2), (0.8, 6, 2.8), (1.0, 8, 3.4))])

def L24(N):  # L'ONU ti fa una statua d'oro.
    reset(sky="#7fd3ff"); sun()
    outdoor(ground="#b8e994")
    box((0, 3, 0.6), (2.6, 2.6, 1.2), "#dfe6e9", bevel=0.05)
    text("EROE", (0, 1.67, 0.42), 0.5, "#2d3436")
    gold = "#f5c518"
    st = guy((0, 3, 1.2), shirt=gold, pants=gold, skin=gold, hair=gold, expr="smug", scale=1.4)
    for o in [st.root] + list(st.root.children_recursive):
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(mat(gold, emit=0.25, rough=0.3))
    cape(st, gold)
    hands_hips(st)
    for k, x in enumerate((-5, -3.2, 3.2, 5)):
        cyl((x, 4.5, 2.0), 0.05, 4.0, "#bdc3c7", seg=6)
        box((x + 0.5, 4.5, 3.6), (1.0, 0.03, 0.65), "#4b9fe1")
        ico((x + 0.5, 4.47, 3.6), 0.16, "#ffffff", sub=1, scale=(1, 0.2, 1))
    rnd = random.Random(12)
    for (x, y) in [(-3.0, -0.6), (-1.9, 0.3), (1.9, 0.3), (3.0, -0.6), (-2.6, 1.3), (2.6, 1.3)]:
        h = guy((x, y, 0), rotz=math.pi + rnd.uniform(-0.3, 0.3), shirt=rnd.choice(["#e74c3c", "#9b59b6", "#1abc9c", "#3498db", "#fd79a8"]),
                hair=rnd.choice(["#2b1d16", "#f1c27d", "#111111"]), hairstyle=rnd.choice(["spiky", "bob"]), expr="happy",
                skin=rnd.choice([SKIN, "#d9a066", "#8d5524"]))
        arms_up(h, 1, 2.6)
    c, t = camera(28)
    cam_move(c, t, [(1, N, (0, -6.0, 3.0), (0, -5.2, 3.6), (0, 3, 3.1), (0, 3, 3.4))])

def L25(N):  # Alla festa tutti ti chiedono una ricarica.
    reset(sky="#140c2b", sky_strength=0.5, amb="#b48cff"); set_amb(0.45)
    sun(energy=1.2, color="#d6b4ff")
    for i in range(-6, 7):
        for j in range(-4, 5):
            box((i, j - 0.5, -0.05), (1, 1, 0.1), ("#e84393", "#0984e3", "#00b894", "#fdcb6e")[(i + j) % 4], emit=0.35)
    box((0, 4.1, 2.5), (14, 0.2, 5), "#2d1b4e")
    db = ico((0, 1.5, 4.2), 0.5, "#dfe6e9", sub=1, emit=1.5); spin(db, 1, N, axis=2, steps=False, turns=0.5)
    for k, (x, col) in enumerate([(-3, "#ff4dd2"), (3, "#4dd2ff"), (0, "#fff34d")]):
        point((x, 0.5, 3.5), 200, col)
    g = P((0, 0.6, 0), expr="annoyed")
    hero(g)
    gs = []
    rnd = random.Random(3)
    for k in range(9):
        a = math.pi * (0.15 + 0.7 * k / 8) + math.pi
        x, y = 1.9 * math.cos(a) * 1.3, 0.6 + 1.9 * math.sin(a) * -0.8 + 1.4
        h = guy((x, y, 0), rotz=0, shirt=rnd.choice(["#e74c3c", "#9b59b6", "#f1c40f", "#1abc9c", "#fd79a8", "#ffffff"]),
                hair=rnd.choice(["#2b1d16", "#f1c27d", "#111111", "#c0392b"]), hairstyle=rnd.choice(["spiky", "bob"]),
                expr=rnd.choice(["happy", "laugh"]), skin=rnd.choice([SKIN, "#d9a066", "#8d5524"]))
        dx, dy = 0 - x, 0.6 - y; h.root.rotation_euler = (0, 0, math.atan2(dx, -dy))
        pose_arm(h, 1, 1, rx=1.4, rz=-0.1)
        phone((0, -0.06, -0.65), h.arms[1], screen="#ff6b6b")
        bob(h, 1, N, 0.04, 8 + k % 3)
    set_expr(g, "angry", int(N * 0.6))
    c, t = camera(30)
    cam_move(c, t, [(1, N, (0, -4.5, 2.6), (0, -4.0, 2.6), (0, 0.8, 1.6), (0, 0.8, 1.7))])

def L26(N):  # Tua madre ti chiede di caricare il Nokia.
    reset(sky="#140c2b", sky_strength=0.5, amb="#b48cff"); set_amb(0.5)
    sun(energy=1.6, color="#d6b4ff")
    for i in range(-6, 7):
        for j in range(-4, 5):
            box((i, j - 0.5, -0.05), (1, 1, 0.1), ("#e84393", "#0984e3", "#00b894", "#fdcb6e")[(i + j) % 4], emit=0.35)
    box((0, 4.1, 2.5), (14, 0.2, 5), "#2d1b4e")
    for k, (x, col) in enumerate([(-3, "#ff4dd2"), (3, "#4dd2ff")]): point((x, 0.5, 3.5), 200, col)
    m = MOM((0.75, 0.3, 0), rotz=-0.55, expr="happy")
    g = P((-0.75, 0.3, 0), rotz=0.55, expr="annoyed")
    hero(g)
    pose_arm(m, 0, 1, rx=0.2); pose_arm(m, 0, int(N * 0.25), rx=1.35, rz=0.2)
    nokia((0, -0.06, -0.64), m.arms[0], s=1.4, rot=(-0.2, 0, 0))
    set_expr(g, "angry", int(N * 0.6))
    talk_head(m, 1, N, 0.05, 9)
    c, t = camera(32)
    cam_move(c, t, [(1, N, (0, -4.3, 1.9), (0, -3.6, 1.9), (0, 0.3, 1.6), (0, 0.3, 1.6))])

def L27(N):  # Ti scarichi tutto in un colpo.
    reset(sky="#140c2b", sky_strength=0.5, amb="#b48cff")
    s = sun(energy=1.6, color="#d6b4ff")
    for i in range(-6, 7):
        for j in range(-4, 5):
            box((i, j - 0.5, -0.05), (1, 1, 0.1), ("#e84393", "#0984e3", "#00b894", "#fdcb6e")[(i + j) % 4], emit=0.35)
    box((0, 4.1, 2.5), (14, 0.2, 5), "#2d1b4e")
    k0 = int(N * 0.4)
    g = P((0, 0.3, 0), expr="scream")
    hero(g)
    arms_up(g, 1, 2.6)
    gl = ico((0, 0.3, 1.4), 1.0, "#fff7a8", sub=2, emit=6.0)
    keys(gl, "scale", [(0, (0.001,) * 3), (k0 - 1, (0.001,) * 3), (k0 + 5, (6, 6, 6)), (k0 + 9, (0.001,) * 3)])
    for k in range(8):
        a = k / 8 * 2 * math.pi
        b = bolt((0, 0.3, 1.6), (4 * math.cos(a), 0.3 + 1.5 * math.sin(a), 1.6 + 3 * math.sin(a)), n=6, seed=k, r=0.05)
        vis(b, 1, False, start_hidden=True); vis(b, k0, True); vis(b, k0 + 6, False)
    sparks((0, 0.3, 1.6), k0, N, n=40, r=3.0, size=0.08)
    set_amb(0.75, 1); set_amb(0.75, k0 + 7); set_amb(0.08, k0 + 9)
    key_energy(s, [(1, 1.6), (k0 + 8, 0.15)])
    set_expr(g, "shock", k0 + 9)
    smoke((0, 0.3, 2.4), k0 + 9, N, n=4, s=0.8)
    c, t = camera(30)
    cam_move(c, t, [(1, N, (0, -4.6, 2.0), (0, -4.0, 2.0), (0, 0.3, 1.6), (0, 0.3, 1.6))])
    shake(c, k0, k0 + 10, 0.15)

def L28(N):  # Svieni sul divano.
    reset(); sun(); living_room()
    couch((0, 0.9, 0))
    g = P((0, -0.1, 0), expr="scream")
    hero(g)
    k0 = int(N * 0.3)
    keys(g.root, "rotation_euler", [(1, (0, 0, 0)), (k0, (0.1, 0, 0)), (k0 + 8, (-1.35, 0, 0))])
    keys(g.root, "location", [(k0, (0, -0.1, 0)), (k0 + 8, (0, 0.5, 0.55))])
    set_expr(g, "shock", k0 + 7)
    dz = empty((0, 0, 0.55), g.head, name="dizzy")
    for k in range(5):
        a = k / 5 * 2 * math.pi
        ico((0.45 * math.cos(a), 0.45 * math.sin(a), 0), 0.07, "#ffd400", dz, sub=1, emit=4)
    keys(dz, "scale", [(k0 + 7, (0.001,) * 3), (k0 + 9, (1, 1, 1))])
    spin(dz, 1, N, axis=2, steps=False, turns=2)
    c, t = camera(30)
    cam_move(c, t, [(1, N, (0.6, -4.0, 2.8), (0.4, -3.0, 3.6), (0, 0.4, 1.2), (0, 0.6, 0.8))])

def L29(N):  # Ti svegli. Il telefono ha fatto gli aggiornamenti.
    reset(); sun(); living_room()
    couch((0, 0.9, 0))
    g = P((0, 0.55, 0), expr="annoyed"); sit(g, 0.55)
    hero(g)
    hold_phone_front(g, 0, screen="#9fd8ff")
    pose_arm(g, 1, 1, rx=0.2, rz=-0.1)
    # schermata di aggiornamento sopra la testa
    pan = empty((0, 0.2, 3.0), name="upd")
    box((0, 0, 0), (2.2, 0.06, 0.8), "#1e272e", pan, bevel=0.04)
    text("AGGIORNAMENTO", (0, -0.04, 0.08), 0.24, "#ffffff", pan, emit=1.5)
    box((0, -0.04, -0.2), (1.8, 0.02, 0.14), "#636e72", pan)
    barf = box((0, -0.06, -0.2), (1.76, 0.02, 0.1), "#3fe0ff", pan, emit=3)
    keys(barf, "scale", [(1, (0.02, 1, 1)), (int(N * 0.75), (1, 1, 1))])
    keys(barf, "location", [(1, (-0.86, -0.06, -0.2)), (int(N * 0.75), (0, -0.06, -0.2))])
    keys(pan, "scale", [(int(N * 0.25) - 1, (0.001,) * 3), (int(N * 0.25) + 5, (1, 1, 1))])
    set_expr(g, "shock", int(N * 0.3))
    c, t = camera(35)
    cam_move(c, t, [(1, N, (0.3, -4.6, 2.2), (0.1, -3.6, 2.2), (0, 0.5, 1.7), (0, 0.5, 2.1))])

def L30(N):  # Ora hai il telefono all'uno per cento.
    L0(N)

SHOTS = {i: globals()[f"L{i}"] for i in range(31)}

if __name__ == "__main__":
    import os
    i = int(sys.argv[1]); mode = sys.argv[2] if len(sys.argv) > 2 else "still"
    N = int(sys.argv[3]) if len(sys.argv) > 3 else 48
    SHOTS[i](N)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, N
    if mode == "still":
        os.makedirs(f"{BASE}/stills", exist_ok=True)
        for fr in [int(a) for a in (sys.argv[4].split(",") if len(sys.argv) > 4 else [str(N // 2)])]:
            sc.frame_set(fr)
            sc.render.filepath = f"{BASE}/stills/L{i:02d}_{fr:03d}.png"
            bpy.ops.render.render(write_still=True)
    else:
        os.makedirs(f"{BASE}/frames/L{i:02d}", exist_ok=True)
        done = 0
        for fr in range(1, N + 1):
            fp = f"{BASE}/frames/L{i:02d}/f{fr:04d}.png"
            if os.path.exists(fp): continue
            sc.frame_set(fr); sc.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            done += 1
            if done >= 40: break
