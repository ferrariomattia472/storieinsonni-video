"""Scene del video "Il maglione della zia". Uso: python3 shots.py <riga> [still|anim] [frames] [f1,f2]"""
import sys, json, math, random
sys.path.insert(0, '/home/claude/maglione')
from lib3d import *
from mathutils import Vector
from lib3d import _fcurves

BASE = "/home/claude/maglione"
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

# ------------------------------------------------------------------ personaggi del vicino
def VICINO(loc=(0, 0, 0), rotz=0.0, expr="smug"):
    g = guy(loc, rotz, shirt="#f5f6fa", pants="#7f8c8d", hairstyle="bald", beard="#3d2b1f", expr=expr, skin="#f0b98d", headr=0.4)
    ico((0, -0.12, 1.0), 0.33, "#f5f6fa", g.body, sub=2, scale=(1, 0.8, 0.9))      # pancia
    for s in (-1, 1): ico((s * 0.2, 0.05, 0.42), 0.09, "#3d2b1f", g.head, sub=1)   # ciuffi ai lati
    return g

def VECCHIA(loc=(0, 0, 0), rotz=0.0, expr="neutral"):
    g = guy(loc, rotz, shirt="#a569bd", pants="#5d4037", hairstyle="bald", old=True, glasses=True, expr=expr, scale=0.88)
    ico((0, 0.12, 0.42), 0.17, "#e8e8e8", g.head, sub=1)                            # chignon
    ico((0, 0.0, 0.3), 0.32, "#e8e8e8", g.head, sub=1, scale=(1.1, 1.05, 0.55))
    box((0, -0.05, 0.45), (0.6, 0.38, 0.75), "#a569bd", g.body, bevel=0.05)         # gonna
    return g

def ADMIN(loc=(0, 0, 0), rotz=0.0, expr="smug"):
    return guy(loc, rotz, shirt="#dfe6e9", pants="#2c3e50", tie="#c0392b", glasses=True, hair="#7f8c8d", hairstyle="bob", expr=expr)

# ------------------------------------------------------------------ oggetti
def drill(loc, parent=None, s=1.0, rot=(0, 0, 0), col="#f39c12", spin_rng=None):
    """trapano: punta lungo -Y locale, impugnatura verso -Z"""
    e = empty(loc, parent, rot=rot, name="drill"); e.scale = (s, s, s)
    box((0, 0.15, 0), (0.17, 0.42, 0.21), col, e, bevel=0.04)
    box((0, 0.38, 0), (0.15, 0.08, 0.17), "#2d3436", e, bevel=0.02)
    box((0, 0.24, -0.2), (0.12, 0.13, 0.32), "#2d3436", e, rot=(0.25, 0, 0), bevel=0.02)
    box((0, 0.28, -0.38), (0.2, 0.24, 0.09), "#2d3436", e, bevel=0.02)
    cyl((0, -0.1, 0), 0.055, 0.13, "#7f8c8d", e, seg=8, rot=(math.pi / 2, 0, 0))
    b = empty((0, -0.16, 0), e, name="bit")
    cyl((0, -0.16, 0), 0.02, 0.32, "#dfe6e9", b, seg=6, rot=(math.pi / 2, 0, 0))
    box((0, -0.16, 0), (0.055, 0.28, 0.012), "#95a5a6", b)
    if spin_rng:
        f0, f1 = spin_rng
        keys(b, "rotation_euler", [(f0, (0, 0, 0)), (f1, (0, (f1 - f0) * 1.3, 0))], 'LINEAR')
    EXTRA[e.name] = b
    return e

def hand_drill(g, side=0, f=1, s=1.0, spin_rng=None, col="#f39c12", rx=1.4, rz=None):
    pose_arm(g, side, f, rx=rx, rz=(0.25 if side == 0 else -0.25) if rz is None else rz)
    return drill((0, -0.05, -0.62), g.arms[side], s=s, rot=(math.pi / 2, 0, 0), col=col, spin_rng=spin_rng)

def wall_bit(x, z, f0, f1, wall_y=3.0, s=2.6, f_in=8, seed=0):
    """la punta del trapano del vicino che esce dal muro, con polvere"""
    d = drill((x, wall_y + 0.5 * s, z), s=s, spin_rng=(1, f1))
    keys(d, "location", [(f0, (x, wall_y + 0.5 * s, z)), (f0 + f_in, (x, wall_y + 0.17 * s, z))])
    wobble(d, "location", 0, f0 + f_in, f1, 0.015, 3, base=x)
    hole = cyl((x, wall_y - 0.005, z), 0.09 * s, 0.02, "#2d1f1a", rot=(math.pi / 2, 0, 0), seg=10)
    keys(hole, "scale", [(0, (0.001,) * 3), (f0 + 2, (0.001,) * 3), (f0 + 5, (1, 1, 1))])
    sparks((x, wall_y - 0.1, z), f0 + 3, f1, n=16, seed=seed, r=0.7, cols=("#d7ccc8", "#bcaaa4", "#efebe9"), size=0.05)
    return d

def dust(center, f0, f1, n=14, seed=2, r1=3.5):
    rnd = random.Random(seed)
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        o = ico(center, rnd.uniform(0.5, 1.0), "#ecf0f1", sub=1, emit=0.15)
        p1 = (center[0] + r1 * math.cos(a), center[1] + r1 * math.sin(a) * 0.6, center[2] + rnd.uniform(0.3, 2.5))
        keys(o, "location", [(f0, center), (f1, p1)])
        keys(o, "scale", [(0, (0.001,) * 3), (f0 - 1, (0.001,) * 3), (f0, (0.2,) * 3), (f0 + 4, (1.3,) * 3), (f1, (0.4,) * 3)])

def bed(loc, blanket="#3498db"):
    e = empty(loc, name="bed")
    box((0, 0, 0.25), (1.8, 2.4, 0.5), "#8e5a2b", e, bevel=0.04)
    box((0, 0, 0.56), (1.7, 2.3, 0.18), "#ecf0f1", e, bevel=0.05)
    box((0, 1.17, 0.95), (1.95, 0.12, 1.1), "#6e4424", e, bevel=0.04)
    box((0, 0.85, 0.72), (0.95, 0.42, 0.16), "#ffffff", e, bevel=0.06)
    box((0, -0.35, 0.69), (1.76, 1.55, 0.1), blanket, e, bevel=0.04)
    return e

def clock(loc, txt="7:00", parent=None, s=1.0):
    e = empty(loc, parent, name="clock"); e.scale = (s, s, s)
    box((0, 0, 0), (0.55, 0.25, 0.3), "#2d3436", e, bevel=0.04)
    text(txt, (0, -0.135, -0.07), 0.2, "#ff3b3b", e, emit=4)
    return e

def bedroom(wall="#8c7ae6", clock_on=True):
    for i in range(-6, 7):
        for j in range(-4, 5):
            box((i, j - 0.5, -0.05), (1, 1, 0.1), "#d4a373" if (i + j) % 2 else "#e9c46a")
    box((0, 3.1, 2.5), (14, 0.2, 5), wall)
    box((-4.6, 0, 2.5), (0.2, 10, 5), wall)
    box((0, 2.98, 0.08), (14, 0.06, 0.16), "#ffffff")
    window_frame((-2.9, 2.98, 2.6), 1.4, 1.3, sky="#ffd8a8")
    box((2.9, 2.98, 2.7), (0.9, 0.06, 1.2), "#e84393")       # poster
    text("ROCK", (2.9, 2.94, 2.55), 0.28, "#ffffff")
    bed((0, 1.75, 0))
    box((-1.55, 2.5, 0.3), (0.7, 0.6, 0.6), "#6e4424", bevel=0.03)   # comodino
    if clock_on: clock((-1.55, 2.4, 0.75))

def tappi(g):
    for s in (-1, 1): ico((s * g.headr * 1.02, 0, 0), 0.07, "#f1c40f", g.head, sub=1)

def zzz(loc, f0, f1, parent=None):
    for k in range(3):
        z = text("Z", (0, 0, 0), 0.3 + 0.1 * k, "#ffffff", parent, emit=1.5)
        st = f0 + k * 10
        keys(z, "location", [(st, loc), (st + 30, (loc[0] + 0.5 + 0.2 * k, loc[1], loc[2] + 1.0 + 0.3 * k))], 'LINEAR')
        keys(z, "scale", [(0, (0.001,) * 3), (st - 1, (0.001,) * 3), (st, (1, 1, 1)), (st + 30, (0.001,) * 3)])

def lie(g, y=0.6, z=0.9):
    g.root.rotation_euler = (-math.pi / 2, 0, 0)
    g.root.location = (g.root.location.x, y, z)

def jackhammer(loc, parent=None, s=1.0, rot=(0, 0, 0)):
    e = empty(loc, parent, rot=rot, name="jack"); e.scale = (s, s, s)
    box((0, 0, 0), (0.7, 0.1, 0.1), "#2d3436", e, bevel=0.03)                # manubrio
    cyl((0, 0, -0.35), 0.13, 0.6, "#f1c40f", e, seg=10)
    cyl((0, 0, -0.75), 0.05, 0.3, "#7f8c8d", e, seg=6)
    cyl((0, 0, -0.95), 0.03, 0.15, "#bdc3c7", e, seg=6, r2=0.0)
    return e

def debris(center, f0, f1, n=12, seed=3, col="#d4a373", fall=4.0):
    rnd = random.Random(seed)
    for i in range(n):
        o = box(center, (rnd.uniform(0.2, 0.5), rnd.uniform(0.2, 0.5), 0.12), col if i % 2 else "#bcaaa4", rot=(rnd.random(), rnd.random(), rnd.random()))
        p1 = (center[0] + rnd.uniform(-1.8, 1.8), center[1] + rnd.uniform(-1.2, 1.2), 0.06)
        keys(o, "location", [(f0, center), (f0 + 10 + rnd.randint(0, 5), p1)])
        keys(o, "scale", [(0, (0.001,) * 3), (f0 - 1, (0.001,) * 3), (f0, (1, 1, 1))])

def pigeon(loc, rotz=0.0, f_spin=None):
    e = empty(loc, rot=(0, 0, rotz), name="pigeon")
    ico((0, 0, 0.22), 0.2, "#95a5a6", e, sub=1, scale=(0.9, 1.3, 0.9))
    ico((0, -0.22, 0.42), 0.11, "#7f8c8d", e, sub=1)
    ico((0, -0.13, 0.32), 0.1, "#5ba08a", e, sub=1, scale=(1, 0.6, 0.6))      # collo cangiante
    cyl((0, -0.33, 0.42), 0.03, 0.08, "#f39c12", e, seg=4, rot=(math.pi / 2, 0, 0), r2=0.0)
    for s in (-1, 1):
        ico((s * 0.06, -0.3, 0.46), 0.022, "#111111", e, sub=1)
        cyl((s * 0.06, 0, 0.05), 0.015, 0.1, "#e17055", e, seg=4)
        box((s * 0.17, 0.05, 0.25), (0.06, 0.3, 0.14), "#7f8c8d", e, rot=(0.2, 0, 0))
    d = drill((0, -0.5, 0.42), e, s=0.35, spin_rng=f_spin)
    return e

def mountain(loc, r, h, col="#6c7a89", snow=True):
    e = empty(loc, name="mtn")
    cyl((0, 0, h / 2), r, h, col, e, seg=7, r2=0.0)
    if snow: cyl((0, 0, h * 0.82), r * 0.36, h * 0.36, "#ffffff", e, seg=7, r2=0.0)
    return e

def pine(loc, s=1.0):
    e = empty(loc, name="pine"); e.scale = (s, s, s)
    cyl((0, 0, 0.3), 0.1, 0.6, "#6e4424", e, seg=6)
    for k in range(3): cyl((0, 0, 0.9 + k * 0.5), 0.7 - k * 0.18, 0.9, "#1e8449", e, seg=7, r2=0.0)
    return e

def mountains_bg(y=40):
    for (x, r, h) in [(-30, 14, 22), (-10, 12, 26), (10, 15, 24), (32, 12, 20), (0, 9, 16)]:
        mountain((x, y + abs(x) * 0.2, 0), r, h)

def cabin(loc, s=1.0, rotz=0.0):
    e = empty(loc, rot=(0, 0, rotz), name="cabin"); e.scale = (s, s, s)
    for k in range(6):
        cyl((0, 0, 0.2 + k * 0.38), 0.2, 3.2, "#a0522d" if k % 2 else "#8b4513", e, seg=8, rot=(0, math.pi / 2, 0))
    box((0, 0, 1.15), (3.0, 2.6, 2.3), "#8b4513", e)
    for sd in (-1, 1):
        box((0, sd * 0.75, 2.75), (3.5, 1.85, 0.16), "#5d4037", e, rot=(sd * 0.62, 0, 0))
    box((0, -1.32, 0.8), (0.8, 0.06, 1.6), "#5d4037", e)
    box((0.95, -1.32, 1.4), (0.6, 0.06, 0.55), "#ffe08a", e, emit=0.6)
    box((-1.0, 0.4, 3.3), (0.35, 0.35, 0.9), "#7f8c8d", e)
    EXTRA["ridge"] = 3.32 * s
    return e

def woodpecker(loc, rotz=0.0, f0=1, f1=48):
    e = empty(loc, rot=(0, 0, rotz), name="wp")
    ico((0, 0, 0.25), 0.18, "#2d3436", e, sub=1, scale=(0.9, 0.9, 1.4))
    ico((0, 0.05, 0.25), 0.15, "#ffffff", e, sub=1, scale=(0.9, 0.6, 1.2))
    h = empty((0, 0, 0.5), e, name="wph")
    ico((0, 0, 0), 0.13, "#2d3436", h, sub=1)
    ico((0, 0.02, 0.08), 0.1, "#e74c3c", h, sub=1)
    cyl((0, -0.2, 0), 0.03, 0.18, "#f1c40f", h, seg=4, rot=(math.pi / 2, 0, 0), r2=0.0)
    for s in (-1, 1): ico((s * 0.07, -0.1, 0.03), 0.025, "#ffffff", h, sub=1)
    box((0, 0.2, 0.05), (0.12, 0.25, 0.04), "#2d3436", e, rot=(-0.5, 0, 0))
    f = f0
    while f < f1:
        key(h, "rotation_euler", f, (0, 0, 0)); key(h, "rotation_euler", f + 2, (0.7, 0, 0)); f += 4
    return e

def slingshot(parent, s=1.0):
    e = empty((0, -0.06, -0.62), parent, rot=(math.pi / 2, 0, 0), name="sling"); e.scale = (s, s, s)
    cyl((0, 0, -0.1), 0.03, 0.25, "#8e5a2b", e, seg=6)
    for sd in (-1, 1): rod((0, 0, 0.02), (sd * 0.1, 0, 0.2), 0.025, "#8e5a2b", e)
    return e

def sea(col="#1e90ff", emit=0.15):
    box((0, 0, -0.1), (600, 600, 0.2), col, emit=emit)
    rnd = random.Random(2)
    for _ in range(60):
        box((rnd.uniform(-30, 30), rnd.uniform(-5, 60), 0.01), (rnd.uniform(0.6, 1.6), 0.08, 0.02), "#bfe6ff", emit=0.4)

def door_raft(loc, parent=None, rotz=0.0):
    e = empty(loc, parent, rot=(0, 0, rotz), name="door")
    box((0, 0, 0.05), (0.95, 2.1, 0.1), "#8e5a2b", e, bevel=0.02)
    for y in (-0.5, 0.45): box((0, y, 0.11), (0.7, 0.8, 0.02), "#a0522d", e)
    ico((0.35, 0.1, 0.13), 0.05, "#f1c40f", e, sub=1)
    return e

def palm(loc, s=1.0, lean=0.2):
    e = empty(loc, rot=(0, lean, 0), name="palm"); e.scale = (s, s, s)
    for k in range(6): cyl((0, 0, 0.3 + k * 0.5), 0.14 - 0.01 * k, 0.5, "#a0785a" if k % 2 else "#8b6b4a", e, seg=6)
    for k in range(6):
        a = k / 6 * 2 * math.pi
        box((0.75 * math.cos(a), 0.75 * math.sin(a), 3.05), (1.5, 0.35, 0.05), "#27ae60", e, rot=(0, 0.45, a))
    for k in range(3): ico((0.12 * math.cos(k * 2), 0.12 * math.sin(k * 2), 2.85), 0.11, "#6e4424", e, sub=1)
    return e

def island(loc, r=4.0, palms=True):
    e = empty(loc, name="isl")
    ico((0, 0, -0.5), r, "#f6d7a7", e, sub=2, scale=(1, 0.8, 0.18))
    if palms:
        palm((loc[0] + 0.8, loc[1] + 0.8, 0.25), 1.0, 0.25)
        palm((loc[0] - 1.2, loc[1] + 1.4, 0.2), 0.9, -0.2)
    return e

def hut(loc, s=1.0):
    e = empty(loc, name="hut"); e.scale = (s, s, s)
    for x in (-0.9, 0.9):
        for y in (-0.7, 0.7): cyl((x, y, 0.8), 0.07, 1.6, "#8b6b4a", e, seg=6)
    box((0, 0.7, 0.8), (1.9, 0.08, 1.5), "#c8a165", e)
    cyl((0, 0, 1.95), 1.6, 0.9, "#e1b866", e, seg=8, r2=0.1)
    return e

def cruise_ship(loc, s=1.0):
    e = empty(loc, name="ship"); e.scale = (s, s, s)
    box((0, 0, 1.0), (12, 2.6, 2.0), "#ffffff", e, bevel=0.3)
    box((0, 0, 0.3), (12.2, 2.7, 0.6), "#1f3a93", e, bevel=0.2)
    for k in range(4):
        box((-0.5, 0, 2.3 + k * 0.7), (9 - k * 1.6, 2.2, 0.6), "#f5f6fa", e, bevel=0.05)
        for c in range(int((9 - k * 1.6) / 0.7)):
            box((-0.5 - (9 - k * 1.6) / 2 + 0.35 + c * 0.7, -1.12, 2.3 + k * 0.7), (0.4, 0.02, 0.25), "#5dade2", e, emit=0.5)
    cyl((-0.5, 0, 5.4), 0.5, 1.4, "#e74c3c", e, seg=10)
    return e

def crane(loc, h=8, s=1.0, rotz=0.0):
    e = empty(loc, rot=(0, 0, rotz), name="crane"); e.scale = (s, s, s)
    box((0, 0, h / 2), (0.5, 0.5, h), "#f1c40f", e)
    box((1.5, 0, h + 0.2), (6, 0.4, 0.4), "#f1c40f", e)
    box((-1.4, 0, h - 0.1), (0.9, 0.8, 0.8), "#7f8c8d", e)
    rod((3.5, 0, h), (3.5, 0, h - 3), 0.02, "#2d3436", e)
    box((3.5, 0, h - 3.2), (0.8, 0.8, 0.4), "#7f8c8d", e)
    return e

def swim(g, f0, f1, period=12):
    g.root.rotation_euler = (-1.35, 0, 0)
    f = f0; k = 0
    while f <= f1:
        s = 1 if k % 2 else -1
        pose_arm(g, 0, f, rx=2.6 if s > 0 else 0.2, ry=0.3); pose_arm(g, 1, f, rx=0.2 if s > 0 else 2.6, ry=-0.3)
        f += period // 2; k += 1
    wobble(g.root, "location", 2, f0, f1, 0.06, period, base=g.root.location.z)

def splash(center, f0, f1, n=14, seed=4, r=1.2):
    sparks(center, f0, f1, n=n, seed=seed, r=r, cols=("#ffffff", "#bfe6ff", "#74b9ff"), size=0.08)

# ------------------------------------------------------------------ righe

# ------------------------------------------------------------------ tempi delle parole (dalla voce)
_TLJ = {o["i"]: o for o in json.load(open(f"{BASE}/timeline.json"))["shots"]}
CUR = [0]
def W(prefix, k=0, end=False):
    """fotogramma (1-based, relativo allo shot corrente) della k-esima parola che inizia con prefix"""
    ws = [w for w in _TLJ[CUR[0]]["words"] if w[0].lower().startswith(prefix.lower())]
    w = ws[min(k, len(ws) - 1)]
    return int(round((w[2] if end else w[1]) * FPS)) + 1
FPS = 24

# ------------------------------------------------------------------ personaggi di Natale
def NONNA(loc=(0, 0, 0), rotz=0.0, expr="happy"):
    g = VECCHIA(loc, rotz, expr)
    box((0, -0.17, 0.95), (0.5, 0.04, 0.85), "#ffffff", g.body, bevel=0.02)          # grembiule
    box((0, -0.2, 1.05), (0.18, 0.02, 0.14), "#e74c3c", g.body)                          # taschino
    return g

def ZIO(loc=(0, 0, 0), rotz=0.0, expr="smug"):
    g = guy(loc, rotz, shirt="#7d3c98", pants="#34495e", hairstyle="bald", beard="#5d4037", expr=expr, skin="#f0b98d", headr=0.4)
    ico((0, -0.1, 1.05), 0.3, "#7d3c98", g.body, sub=2, scale=(1, 0.8, 0.9))
    for k in range(3): box((-0.18 + k * 0.18, -0.17, 1.3), (0.1, 0.02, 0.1), "#ffffff", g.body)   # renne sul maglione
    return g

def ZIA(loc=(0, 0, 0), rotz=0.0, expr="smug"):
    g = guy(loc, rotz, shirt="#e84393", pants="#2d3436", hair="#c0392b", hairstyle="bob", glasses=True, expr=expr)
    for s in (-1, 1): ico((s * 0.4, -0.02, -0.12), 0.05, "#f1c40f", g.head, sub=1, emit=0.5)   # orecchini
    return g

def SANTA(loc=(0, 0, 0), rotz=0.0, expr="neutral"):
    g = guy(loc, rotz, shirt="#d62828", pants="#d62828", hairstyle="bald", expr=expr, skin="#ffd6b0", headr=0.4)
    ico((0, -0.08, 1.0), 0.34, "#d62828", g.body, sub=2, scale=(1, 0.85, 0.9))       # pancione
    box((0, -0.2, 0.92), (0.62, 0.06, 0.12), "#111111", g.body)                         # cintura
    box((0, -0.24, 0.92), (0.14, 0.03, 0.14), "#f1c40f", g.body, emit=0.3)
    ico((0, -0.3, -0.27), 0.26, "#ffffff", g.head, sub=2, scale=(1.1, 0.5, 0.9))       # barba
    box((0, -0.36, -0.06), (0.26, 0.06, 0.07), "#ffffff", g.head, bevel=0.02)          # baffi
    cyl((0, 0, 0.32), 0.4, 0.14, "#ffffff", g.head, seg=12)                             # cappello
    hat = cyl((0, 0.05, 0.62), 0.36, 0.55, "#d62828", g.head, seg=10, r2=0.05, rot=(0.25, 0, 0))
    ico((0, 0.2, 0.9), 0.1, "#ffffff", g.head, sub=1)
    return g

def ELF(loc=(0, 0, 0), rotz=0.0, expr="happy", col="#27ae60", s=0.6):
    g = guy(loc, rotz, shirt=col, pants="#c0392b", hairstyle="bald", expr=expr, scale=s)
    cyl((0, 0, 0.5), 0.38, 0.75, col, g.head, seg=10, r2=0.02, rot=(0.2, 0, 0))
    ico((0, 0.17, 0.88), 0.07, "#f1c40f", g.head, sub=1)
    for sd in (-1, 1): cyl((sd * 0.42, 0, 0.08), 0.08, 0.3, SKIN, g.head, seg=4, r2=0.0, rot=(0, sd * 1.2, 0))
    return g

def NONNA_ELFO(loc=(0, 0, 0), rotz=0.0, expr="happy"):
    g = NONNA(loc, rotz, expr); g.root.scale = (0.6,) * 3
    cyl((0, 0.02, 0.62), 0.34, 0.6, "#27ae60", g.head, seg=10, r2=0.02, rot=(0.2, 0, 0))
    for sd in (-1, 1): cyl((sd * 0.38, 0, 0.0), 0.07, 0.28, SKIN, g.head, seg=4, r2=0.0, rot=(0, sd * 1.2, 0))
    return g

def sit_at_table(g, arms=True, f=1):
    sit(g, 0.5)
    if arms:
        pose_arm(g, 0, f, rx=1.1, rz=0.25); pose_arm(g, 1, f, rx=1.1, rz=-0.25)

# ------------------------------------------------------------------ oggetti di Natale
def plate(loc, parent=None, s=1.0):
    e = empty(loc, parent, name="plate"); e.scale = (s, s, s)
    cyl((0, 0, 0), 0.3, 0.035, "#ffffff", e, seg=16)
    cyl((0, 0, 0.02), 0.2, 0.02, "#ecf0f1", e, seg=16)
    return e

def food_pile(loc, parent=None, col="#f5b041", sauce="#c0392b", seed=1):
    """montagna di pasta: scala 1 = porzione normale"""
    e = empty(loc, parent, name="pile")
    rnd = random.Random(seed)
    ico((0, 0, 0.05), 0.2, col, e, sub=2, scale=(1, 1, 0.6))
    for k in range(9):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.02, 0.14)
        cyl((r * math.cos(a), r * math.sin(a), 0.1 + rnd.uniform(0, 0.06)), 0.018, 0.22, col, e, seg=5,
            rot=(rnd.uniform(0, 3), rnd.uniform(0, 3), 0))
    for k in range(5):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, 0.12)
        ico((r * math.cos(a), r * math.sin(a), 0.13), 0.045, sauce, e, sub=1, scale=(1, 1, 0.5))
    ico((0, 0, 0.17), 0.04, "#27ae60", e, sub=1, scale=(1.4, 0.6, 0.3))    # basilico
    return e

def chicken(loc, parent=None, s=1.0, rot=(0, 0, 0)):
    e = empty(loc, parent, rot=rot, name="chicken"); e.scale = (s, s, s)
    cyl((0, 0, 0), 0.45, 0.05, "#bdc3c7", e, seg=14)                            # vassoio
    ico((0, 0, 0.18), 0.25, "#b9651b", e, sub=2, scale=(1.25, 1, 0.75))
    for sd in (-1, 1):
        ico((sd * 0.2, -0.16, 0.22), 0.1, "#a0522d", e, sub=1, scale=(1, 1.4, 1))
        cyl((sd * 0.25, -0.3, 0.27), 0.025, 0.12, "#ffffff", e, seg=5, rot=(1.2, 0, 0))
    for k in range(4): ico((-0.3 + k * 0.2, 0.3, 0.05), 0.07, "#27ae60", e, sub=1)
    return e

def lasagna(loc, parent=None, s=1.0):
    e = empty(loc, parent, name="lasagna"); e.scale = (s, s, s)
    box((0, 0, 0.12), (1.0, 0.7, 0.24), "#95a5a6", e, bevel=0.03)
    for k, c in enumerate(["#f5cba7", "#e67e22", "#f5cba7", "#c0392b"]):
        box((0, 0, 0.12 + k * 0.06), (0.9, 0.6, 0.06), c, e)
    box((0, 0, 0.36), (0.9, 0.6, 0.04), "#d35400", e, bevel=0.01)
    smoke((0, 0, 0.45), 1, 400, n=4, parent=e, s=0.5)
    return e

def cookie(loc, parent=None, s=1.0, rot=(0, 0, 0)):
    e = empty(loc, parent, rot=rot, name="cookie"); e.scale = (s, s, s)
    cyl((0, 0, 0), 0.12, 0.03, "#d4a373", e, seg=10, rot=(math.pi / 2, 0, 0))
    for (x, z) in [(-0.05, 0.03), (0.04, 0.05), (0.02, -0.05), (-0.04, -0.04)]:
        ico((x, -0.02, z), 0.018, "#4e342e", e, sub=1)
    return e

def vase(loc, s=1.0):
    e = empty(loc, name="vase"); e.scale = (s, s, s)
    cyl((0, 0, 0.35), 0.24, 0.7, "#2e86de", e, seg=10, r2=0.17)
    cyl((0, 0, 0.75), 0.14, 0.14, "#2e86de", e, seg=10, r2=0.2)
    for k in range(3): ico((0, 0, 0.3 + k * 0.18), 0.245, "#f1c40f", e, sub=1, scale=(1, 1, 0.08))
    return e

def table(loc=(0, 1.0, 0), w=3.6, d=1.3, h=0.78, cloth="#c0392b"):
    e = empty(loc, name="table")
    box((0, 0, h - 0.04), (w, d, 0.08), "#8e5a2b", e)
    box((0, 0, h + 0.005), (w + 0.1, d + 0.1, 0.02), cloth, e)
    box((0, -d / 2 - 0.05, h - 0.15), (w + 0.1, 0.02, 0.3), cloth, e)
    box((0, 0, h + 0.017), (w * 0.6, d * 0.4, 0.01), "#ffffff", e)                   # runner bianco
    for sx in (-1, 1):
        for sy in (-1, 1): box((sx * (w / 2 - 0.15), sy * (d / 2 - 0.15), (h - 0.08) / 2), (0.1, 0.1, h - 0.08), "#6e4424", e)
    return e

def chair(loc, rotz=0.0, col="#6e4424"):
    e = empty(loc, rot=(0, 0, rotz), name="chair")
    box((0, 0, 0.46), (0.55, 0.55, 0.07), col, e)
    box((0, 0.26, 0.95), (0.55, 0.06, 0.95), col, e)
    for sx in (-1, 1):
        for sy in (-1, 1): box((sx * 0.22, sy * 0.22, 0.22), (0.06, 0.06, 0.44), col, e)
    return e

def xmas_tree(loc, s=1.0, seed=2):
    e = empty(loc, name="xtree"); e.scale = (s, s, s)
    cyl((0, 0, 0.25), 0.25, 0.5, "#c0392b", e, seg=8)
    for k in range(4): cyl((0, 0, 0.8 + k * 0.55), 1.0 - k * 0.22, 0.95, "#1e8449", e, seg=8, r2=0.0)
    rnd = random.Random(seed)
    for k in range(22):
        h = rnd.uniform(0.6, 2.6); rr = (1.0 - (h - 0.4) * 0.33) * 0.92; a = rnd.uniform(0, 6.28)
        ico((rr * math.cos(a), rr * math.sin(a), h), 0.07, rnd.choice(["#e74c3c", "#f1c40f", "#3498db", "#ffffff", "#e84393"]), e, sub=1, emit=2.5)
    ico((0, 0, 2.95), 0.18, "#f1c40f", e, sub=1, emit=4, scale=(1, 0.5, 1))
    for k in range(3): box((0.5 - k * 0.5, -0.6, 0.15), (0.35, 0.35, 0.3), ["#3498db", "#e84393", "#f39c12"][k], e, bevel=0.02)
    return e

def dining(wall="#b03a2e", cal=None, nonna=True, zii=True, p_expr="happy"):
    """sala da pranzo: tavola a y=1, tu seduto dietro (y=2.05), nonna in piedi a sinistra"""
    living_room(wall=wall, floor_a="#f6e7c8", floor_b="#d7b98a")
    for k in range(9):   # festone di luci sulla parete
        ico((-3.6 + k * 0.9, 2.95, 4.1 - 0.25 * math.sin(k * 0.9)), 0.07, ["#f1c40f", "#e74c3c", "#3498db"][k % 3], sub=1, emit=4)
    xmas_tree((-3.3, 2.2, 0), s=1.0)
    table()
    chair((0, 2.35, 0)); chair((1.35, 2.35, 0)); chair((2.5, 2.35, 0)) if zii else None
    if cal:
        box((-1.2, 2.97, 2.7), (0.7, 0.04, 0.8), "#ffffff")
        box((-1.2, 2.95, 2.97), (0.7, 0.04, 0.22), "#e74c3c")
        text(cal, (-1.2, 2.93, 2.58), 0.26, "#2d3436")
    for x in (-1.3, 1.35, 2.5):
        plate((x, 0.85, 0.8))
    for x in (-0.6, 0.6, 1.9): cyl((x, 0.7, 0.92), 0.05, 0.28, "#ecf0f1", seg=6, emit=0.2)   # bicchieri
    box((0.9, 0.95, 0.9), (0.1, 0.1, 0.25), "#1e8449")   # bottiglia
    cyl((0.9, 0.95, 1.1), 0.03, 0.15, "#1e8449", seg=6)
    out = {}
    g = P((0, 2.05, 0), expr=p_expr); sit_at_table(g); out["p"] = g
    out["plate"] = plate((0, 1.35, 0.8))
    if nonna: out["nonna"] = NONNA((-1.0, 1.85, 0), rotz=0.75, expr="happy")
    if zii:
        z = ZIO((1.35, 2.05, 0), rotz=-0.25, expr="smug"); sit_at_table(z); out["zio"] = z
        a = ZIA((2.5, 2.05, 0), rotz=-0.4, expr="smug"); sit_at_table(a); out["zia"] = a
    return out

def ladle(g, side=1, f=1):
    pose_arm(g, side, f, rx=1.3, rz=-0.4 if side == 1 else 0.4)
    e = empty((0, -0.05, -0.6), g.arms[side], name="ladle")
    cyl((0, 0, -0.2), 0.025, 0.45, "#bdc3c7", e, seg=6)
    ico((0, -0.05, -0.45), 0.1, "#bdc3c7", e, sub=1, scale=(1, 1, 0.6))
    return e

def ladle_scoops(g, side, f0, f1, period=10):
    f = f0
    while f + period <= f1:
        pose_arm(g, side, f, rx=1.6, rz=-0.3); pose_arm(g, side, f + period // 2, rx=1.0, rz=-0.5); f += period

def snowfall(center=(0, 0, 0), w=14, d=10, h=7, n=140, f0=1, f1=300, seed=5, s=0.05):
    rnd = random.Random(seed)
    for i in range(n):
        x = center[0] + rnd.uniform(-w / 2, w / 2); y = center[1] + rnd.uniform(-d / 2, d / 2)
        z0 = center[2] + rnd.uniform(0, h); per = rnd.uniform(90, 140)
        o = ico((x, y, z0), s * rnd.uniform(0.7, 1.3), "#ffffff", sub=1, emit=0.8)
        # caduta lineare continua (si ripete grazie alla modulazione)
        fr = f0 - 1
        keys(o, "location", [(fr, (x, y, z0)), (fr + per, (x + rnd.uniform(-0.6, 0.6), y, z0 - h))], 'LINEAR')
        for fc in _fcurves(o.animation_data.action):
            fc.modifiers.new('CYCLES')

def snow_ground(col="#f4f9ff"):
    box((0, 0, -0.1), (300, 300, 0.2), col)

def house_front(loc=(0, 4, 0), lit=True, s=1.0):
    e = empty(loc, name="house"); e.scale = (s, s, s)
    box((0, 0, 2.5), (8, 3, 5), "#e59866", e)
    for sd in (-1, 1): box((0, sd * 0.85, 5.6), (8.6, 2.1, 0.2), "#7b241c", e, rot=(sd * 0.75, 0, 0))
    for sd in (-1, 1): box((0, sd * 0.8, 5.75), (8.6, 1.9, 0.08), "#ffffff", e, rot=(sd * 0.75, 0, 0))   # neve sul tetto
    for x in (-2.5, 2.5):
        box((x, -1.52, 2.4), (1.6, 0.06, 1.3), "#ffd66b" if lit else "#2c3e50", e, emit=2.0 if lit else 0)
        box((x, -1.55, 1.7), (1.9, 0.12, 0.12), "#ffffff", e)
    box((0, -1.52, 1.1), (1.0, 0.06, 2.2), "#6e4424", e)
    ico((0, -1.6, 1.55), 0.35, "#1e8449", e, sub=1, scale=(1, 0.3, 1))           # ghirlanda
    for k in range(10): ico((-3.8 + k * 0.85, -1.6, 4.95), 0.08, ["#f1c40f", "#e74c3c", "#3498db"][k % 3], e, sub=1, emit=4)
    return e

def reindeer(loc, parent=None, rotz=0.0, nose=False):
    e = empty(loc, parent, rot=(0, 0, rotz), name="deer")
    box((0, 0, 0.9), (0.38, 1.0, 0.42), "#8d5524", e, bevel=0.06)
    legs = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            l = empty((sx * 0.13, sy * 0.38, 0.75), e, name="dleg")
            box((0, 0, -0.35), (0.1, 0.1, 0.7), "#6d3f19", l); legs.append(l)
    nk = empty((0, -0.45, 1.05), e, name="dneck")
    box((0, -0.05, 0.2), (0.18, 0.18, 0.5), "#8d5524", nk, rot=(-0.4, 0, 0))
    hd = empty((0, -0.2, 0.5), nk, name="dhead")
    box((0, -0.12, 0), (0.22, 0.4, 0.22), "#8d5524", hd, bevel=0.04)
    ico((0, -0.35, 0), 0.07, "#e74c3c" if nose else "#3d2b1f", hd, sub=1, emit=3 if nose else 0)
    for sd in (-1, 1):
        ico((sd * 0.08, -0.2, 0.07), 0.035, "#111111", hd, sub=1)
        a = empty((sd * 0.08, 0, 0.12), hd, rot=(0, sd * 0.4, 0))
        cyl((0, 0, 0.2), 0.025, 0.4, "#c8a165", a, seg=5)
        cyl((sd * 0.08, 0, 0.3), 0.02, 0.2, "#c8a165", a, seg=5, rot=(0, sd * 0.9, 0))
    e["legs"] = len(legs)
    EXTRA[e.name] = (legs, hd)
    return e

def gallop(deer, f0, f1, period=8, amp=0.6):
    legs, hd = EXTRA[deer.name]
    f = f0; k = 0
    while f <= f1:
        s = 1 if k % 2 else -1
        for j, l in enumerate(legs):
            key(l, "rotation_euler", f, (s * amp * (1 if j % 2 else -1), 0, 0))
        f += period // 2; k += 1

def sleigh(loc=(0, 0, 0), rotz=0.0, deer=2, deer_rot=0.0):
    """slitta: davanti verso -Y; renne davanti. Ritorna (empty slitta, lista renne)"""
    e = empty(loc, rot=(0, 0, rotz), name="sleigh")
    box((0, 0.1, 0.55), (1.5, 2.0, 0.6), "#c0392b", e, bevel=0.08)
    box((0, 0.9, 1.0), (1.5, 0.4, 0.9), "#c0392b", e, bevel=0.08)
    box((0, -0.85, 0.85), (1.5, 0.3, 0.3), "#c0392b", e, bevel=0.1, rot=(0.6, 0, 0))
    for sd in (-1, 1):
        box((sd * 0.62, 0.1, 0.05), (0.08, 2.4, 0.08), "#f1c40f", e, emit=0.3)
        cyl((sd * 0.62, -1.2, 0.25), 0.2, 0.08, "#f1c40f", e, seg=10, rot=(0, math.pi / 2, 0), emit=0.3)
        box((sd * 0.76, 0.1, 0.6), (0.03, 1.9, 0.1), "#f1c40f", e, emit=0.3)
    box((0, 0.6, 0.9), (1.3, 0.7, 0.12), "#7b241c", e)                     # sedile
    sack = ico((0.0, 1.2, 1.55), 0.45, "#a0522d", e, sub=1, scale=(1, 0.9, 1.1))
    dl = []
    for k in range(deer):
        r = reindeer(((k % 2 - 0.5) * 0.8 if deer > 1 else 0, -2.3 - (k // 2) * 1.5, 0), e, nose=(k == 0))
        dl.append(r)
    for r in dl:
        rod((0, -1.0, 0.7), (r.location.x, r.location.y + 0.5, 0.95), 0.015, "#3d2b1f", e)
    return e, dl

def bubble(loc, txt, col="#2d3436", f0=1, s=1.0, size=0.42, w=None):
    e = empty(loc, name="bubble")
    ww = w or max(1.2, 0.28 * len(txt) * size / 0.42 + 0.5)
    box((0, 0, 0), (ww, 0.08, size * 2.0), "#ffffff", e, bevel=0.12, emit=0.3)
    box((-ww * 0.25, 0, -size * 1.05), (0.25, 0.08, 0.35), "#ffffff", e, rot=(0, 0.6, 0), emit=0.3)
    text(txt, (0, -0.06, -size * 0.35), size, col, e)
    keys(e, "scale", [(0, (0.001,) * 3), (f0 - 1, (0.001,) * 3), (f0 + 4, (s * 1.15,) * 3), (f0 + 7, (s,) * 3)])
    return e

def sweat(g, f0, f1, n=4, seed=1):
    rnd = random.Random(seed)
    for k in range(n):
        x = rnd.choice([-1, 1]) * rnd.uniform(0.25, 0.33); z = rnd.uniform(0.0, 0.25)
        o = ico((x, -0.3, z), 0.045, "#7fe8ff", g.head, sub=1, scale=(1, 1, 1.5), emit=0.6)
        st = f0 + k * 5
        keys(o, "location", [(st, (x, -0.3, z)), (st + 12, (x * 1.3, -0.32, z - 0.4))], 'LINEAR')
        keys(o, "scale", [(0, (0.001,) * 3), (st - 1, (0.001,) * 3), (st, (1, 1, 1)), (st + 12, (0.001,) * 3)])

def moon(loc, r=3):
    ico(loc, r, "#fdf6c3", sub=2, emit=2.5)

def night_town(y=30, seed=3):
    rnd = random.Random(seed)
    for k in range(14):
        x = -40 + k * 6 + rnd.uniform(-1, 1); h = rnd.uniform(3, 7)
        night_block(x, y + rnd.uniform(-3, 3), rnd.uniform(3, 5), 3, h, col=rnd.choice(["#34495e", "#2c3e50", "#3d3d6b"]), seed=k)
        box((x, y, h + 0.15), (4.5, 3.2, 0.3), "#ffffff")

def aurora(y=40):
    for k in range(7):
        box((-30 + k * 10, y + k % 2 * 3, 18 + 3 * math.sin(k)), (9, 0.2, 9), ["#2ecc71", "#1abc9c", "#a3e4d7"][k % 3], emit=2.5,
            rot=(0, 0.2 * math.sin(k * 1.3), 0))

def igloo(loc, s=1.0):
    e = empty(loc, name="igloo"); e.scale = (s, s, s)
    ico((0, 0, 0), 1.6, "#eaf2f8", e, sub=2, scale=(1, 1, 0.8))
    box((0, -1.4, 0.45), (0.9, 0.8, 0.9), "#eaf2f8", e)
    box((0, -1.82, 0.4), (0.6, 0.05, 0.7), "#2c3e50", e)
    return e

def pole_sign(loc, txt="POLO NORD"):
    e = empty(loc, name="pole")
    for k in range(8): cyl((0, 0, 0.2 + k * 0.4), 0.15, 0.4, "#e74c3c" if k % 2 else "#ffffff", e, seg=10)
    ico((0, 0, 3.4), 0.25, "#f1c40f", e, sub=1, emit=1)
    box((0.9, 0, 2.6), (1.7, 0.08, 0.55), "#8e5a2b", e)
    text(txt, (0.9, -0.06, 2.48), 0.3, "#ffffff", e)
    return e

def elf_room():
    for i in range(-6, 7):
        for j in range(-4, 5):
            box((i, j - 0.5, -0.05), (1, 1, 0.1), "#a0522d" if (i + j) % 2 else "#8b4513")
    box((0, 3.1, 2.5), (14, 0.2, 5), "#5d4037")
    box((-4.6, 0, 2.5), (0.2, 10, 5), "#6d4c41")
    for k in range(9): ico((-3.6 + k * 0.9, 2.95, 3.6), 0.07, ["#f1c40f", "#e74c3c", "#2ecc71"][k % 3], sub=1, emit=4)
    window_frame((2.2, 2.98, 2.3), 1.4, 1.2, sky="#1b2a5a")
    xmas_tree((-3.0, 2.2, 0), s=0.8, seed=5)

def stock_roof_hole(loc, f0, f1):
    debris((loc[0], loc[1], loc[2]), f0, f1, n=18, col="#7b241c", fall=4.5)
    debris((loc[0], loc[1], loc[2]), f0, f1, n=10, seed=9, col="#ffffff", fall=4.5)

# ------------------------------------------------------------------ righe
# ------------------------------------------------------------------ maglione della zia: oggetti
SW_RED = "#c0392b"
def _sw_deco(par, zc, fy, s=1.0, col=SW_RED):
    """decorazioni del maglione (fasce, renna, naso) sulla faccia frontale a y=fy; ritorna il naso acceso"""
    for z in (zc + 0.25 * s, zc - 0.3 * s):
        box((0, fy - 0.003, z), (0.6 * s, 0.02, 0.06 * s), "#ffffff", par)
        for k in range(-2, 3): box((k * 0.11 * s, fy - 0.008, z + 0.055 * s), (0.05 * s, 0.015, 0.05 * s), "#27ae60", par, rot=(0, 0.785, 0))
    box((0, fy - 0.006, zc), (0.2 * s, 0.02, 0.22 * s), "#8d5524", par, bevel=0.01)
    for sd in (-1, 1):
        ico((sd * 0.05 * s, fy - 0.02, zc + 0.04 * s), 0.022 * s, "#111111", par, sub=1)
        box((sd * 0.09 * s, fy - 0.006, zc + 0.17 * s), (0.04 * s, 0.015, 0.16 * s), "#f5deb3", par, rot=(0, sd * 0.5, 0))
        box((sd * 0.15 * s, fy - 0.006, zc + 0.2 * s), (0.1 * s, 0.015, 0.035 * s), "#f5deb3", par)
    ico((0, fy - 0.025, zc - 0.07 * s), 0.05 * s, "#7b241c", par, sub=1)
    nose = ico((0, fy - 0.035, zc - 0.07 * s), 0.058 * s, "#ff1a1a", par, sub=1, emit=8)
    nose.scale = (0.001,) * 3
    return nose

def sweater(g, col=SW_RED):
    """maglione addosso: ritorna (oggetto busto, naso acceso)"""
    t = box((0, 0, 1.13), (0.62, 0.37, 0.76), col, g.body, bevel=0.05)
    for a in g.arms: box((0, 0, -0.25), (0.2, 0.23, 0.52), col, a, bevel=0.03)
    box((0, 0, 1.5), (0.3, 0.3, 0.08), col, g.body)
    return t, _sw_deco(g.body, 1.13, -0.19, 1.0, col)

def sweater_flat(loc, parent=None, s=1.0, rot=(0, 0, 0)):
    """maglione da solo (tenuto in mano o in volo): ritorna (empty, naso)"""
    e = empty(loc, parent, rot=rot, name="sw")
    box((0, 0, 0), (0.62 * s, 0.1, 0.76 * s), SW_RED, e, bevel=0.03)
    for sd in (-1, 1): box((sd * 0.48 * s, 0, 0.22 * s), (0.4 * s, 0.1, 0.2 * s), SW_RED, e, rot=(0, sd * -0.5, 0))
    return e, _sw_deco(e, 0.0, -0.05, s)

def nose_on(n, f, light=None, energy=60):
    keys(n, "scale", [(f - 1, (0.001,) * 3), (f, (1, 1, 1))], 'CONSTANT')
    if light: key_energy(light, [(0, 0), (f, energy)])

def nose_blink(n, f0, f1, period=8, grow=1.0, light=None, e0=40, e1=40):
    f = f0; k = 0; per = period
    while f <= f1:
        u = (f - f0) / max(1, f1 - f0); sc = 1 + (grow - 1) * u
        on = k % 2 == 0
        key(n, "scale", int(f), ((sc,) * 3) if on else ((0.001,) * 3), 'CONSTANT')
        if light:
            light.data.energy = (e0 + (e1 - e0) * u) if on else 0.0; light.data.keyframe_insert("energy", frame=int(f))
        f += max(2, per / 2); k += 1
    if light:
        for fc in _fcurves(light.data.animation_data.action):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

def nose_light(g, energy=0):
    l = point((0, -0.45, 1.06), energy=energy, color="#ff3030", radius=0.1); l.parent = g.body
    return l

def gift(loc, parent=None, s=1.0):
    e = empty(loc, parent, name="gift"); e.scale = (s,) * 3
    box((0, 0, 0), (0.6, 0.45, 0.4), "#2e86de", e, bevel=0.02)
    box((0, 0, 0), (0.1, 0.47, 0.42), "#f1c40f", e)
    lid = empty((0, 0, 0.2), e, name="lid")
    box((0, 0, 0.04), (0.66, 0.5, 0.1), "#2e86de", lid, bevel=0.02); box((0, 0, 0.04), (0.1, 0.52, 0.11), "#f1c40f", lid)
    for sd in (-1, 1): ico((sd * 0.09, 0, 0.14), 0.09, "#f1c40f", lid, sub=1, scale=(1.3, 0.6, 0.8))
    return e, lid

def music_note(loc, parent=None, s=1.0, col="#ffffff"):
    e = empty(loc, parent, name="note"); e.scale = (s,) * 3
    ico((0, 0, 0), 0.12, col, e, sub=1, scale=(1.3, 0.6, 1), emit=1.5)
    box((0.12, 0, 0.3), (0.04, 0.04, 0.6), col, e, emit=1.5)
    box((0.22, 0, 0.55), (0.2, 0.04, 0.08), col, e, rot=(0, -0.5, 0), emit=1.5)
    return e

def notes_burst(center, f0, f1, n=10, seed=2, r=2.5, cols=("#ffffff", "#f1c40f", "#7fe8ff", "#ff7aa8")):
    rnd = random.Random(seed)
    for k in range(n):
        st = f0 + rnd.randint(0, max(1, (f1 - f0) // 2))
        o = music_note(center, s=rnd.uniform(0.5, 0.9), col=rnd.choice(cols))
        a = rnd.uniform(-2.6, -0.5) if k % 2 else rnd.uniform(0.5, 2.6)
        p1 = (center[0] + r * math.sin(a), center[1] - abs(r * math.cos(a)) * 0.5, center[2] + rnd.uniform(0.3, 1.8))
        keys(o, "location", [(st, center), (min(f1, st + 24), p1)])
        keys(o, "scale", [(0, (0.001,) * 3), (st - 1, (0.001,) * 3), (st + 3, (o.scale[0],) * 3)])
        wobble(o, "rotation_euler", 1, st, f1, 0.4, 6 + k % 4, base=0)

def heart(loc, parent=None, s=1.0, col="#ff2d55"):
    e = empty(loc, parent, name="heart"); e.scale = (s,) * 3
    for sd in (-1, 1): ico((sd * 0.2, 0, 0.12), 0.26, col, e, sub=2, emit=2)
    box((0, 0, -0.12), (0.42, 0.25, 0.42), col, e, rot=(0, 0.785, 0), emit=2)
    return e

def dog(loc, rotz=0.0, col="#d4a373", sw=False, s=1.0):
    e = empty(loc, rot=(0, 0, rotz), name="dog"); e.scale = (s,) * 3
    box((0, 0, 0.5), (0.36, 0.8, 0.34), col, e, bevel=0.06)
    legs = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            l = empty((sx * 0.12, sy * 0.28, 0.4), e, name="dogleg")
            box((0, 0, -0.2), (0.1, 0.1, 0.4), col, l); legs.append(l)
    hd = empty((0, -0.45, 0.75), e, name="doghead")
    box((0, 0, 0), (0.3, 0.32, 0.3), col, hd, bevel=0.05)
    box((0, -0.22, -0.05), (0.18, 0.2, 0.14), col, hd, bevel=0.03)
    ico((0, -0.33, -0.02), 0.05, "#111111", hd, sub=1)
    jaw = empty((0, -0.12, -0.12), hd, name="jaw"); box((0, -0.1, 0), (0.16, 0.2, 0.05), "#8e3b2f", jaw)
    for sd in (-1, 1):
        ico((sd * 0.08, -0.16, 0.07), 0.03, "#111111", hd, sub=1)
        box((sd * 0.15, 0.02, 0.15), (0.06, 0.12, 0.18), "#7f5539", hd, rot=(0.3, sd * 0.4, 0))
    tail = empty((0, 0.4, 0.62), e, name="tail"); box((0, 0.1, 0.12), (0.06, 0.06, 0.3), col, tail, rot=(-0.6, 0, 0))
    nose = None
    if sw:
        box((0, 0, 0.53), (0.4, 0.66, 0.38), SW_RED, e, bevel=0.05)
        box((0, -0.0, 0.73), (0.41, 0.66, 0.05), "#ffffff", e)
        nose = ico((0.21, -0.1, 0.55), 0.05, "#ff1a1a", e, sub=1, emit=8)
    EXTRA[e.name] = (legs, hd, jaw, tail, nose)
    return e

def bark(d, f0, f1, period=6):
    legs, hd, jaw, tail, _ = EXTRA[d.name]
    f = f0; k = 0
    while f <= f1:
        key(jaw, "rotation_euler", f, (0.5 if k % 2 == 0 else 0, 0, 0), 'CONSTANT')
        key(hd, "rotation_euler", f, (0.15 if k % 2 == 0 else 0, 0, 0))
        f += period // 2; k += 1
    wobble(tail, "rotation_euler", 1, f0, f1, 0.6, 4, base=0)

def KID(loc, rotz=0.0, seed=1, expr="laugh"):
    rnd = random.Random(seed)
    g = guy(loc, rotz, shirt=rnd.choice(["#f1c40f", "#e67e22", "#9b59b6", "#1abc9c"]), pants="#34495e",
            hair=rnd.choice(["#111111", "#f1c27d", "#7f4f24"]), hairstyle=rnd.choice(["spiky", "bob"]), expr=expr, scale=0.62)
    cyl((0, 0, 0.42), 0.38, 0.3, rnd.choice(["#e74c3c", "#3498db"]), g.head, seg=10, r2=0.3)   # cuffia
    return g

def PILOTA(loc=(0, 0, 0), rotz=0.0, expr="smug"):
    g = guy(loc, rotz, shirt="#1b2a49", pants="#1b2a49", hairstyle="bald", beard="#4b3621", expr=expr, skin="#e8b48a")
    ico((0, 0.02, 0.3), 0.36, "#1b2a49", g.head, sub=1, scale=(1.05, 1.05, 0.5))
    box((0, -0.3, 0.3), (0.5, 0.25, 0.05), "#111111", g.head, rot=(-0.2, 0, 0))
    box((0, -0.36, 0.42), (0.14, 0.02, 0.08), "#f1c40f", g.head, emit=0.5)
    return g

def airplane(loc=(0, 0, 0), rotz=0.0, s=1.0):
    """aereo: muso verso -Y. Ritorna (empty, porta, luci)"""
    e = empty(loc, rot=(0, 0, rotz), name="plane"); e.scale = (s,) * 3
    cyl((0, 0, 1.6), 0.95, 9.0, "#f4f6f7", e, seg=14, rot=(math.pi / 2, 0, 0))
    ico((0, -4.5, 1.6), 0.95, "#f4f6f7", e, sub=2, scale=(1, 1.4, 1))
    cyl((0, 5.2, 1.9), 0.95, 2.2, "#f4f6f7", e, seg=14, rot=(math.pi / 2 + 0.2, 0, 0), r2=0.3)
    box((0, -5.0, 1.95), (1.0, 0.6, 0.35), "#1d3557", e, rot=(0.5, 0, 0))                # parabrezza
    box((0, 0.3, 1.35), (11.0, 1.8, 0.18), "#dfe6e9", e, rot=(0, 0, 0))                    # ali
    for sd in (-1, 1):
        cyl((sd * 2.6, -0.4, 0.95), 0.4, 1.4, "#b2bec3", e, seg=12, rot=(math.pi / 2, 0, 0))
        cyl((sd * 2.6, -1.1, 0.95), 0.3, 0.05, "#2d3436", e, seg=12, rot=(math.pi / 2, 0, 0))
        ico((sd * 5.5, 0.3, 1.45), 0.12, "#e74c3c" if sd < 0 else "#2ecc71", e, sub=1, emit=6)
    box((0, 5.6, 3.2), (0.15, 1.6, 2.2), "#e74c3c", e, rot=(-0.4, 0, 0))                    # deriva
    box((0, 5.8, 2.1), (4.0, 1.0, 0.12), "#dfe6e9", e)
    box((0, 0, 1.25), (1.95, 9.0, 0.12), "#e74c3c", e)                                       # fascia
    for k in range(9):
        for sd in (-1, 1): box((sd * 0.93, -3.0 + k * 0.8, 1.95), (0.05, 0.3, 0.25), "#1d3557", e)
    for (x, y) in ((0, -3.6), (-1.2, 0.8), (1.2, 0.8)):
        cyl((x, y, 0.28), 0.28, 0.2, "#2d3436", e, seg=10, rot=(0, math.pi / 2, 0)); box((x, y, 0.55), (0.08, 0.08, 0.6), "#b2bec3", e)
    door = empty((0.96, -3.0, 1.1), e, name="pdoor")
    box((0.03, 0.4, 0.55), (0.06, 0.8, 1.3), "#dfe6e9", door, bevel=0.02)
    box((0.0, -3.0 + 0.4, 1.65), (1.92, 0.78, 1.25), "#2d3436", e)                               # vano scuro dietro la porta
    beacon = ico((0, 1.5, 2.6), 0.1, "#ff3030", e, sub=1, emit=8)
    return e, door, beacon

def plane_stairs(loc, parent=None, n=6):
    e = empty(loc, parent, name="stairs")
    for k in range(n): box((0.25 + k * 0.28, 0, 1.05 - k * 0.18), (0.3, 0.9, 0.08), "#7f8c8d", e)
    return e

def fireplace(loc=(1.8, 2.75, 0)):
    e = empty(loc, name="fireplace")
    box((0, 0, 0.75), (2.0, 0.5, 1.5), "#a04030", e, bevel=0.02)
    box((0, -0.2, 0.55), (1.2, 0.2, 0.9), "#1c1c1c", e)
    box((0, -0.05, 1.55), (2.3, 0.7, 0.14), "#5d4037", e, bevel=0.02)
    box((0, 0.1, 2.9), (1.2, 0.35, 2.6), "#a04030", e)
    for k in range(3):
        st = empty((-0.7 + k * 0.7, -0.38, 1.4), e)
        box((0, 0, -0.18), (0.16, 0.06, 0.32), ["#e74c3c", "#27ae60", "#ffffff"][k], st); box((0.05, 0, -0.34), (0.26, 0.06, 0.12), ["#e74c3c", "#27ae60", "#ffffff"][k], st)
    for k in range(3): cyl((-0.3 + k * 0.3, -0.25, 0.18), 0.07, 0.8, "#6d4c41", e, seg=6, rot=(0, math.pi / 2, 0.3 * k))
    return e

def home(wall="#1f618d", tree=True):
    """soggiorno: parete di fondo y=3, camino a destra, finestra a sinistra"""
    for i in range(-6, 7):
        for j in range(-4, 5):
            box((i, j - 0.5, -0.05), (1, 1, 0.1), "#f6e7c8" if (i + j) % 2 else "#d7b98a")
    box((0, 3.1, 2.5), (14, 0.2, 5), wall); box((-4.6, 0, 2.5), (0.2, 10, 5), wall)
    box((0, 2.98, 0.08), (14, 0.06, 0.16), "#ffffff")
    window_frame((-1.6, 2.98, 2.4), 1.6, 1.4, sky="#1b2a5a")
    for k in range(10): ico((-4.2 + k * 0.9, 2.95, 4.1 - 0.25 * math.sin(k * 0.9)), 0.07, ["#f1c40f", "#e74c3c", "#3498db"][k % 3], sub=1, emit=4)
    if tree: xmas_tree((-3.5, 2.2, 0), s=1.0)
    fireplace((2.0, 2.75, 0))
    couch((0.2, 2.2, 0), color="#7d5a50")

def street_snow(dusk=True):
    if dusk:
        reset(sky="#3d4a8f", sky_strength=0.8, amb="#9aa5e0"); sun(energy=1.6, color="#ffc9a8", rot=(1.2, 0.1, 0.6))
    snow_ground()
    box((0, 0, 0.01), (6, 300, 0.04), "#7f8c8d")
    for y in range(-40, 120, 6): box((0, y, 0.035), (0.18, 2.5, 0.02), "#ffffff")
    for k, y in enumerate(range(-6, 60, 11)):
        house_front((-8.5, y, 0), lit=True, s=0.8).rotation_euler = (0, 0, -math.pi / 2)
        house_front((8.5, y + 5, 0), lit=True, s=0.8).rotation_euler = (0, 0, math.pi / 2)
    for x, y in ((-4.5, 3), (4.5, 9), (-4.5, 20), (4.5, 26)): pine((x, y, 0), s=1.2)

def sweater_pile(loc, n=40, seed=3, h=3.0, r=1.6):
    rnd = random.Random(seed); out = []
    for k in range(n):
        u = k / n; rr = r * (1 - u * 0.85)
        a = rnd.uniform(0, 6.28)
        o = box((loc[0] + rr * math.cos(a) * rnd.random(), loc[1] + rr * math.sin(a) * rnd.random(), loc[2] + u * h),
                (0.7, 0.55, 0.14), rnd.choice([SW_RED, "#27ae60", SW_RED, "#2e86de"]), rot=(0, 0, rnd.uniform(0, 3)), bevel=0.02)
        box((0, -0.0, 0.075), (0.71, 0.1, 0.02), "#ffffff", o)
        out.append(o)
    return out
# ------------------------------------------------------------------ righe
def room_day():
    reset(sky="#ffe7c2"); sun(color="#fff1d6")
    home()

def L0(N, loop=False):  # Santo Stefano. La zia ti regala un maglione con la renna. Porco Dio!
    room_day()
    g = P((0, 0, 0), expr="happy" if not loop else "annoyed"); z = ZIA((1.15, -0.25, 0), rotz=-0.9, expr="smug")
    kg = W("regala"); km = W("maglione"); kr = W("renna")
    kp = W("Porco") if not loop else N + 100
    pose_arm(z, 0, 1, rx=1.3, rz=0.3); pose_arm(z, 1, 1, rx=1.3, rz=-0.3)
    gb, lid = gift((0.6, -0.62, 1.05))
    keys(gb, "location", [(1, (0.75, -0.75, 1.2)), (kg - 4, (0.6, -0.62, 1.05)), (kg + 4, (0, -0.48, 1.0))])
    pose_arm(g, 0, kg, rx=0.3); pose_arm(g, 1, kg, rx=0.3); pose_arm(g, 0, kg + 4, rx=1.2, rz=0.25); pose_arm(g, 1, kg + 4, rx=1.2, rz=-0.25)
    pose_arm(z, 0, kg + 4, rx=0.2); pose_arm(z, 1, kg + 4, rx=0.2)
    sw, nose = sweater_flat((0, -0.48, 1.0), s=0.9)
    keys(sw, "scale", [(0, (0.001,) * 3), (km - 1, (0.001,) * 3), (km + 3, (1, 1, 1))])
    keys(sw, "location", [(km - 1, (0, -0.48, 1.0)), (km + 6, (0, -0.75, 1.75))])
    keys(lid, "location", [(km - 1, (0, 0, 0.2)), (km + 8, (0.7, -0.6, 1.3))]); keys(lid, "rotation_euler", [(km - 1, (0, 0, 0)), (km + 8, (2.4, 1.5, 0))])
    nose_blink(nose, kr, N, period=10)
    set_expr(z, "laugh", kr)
    if not loop:
        set_expr(g, "shock", km + 2); set_expr(g, "scream", kp)
        arms_up(g, kp + 3, 2.5)
        keys(gb, "location", [(kp, (0, -0.48, 1.0)), (kp + 8, (0.8, -1.2, 0.2))])
        keys(sw, "location", [(kp - 1, (0, -0.75, 1.75)), (kp, (-0.55, -0.7, 1.05)), (kp + 8, (-1.6, -1.0, 0.4))])
        keys(sw, "scale", [(kp - 1, (1, 1, 1)), (kp, (0.6,) * 3)])
        keys(gb, "location", [(kp - 1, (0, -0.48, 1.0)), (kp, (0.5, -0.6, 0.6))])
    else:
        set_expr(g, "annoyed", km + 2)
    c, t = camera(32)
    a = max(18, min(30, kg - 6))
    segs = [(1, a, (1.1, -1.55, 1.55), (1.0, -1.35, 1.5), (0.75, -0.7, 1.25), (0.7, -0.6, 1.2)),           # il pacco in faccia
            (a + 1, km - 1, (0.75, -1.5, 1.95), (0.8, -1.35, 1.95), (1.15, -0.25, 1.9), (1.15, -0.25, 1.92)),   # la zia
            (km, min(kp - 1, N), (0.0, -2.6, 1.7), (0.0, -2.3, 1.75), (0, -0.6, 1.55), (0, -0.6, 1.6))]          # il maglione
    if not loop:
        segs.append((kp, N, (0.25, -1.35, 2.05), (0.15, -1.05, 2.05), (0, 0, 1.9), (0, 0, 1.93)))
    cam_move(c, t, segs)
    if not loop: shake(c, kp, N, 0.1)

def L1(N):  # Lei dice: mettilo subito, che facciamo la foto!
    room_day()
    g = P((0, 0, 0), expr="annoyed"); z = ZIA((1.3, -0.5, 0), rotz=-0.8, expr="happy")
    sw, nose = sweater_flat((0, -0.4, -0.55), g.arms[0], s=0.9); sw.parent = g.body; sw.location = (0, -0.45, 1.05)
    pose_arm(g, 0, 1, rx=1.2, rz=0.25); pose_arm(g, 1, 1, rx=1.2, rz=-0.25)
    km = W("mettilo"); kf = W("foto")
    ph = hold_phone_front(z, 1, 1)
    pose_arm(z, 0, km, rx=1.5, rz=-0.6); pose_arm(z, 0, km + 4, rx=1.6, rz=-0.3); pose_arm(z, 0, km + 8, rx=1.5, rz=-0.6)
    talk_head(z, km, N, 0.07, 7)
    pose_arm(z, 1, kf - 6, rx=1.25, rz=-0.35); pose_arm(z, 1, kf, rx=2.2, rz=-0.2)
    fl = point((1.0, -1.2, 2.3), energy=0, color="#ffffff", radius=0.5)
    key_energy(fl, [(0, 0), (kf + 2, 3000), (kf + 4, 0)])
    set_expr(g, "shock", kf + 2)
    c, t = camera(32)
    cam_move(c, t, [(1, kf - 3, (-0.2, -1.4, 1.9), (-0.1, -1.2, 1.9), (1.3, -0.5, 1.85), (1.3, -0.5, 1.88)),
                    (kf - 2, N, (1.5, -2.6, 1.9), (1.4, -2.4, 1.9), (0.0, 0.0, 1.5), (0.0, 0.0, 1.55))])
    shake(c, kf + 2, kf + 8, 0.05)

def L2(N):  # Lo metti. Il naso della renna si accende.
    room_day()
    g = P((0, 0, 0), expr="annoyed"); torso, nose = sweater(g)
    kn = W("naso"); ka = W("accende")
    keys(torso, "scale", [(1, (1, 1, 0.4)), (8, (1, 1, 1))])
    pose_arm(g, 0, 1, rx=2.6, rz=0.2); pose_arm(g, 1, 1, rx=2.6, rz=-0.2); pose_arm(g, 0, 9, rx=0.1); pose_arm(g, 1, 9, rx=0.1)
    lt = nose_light(g); nose_on(nose, ka, lt, 80)
    keys(nose, "scale", [(ka, (1, 1, 1)), (ka + 3, (1.5,) * 3), (ka + 6, (1, 1, 1))])
    set_expr(g, "shock", ka + 1)
    c, t = camera(32)
    cam_move(c, t, [(1, kn - 1, (0.3, -2.8, 1.6), (0.2, -2.5, 1.6), (0, 0, 1.35), (0, 0, 1.38)),
                    (kn, ka + 7, (0.0, -1.05, 1.12), (0.0, -0.95, 1.1), (0, 0, 1.06), (0, 0, 1.06)),
                    (ka + 8, N, (0.0, -1.2, 1.95), (0.0, -1.05, 1.95), (0, 0, 1.9), (0, 0, 1.9))])

def L3(N):  # E parte Jingle Bells. A tutto volume.
    room_day()
    g = P((0, 0, 0), expr="shock"); torso, nose = sweater(g); lt = nose_light(g)
    z = ZIA((1.5, -0.2, 0), rotz=-0.7, expr="laugh")
    kj = W("Jingle"); kv = W("volume")
    nose_blink(nose, 1, N, period=6, light=lt, e0=60, e1=60)
    notes_burst((0, -0.3, 1.1), kj, N, n=8, seed=3, r=2.0)
    notes_burst((0, -0.3, 1.1), kv, N, n=14, seed=7, r=3.5)
    pose_arm(g, 0, kv - 2, rx=0.1); pose_arm(g, 1, kv - 2, rx=0.1)
    pose_arm(g, 0, kv + 2, rx=0.4, ry=2.9); pose_arm(g, 1, kv + 2, rx=0.4, ry=-2.9)   # mani sulle orecchie
    set_expr(g, "scream", kv)
    for k in range(6): pose_arm(z, 0, kj + k * 6, rx=2.6 if k % 2 else 2.0, rz=0.3); pose_arm(z, 1, kj + k * 6, rx=2.0 if k % 2 else 2.6, rz=-0.3)
    bob(z, kj, N, 0.06, 6)
    c, t = camera(30)
    cam_move(c, t, [(1, kv - 1, (0.6, -3.0, 1.7), (0.6, -2.8, 1.7), (0.5, 0, 1.4), (0.5, 0, 1.42)),
                    (kv, N, (0.0, -1.3, 1.6), (0.0, -1.0, 1.65), (0, 0, 1.5), (0, 0, 1.55))])
    shake(c, kv, N, 0.08)

def L4(N):  # Provi a toglierlo. Non si toglie. Cazzo!
    room_day()
    g = P((0, 0, 0), expr="angry"); torso, nose = sweater(g); lt = nose_light(g)
    nose_blink(nose, 1, N, period=6, light=lt, e0=60, e1=60)
    kt = W("toglierlo"); kn = W("Non"); kc = W("Cazzo")
    for k in range(4):
        f = kt - 4 + k * 8
        pose_arm(g, 0, f, rx=2.7, rz=0.2); pose_arm(g, 1, f, rx=2.7, rz=-0.2)
        keys(torso, "scale", [(f, (1, 1, 1)), (f + 4, (0.92, 1, 1.35)), (f + 7, (1, 1, 1))])
        keys(torso, "location", [(f, (0, 0, 1.13)), (f + 4, (0, 0, 1.4)), (f + 7, (0, 0, 1.13))])
    keys(g.body, "location", [(kt, (0, 0, 0)), (kt + 6, (0, 0, 0.1)), (kt + 12, (0, 0, 0))])
    set_expr(g, "scream", kc); arms_up(g, kc + 3, 2.5)
    c, t = camera(32)
    cam_move(c, t, [(1, kn - 1, (0.8, -2.8, 1.7), (0.6, -2.6, 1.7), (0, 0, 1.45), (0, 0, 1.45)),
                    (kn, kc - 1, (-0.6, -1.6, 1.4), (-0.5, -1.4, 1.4), (0, 0, 1.3), (0, 0, 1.3)),
                    (kc, N, (0.0, -1.0, 2.0), (0.0, -0.8, 2.05), (0, 0, 1.95), (0, 0, 1.98))])
    shake(c, kc, N, 0.1)

def L5(N):  # Scappi in strada. Il naso lampeggia sempre di più.
    street_snow(); snowfall((0, 2, 0), 16, 14, 7, n=120, f0=1, f1=N)
    g = P((0, 8, 0), rotz=0, expr="shock"); torso, nose = sweater(g); lt = nose_light(g)
    kl = W("lampeggia")
    keys(g.root, "location", [(1, (0, 9, 0)), (N, (0, -1, 0))], 'LINEAR'); run(g, 1, N, period=8)
    nose_blink(nose, 1, N, period=12, grow=2.4, light=lt, e0=80, e1=600)
    yk = 9 - 10 * kl / N
    c, t = camera(32)
    cam_move(c, t, [(1, kl - 1, (1.4, 5.6, 1.5), (1.4, 9 - 10 * kl / N - 3.4, 1.5), (0, 9.0, 1.45), (0, yk, 1.4)),
                    (kl, N, (0.0, yk - 1.3, 1.15), (0.0, -2.3, 1.15), (0, yk, 1.1), (0, -1, 1.1))])

def L6(N):  # I bambini ti indicano. Un cane ti abbaia.
    street_snow()
    g = P((0, 0, 0), rotz=0, expr="shock"); torso, nose = sweater(g); lt = nose_light(g)
    nose_blink(nose, 1, N, period=6, grow=1.8, light=lt, e0=300, e1=400)
    kb = W("bambini"); kc = W("cane")
    kids = [KID((-2.2 + k * 0.7, -1.6 - 0.2 * (k % 2), 0), rotz=math.pi + 0.9 - 0.25 * k, seed=k) for k in range(3)]
    for k, kd in enumerate(kids):
        pose_arm(kd, 1, kb + k * 2, rx=1.6, rz=-0.3); bob(kd, kb, N, 0.05, 6 + k)
    d = dog((1.5, -1.3, 0), rotz=-2.2, s=0.75); bark(d, kc, N, 6)
    sweat(g, kc, N)
    c, t = camera(32)
    cam_move(c, t, [(1, kc - 1, (-0.6, -4.6, 1.3), (-0.8, -4.3, 1.3), (-1.2, -1.0, 1.0), (-1.1, -1.0, 1.0)),
                    (kc, N, (2.6, -3.6, 1.0), (2.5, -3.4, 1.0), (1.0, -0.8, 0.8), (0.9, -0.6, 0.9))])

def L17(N):  # Ti filmano tutti. In un'ora sei virale.
    street_snow()
    g = P((0, 0, 0), rotz=0, expr="shock"); torso, nose = sweater(g); lt = nose_light(g)
    nose_blink(nose, 1, N, period=6, grow=1.8, light=lt, e0=400, e1=400)
    crowd(n=14, seed=4, center=(0, -0.5), spread=(3.5, 2.2), phones=True, face=(0, 0), phone_fwd=True)
    kv = W("virale")
    h = heart((0, -0.4, 3.1), s=0.8)
    keys(h, "scale", [(0, (0.001,) * 3), (kv - 1, (0.001,) * 3), (kv + 4, (1.2,) * 3), (kv + 8, (0.9,) * 3)])
    wobble(h, "scale", 2, kv + 9, N, 0.12, 6, base=0.9)
    txt = text("1.000.000", (0, -0.42, 2.4), 0.45, "#ffffff", emit=2)
    keys(txt, "scale", [(0, (0.001,) * 3), (kv + 2, (0.001,) * 3), (kv + 6, (1,) * 3)])
    set_expr(g, "happy", kv)
    c, t = camera(30)
    cam_move(c, t, [(1, kv - 1, (2.8, -4.8, 2.2), (2.2, -5.2, 2.0), (0, 0, 1.3), (0, 0, 1.4)),
                    (kv, N, (0.0, -4.2, 2.4), (0.0, -4.6, 2.5), (0, 0, 2.3), (0, 0, 2.3))])

def L7(N):  # Un aereo scambia il tuo naso per la pista.
    street_snow()
    g = P((0, 0, 0), rotz=0, expr="shock"); torso, nose = sweater(g); lt = nose_light(g)
    nose_blink(nose, 1, N, period=6, grow=2.0, light=lt, e0=500, e1=500)
    beam = cyl((0, -0.5, 8.0), 0.15, 16, "#ff6060", emit=3, seg=8, r2=1.2, rot=(0.25, 0, 0))
    keys(beam, "scale", [(0, (0.001, 0.001, 1)), (W("naso") - 1, (0.001, 0.001, 1)), (W("naso") + 4, (1, 1, 1))])
    pl, door, bc = airplane((-30, 40, 22), rotz=-1.2, s=0.8)
    kp = W("pista")
    keys(pl, "location", [(1, (-30, 40, 22)), (kp, (-6, 30, 16)), (N, (0, 26, 12))])
    keys(pl, "rotation_euler", [(1, (0, 0.4, -1.2)), (kp, (0, 0.6, -0.6)), (N, (0.15, 0.0, 0.0))])
    c, t = camera(30)
    cam_move(c, t, [(1, kp - 1, (1.5, -3.0, 0.8), (1.5, -2.8, 0.9), (-12, 36, 18), (-6, 30, 16)),
                    (kp, N, (0.4, -2.4, 0.5), (0.4, -2.2, 0.5), (0, 20, 9), (0, 20, 8))])

def L8(N):  # Atterra in mezzo alla strada. Porca troia!
    street_snow()
    g = P((0, 0, 0), rotz=math.pi, expr="shock"); torso, nose = sweater(g); lt = nose_light(g)
    nose_blink(nose, 1, N, period=6, light=lt, e0=400, e1=400)
    pl, door, bc = airplane((0, 40, 8), rotz=0, s=0.8)
    ka = W("strada"); kp = W("Porca")
    keys(pl, "location", [(1, (0, 45, 9)), (ka, (0, 22, 0)), (kp, (0, 6.5, 0))])
    keys(pl, "rotation_euler", [(1, (-0.12, 0, 0)), (ka, (0, 0, 0))])
    shake_obj = None
    debris((0, 22, 0.2), ka, N, n=16, col="#ffffff", fall=3)
    set_expr(g, "scream", kp); arms_up(g, kp + 2, 2.5)
    c, t = camera(30)
    cam_move(c, t, [(1, kp - 1, (1.4, -3.2, 1.0), (1.2, -3.0, 1.1), (0, 10, 3), (0, 6, 2.0)),
                    (kp, N, (0.0, 1.1, 2.0), (0.0, 0.9, 2.05), (0, 0, 1.95), (0, 0, 1.98))])
    shake(c, ka, ka + 8, 0.06); shake(c, kp, N, 0.1)

def L9(N):  # Scende il pilota. Ha lo stesso maglione.
    street_snow()
    pl, door, bc = airplane((0, 6.5, 0), rotz=0, s=0.8)
    st = plane_stairs((0.96 * 0.8, 6.5 - 3.0 * 0.8, 0.0)); st.scale = (0.8,) * 3
    ks = W("Scende"); km = W("maglione")
    keys(door, "rotation_euler", [(1, (0, 0, 0)), (8, (0, 0, -1.9))])
    pi = PILOTA((0.95, 4.4, 0.84), rotz=-math.pi / 2, expr="smug"); torso, nose = sweater(pi); lt = nose_light(pi)
    nose_blink(nose, 1, N, period=8, light=lt, e0=80, e1=80)
    keys(pi.root, "location", [(1, (0.95, 4.4, 0.84)), (km - 2, (2.6, 4.4, 0.0))]); run(pi, 1, km - 2, period=10, amp=0.5)
    keys(pi.root, "rotation_euler", [(km - 2, (0, 0, -math.pi / 2)), (km + 4, (0, 0, -0.3))])
    c, t = camera(30)
    cam_move(c, t, [(1, km - 1, (5.5, 0.0, 1.6), (5.2, 0.3, 1.6), (1.5, 4.4, 1.4), (2.4, 4.4, 1.2)),
                    (km, N, (2.95, 3.35, 1.15), (2.95, 3.45, 1.15), (2.6, 4.4, 1.1), (2.6, 4.4, 1.1))])

def L10(N):  # Ti dice: me l'ha regalato tua zia.
    street_snow()
    pl, door, bc = airplane((0, 6.5, 0), rotz=0, s=0.8)
    g = P((0, 0, 0), rotz=math.pi - 0.9, expr="shock"); t1, n1 = sweater(g)
    pi = PILOTA((1.6, 1.4, 0), rotz=math.pi + 0.9, expr="happy"); t2, n2 = sweater(pi); lt = nose_light(pi)
    nose_blink(n1, 1, N, period=6); nose_blink(n2, 1, N, period=6, light=lt, e0=60, e1=60)
    kz = W("zia")
    talk_head(pi, 1, N, 0.07, 7); pose_arm(pi, 1, 1, rx=1.2, rz=-0.8)
    pose_arm(pi, 0, kz - 4, rx=0.2); pose_arm(pi, 0, kz, rx=1.4, rz=0.9)
    sweat(g, kz, N)
    c, t = camera(32)
    cam_move(c, t, [(1, kz - 1, (0.6, -2.4, 1.9), (0.7, -2.2, 1.9), (0.8, 0.7, 1.75), (0.8, 0.7, 1.75)),
                    (kz, N, (3.2, 0.6, 2.0), (3.0, 0.55, 2.0), (0, 0, 1.85), (0, 0, 1.85))])

def L18(N):  # Lei ne fa uno per tutto il quartiere.
    reset(sky="#ffe7c2"); sun(color="#fff1d6"); home(wall="#7d3c98", tree=False)
    z = ZIA((0, 0.6, 0), rotz=0, expr="happy"); sit(z, 0.55)
    box((0, 0.75, 0.25), (1.0, 0.9, 0.5), "#c0392b", bevel=0.05); box((0, 1.15, 0.9), (1.0, 0.2, 1.2), "#c0392b", bevel=0.05)
    pose_arm(z, 0, 1, rx=1.3, rz=0.5); pose_arm(z, 1, 1, rx=1.3, rz=-0.5)
    for s, a in ((0, z.arms[0]), (1, z.arms[1])):
        cyl((0, -0.2, -0.62), 0.02, 0.6, "#bdc3c7", a, seg=5, rot=(1.2, 0, (0.5 if s else -0.5)))
        wobble(a, "rotation_euler", 0, 1, N, 0.35, 3 + s, base=-1.3)
    yarn = ico((0.35, -0.3, 0.1), 0.2, SW_RED, sub=1)
    piles = sweater_pile((-1.6, 0.2, 0), n=36, seed=3, h=3.2) + sweater_pile((1.7, 0.2, 0), n=36, seed=8, h=3.4)
    for k, o in enumerate(piles):
        f = 2 + int(k * (N - 10) / len(piles) * 0.9)
        keys(o, "scale", [(0, (0.001,) * 3), (f, (0.001,) * 3), (f + 3, (1, 1, 1))])
    c, t = camera(30)
    cam_move(c, t, [(1, N, (0.0, -1.6, 1.6), (0.0, -6.4, 2.6), (0, 0.6, 1.4), (0, 0.6, 1.8))])

def L11(N):  # Anche i passeggeri. Anche il cane. Ma vaffanculo!
    street_snow()
    pl, door, bc = airplane((0, 7.5, 0), rotz=0, s=0.8)
    kpz = W("passeggeri"); kc = W("cane"); kv = W("vaffanculo")
    rnd = random.Random(5); noses = []
    for k in range(7):
        x = -3.0 + k * 1.0; y = 2.6 + (k % 2) * 0.7
        q = guy((x, y, 0), rotz=math.pi * 0 + rnd.uniform(-0.2, 0.2), pants=rnd.choice(["#34495e", "#6d4c41"]),
                hair=rnd.choice(["#111111", "#f1c27d", "#7f4f24", "#dddddd"]), hairstyle=rnd.choice(["spiky", "bob", "bald"]), expr="happy")
        tq, nq = sweater(q); nose_blink(nq, 1 + k, N, period=8)
        pose_arm(q, 1, 1, rx=0.3, ry=-2.5)
    d = dog((1.2, 0.6, 0), rotz=0.3, sw=True); bark(d, kc, kv, 8)
    if EXTRA[d.name][4] is not None: nose_blink(EXTRA[d.name][4], kc, N, period=6)
    g = P((0, -1.5, 0), rotz=math.pi, expr="shock"); t1, n1 = sweater(g); nose_blink(n1, 1, N, period=6)
    set_expr(g, "scream", kv); arms_up(g, kv + 2, 2.5)
    c, t = camera(30)
    cam_move(c, t, [(1, kc - 1, (-2.5, -0.6, 1.7), (2.5, -0.6, 1.7), (-2.0, 3.0, 1.4), (2.0, 3.0, 1.4)),
                    (kc, kv - 1, (1.7, -0.6, 0.6), (1.6, -0.5, 0.65), (1.2, 0.6, 0.6), (1.2, 0.6, 0.65)),
                    (kv, N, (0.0, 0.2, 0.6), (0.0, 0.1, 0.65), (0, -1.5, 1.9), (0, -1.5, 1.92))])
    shake(c, kv, N, 0.1)

def L12(N):  # Torni a casa e lo butti nel camino.
    room_day()
    g = P((1.0, 0.4, 0), rotz=math.pi * 0.8, expr="angry")
    fire((2.0, 2.55, 0.1), 0.5, 1, N, seed=4)
    kb = W("butti")
    sw, nose = sweater_flat((0.6, 0.0, 1.2), s=0.9); nose_blink(nose, 1, N, period=6)
    keys(sw, "location", [(1, (0.75, 0.1, 1.3)), (kb - 3, (0.75, 0.1, 1.9))])
    fly(sw, kb, kb + 12, (0.75, 0.1, 1.9), (2.0, 2.55, 0.4), h=0.8, spin=(3, 2, 0))
    pose_arm(g, 0, 1, rx=2.6, rz=0.2); pose_arm(g, 1, 1, rx=2.6, rz=-0.2)
    pose_arm(g, 0, kb, rx=0.8); pose_arm(g, 1, kb, rx=0.8)
    set_expr(g, "smug", kb + 6)
    c, t = camera(30)
    cam_move(c, t, [(1, kb - 1, (-1.2, -2.6, 1.7), (-1.0, -2.4, 1.7), (1.0, 0.6, 1.4), (1.1, 0.8, 1.4)),
                    (kb, N, (3.0, -0.3, 1.4), (2.9, -0.1, 1.3), (2.0, 2.45, 0.6), (2.0, 2.45, 0.6))])

def L13(N):  # Il maglione brucia. Sei libero. Silenzio. Pace.
    room_day()
    fire((2.0, 2.55, 0.1), 0.9, 1, N, seed=4)
    fl = point((2.0, 1.8, 1.0), energy=400, color="#ff9a3c", radius=0.6)
    kl = W("libero"); ks = W("Silenzio")
    sw, nose = sweater_flat((2.0, 2.5, 0.45), s=0.9, rot=(1.3, 0, 0.4)); nose_blink(nose, 1, kl, period=6)
    keys(sw, "scale", [(1, (1, 1, 1)), (kl, (0.001,) * 3)])
    smoke((2.0, 2.6, 1.0), 1, N, n=6)
    g = P((0.2, 1.95, 0), rotz=0, expr="happy"); sit(g, 0.55)
    pose_arm(g, 0, kl, rx=0.2, ry=1.6); pose_arm(g, 1, kl, rx=0.2, ry=-1.6)
    set_expr(g, "smug", ks)
    c, t = camera(30)
    cam_move(c, t, [(1, kl - 1, (1.6, 0.4, 1.0), (1.5, 0.6, 1.0), (2.0, 2.6, 0.6), (2.0, 2.6, 0.6)),
                    (kl, ks - 1, (0.2, -1.6, 1.8), (0.2, -1.3, 1.75), (0.2, 1.95, 1.4), (0.2, 1.95, 1.4)),
                    (ks, N, (0.2, -0.9, 1.7), (0.2, 0.2, 1.65), (0.2, 1.95, 1.55), (0.2, 1.95, 1.55))])

def L14(N):  # Arriva la zia. Ti guarda. Sorride.
    room_day()
    fire((2.0, 2.55, 0.1), 0.6, 1, N, seed=4)
    g = P((0.2, 1.95, 0), rotz=0, expr="smug"); sit(g, 0.55)
    pose_arm(g, 0, 1, rx=0.2, ry=1.6); pose_arm(g, 1, 1, rx=0.2, ry=-1.6)
    z = ZIA((4.5, 0.2, 0), rotz=-math.pi / 2, expr="neutral")
    ka = W("Arriva"); kg = W("guarda"); ks = W("Sorride")
    keys(z.root, "location", [(1, (4.5, 0.2, 0)), (kg - 2, (1.4, 0.4, 0))]); run(z, 1, kg - 2, period=10, amp=0.5)
    keys(z.root, "rotation_euler", [(kg - 2, (0, 0, -math.pi / 2)), (kg + 3, (0, 0, -2.6))])
    set_expr(g, "shock", kg + 2); set_expr(z, "smug", ks)
    c, t = camera(30)
    cam_move(c, t, [(1, kg - 1, (-0.6, -2.4, 1.6), (-0.4, -2.2, 1.6), (2.5, 0.3, 1.5), (1.4, 0.4, 1.5)),
                    (kg, ks - 1, (0.75, 0.35, 1.6), (0.7, 0.45, 1.6), (0.2, 1.95, 1.4), (0.2, 1.95, 1.4)),
                    (ks, N, (0.35, 1.6, 1.75), (0.45, 1.5, 1.78), (1.4, 0.4, 1.85), (1.4, 0.4, 1.85))])

def L15(N):  # Per fortuna te ne ho fatti due!
    room_day()
    g = P((0.2, 1.95, 0), rotz=0, expr="shock"); sit(g, 0.55)
    z = ZIA((1.4, 0.4, 0), rotz=-2.6, expr="laugh")
    kd = W("due")
    sw, nose = sweater_flat((0, -0.1, 1.0), s=0.9); sw.parent = z.body; sw.location = (0, 0.4, 1.0)
    keys(sw, "location", [(1, (0, 0.4, 0.9)), (kd - 4, (0, -0.55, 1.6))]); nose_blink(nose, kd - 4, N, period=6)
    pose_arm(z, 0, kd - 4, rx=2.4, rz=0.3); pose_arm(z, 1, kd - 4, rx=2.4, rz=-0.3)
    set_expr(g, "scream", kd + 2)
    c, t = camera(30)
    cam_move(c, t, [(1, kd + 1, (0.6, 1.2, 1.6), (0.55, 1.25, 1.6), (1.4, 0.4, 1.6), (1.4, 0.4, 1.6)),
                    (kd + 2, N, (0.5, 0.55, 1.6), (0.45, 0.7, 1.6), (0.2, 1.95, 1.4), (0.2, 1.95, 1.42))])
    shake(c, kd + 2, N, 0.08)

def L16(N):  # Santo Stefano. La zia ti regala un maglione con la renna. (anello)
    L0(N, loop=True)

SHOTS = {i: globals()[f"L{i}"] for i in list(range(19))}


if __name__ == "__main__":
    import os
    i = int(sys.argv[1]); mode = sys.argv[2] if len(sys.argv) > 2 else "still"
    N = int(sys.argv[3]) if len(sys.argv) > 3 else 48
    CUR[0] = i
    random.seed(100 + i)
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
