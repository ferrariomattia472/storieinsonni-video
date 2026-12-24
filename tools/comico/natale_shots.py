"""Scene del video "Il pranzo di Natale". Uso: python3 shots.py <riga> [still|anim] [frames] [f1,f2]"""
import sys, json, math, random
sys.path.insert(0, '/home/claude/natale')
from lib3d import *
from mathutils import Vector
from lib3d import _fcurves

BASE = "/home/claude/natale"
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
def L0(N):  # Pranzo di Natale. La nonna ti riempie il piatto. Porco Dio!
    reset(sky="#ffe7c2"); sun(color="#fff1d6")
    D = dining(p_expr="happy"); g, n = D["p"], D["nonna"]
    kp = W("Porco"); kn = W("nonna"); kr = W("riempie")
    pile = food_pile((0, 1.35, 0.83))
    keys(pile, "scale", [(1, (0.6,) * 3), (kr, (1.0,) * 3), (kr + 18, (2.2,) * 3), (kp - 6, (3.4,) * 3), (kp, (4.2,) * 3)])
    lad = ladle(n, 1, 1); ladle_scoops(n, 1, 2, kp, period=9)
    set_expr(g, "shock", kr + 10); set_expr(g, "scream", kp)
    keys(g.body, "location", [(kp - 1, tuple(g.body.location)), (kp + 4, (0, 0, 0.0))])
    for l in g.legs: keys(l, "rotation_euler", [(kp - 1, tuple(l.rotation_euler)), (kp + 4, (0, 0, 0))])
    arms_up(g, kp + 4, 2.5)
    c, t = camera(32)
    a = max(14, kn - 4); b = max(a + 12, kr + 12)
    cam_move(c, t, [(1, a, (0.15, 0.15, 1.3), (0.1, 0.45, 1.22), (0, 1.35, 0.95), (0, 1.35, 0.95)),   # primo piano del piatto
                    (a + 1, b, (0.45, 0.4, 1.9), (0.35, 0.6, 1.9), (0, 2.05, 1.75), (0, 2.05, 1.75)),   # la tua faccia
                    (b + 1, kp - 1, (0.3, -3.2, 2.6), (0.2, -2.6, 2.4), (0, 1.5, 1.5), (0, 1.5, 1.6)),  # campo largo: montagna
                    (kp, N, (0.0, -0.4, 2.5), (0.0, -0.1, 2.6), (0, 2.05, 2.2), (0, 2.05, 2.3))])
    shake(c, kp, N, 0.1)

def L1(N):  # Sei pieno. Lei dice: mangia, che sei sciupato!
    reset(sky="#ffe7c2"); sun(color="#fff1d6")
    D = dining(p_expr="annoyed"); g, n = D["p"], D["nonna"]
    pile = food_pile((0, 1.35, 0.83)); pile.scale = (1.4,) * 3
    belly = ico((0, -0.12, 1.0), 0.3, P_SHIRT, g.body, sub=2, scale=(1, 0.8, 0.9))
    keys(belly, "scale", [(1, (1.0, 0.8, 0.9)), (int(N * 0.3), (1.35, 1.5, 1.1))])
    pose_arm(g, 0, 1, rx=0.6, rz=0.6); pose_arm(g, 1, 1, rx=0.6, rz=-0.6)
    km = W("mangia")
    set_expr(n, "angry", km)
    for k in range(4):   # dito che fa no no
        pose_arm(n, 1, km + k * 6, rx=2.4, rz=-0.5); pose_arm(n, 1, km + k * 6 + 3, rx=2.4, rz=-0.1)
    talk_head(n, km, N, 0.08, 6)
    ks = W("sciupato")
    keys(pile, "location", [(ks - 6, (0, 1.35, 0.83)), (ks, (-0.05, 1.5, 0.83))])
    set_expr(g, "shock", ks)
    c, t = camera(30)
    cam_move(c, t, [(1, km - 1, (0.6, -0.6, 1.8), (0.5, -0.3, 1.75), (0, 1.8, 1.4), (0, 1.9, 1.5)),
                    (km, N, (-1.9, -0.4, 1.9), (-1.7, -0.1, 1.9), (-0.5, 1.9, 1.6), (-0.5, 1.9, 1.7))])

def L2(N):  # Ti slacci la cintura. Arriva il secondo.
    reset(sky="#ffe7c2"); sun(color="#fff1d6")
    D = dining(p_expr="annoyed", nonna=False); g = D["p"]
    belly = ico((0, -0.12, 1.0), 0.3, P_SHIRT, g.body, sub=2, scale=(1.35, 1.5, 1.1))
    kc = W("cintura")
    belt = empty((0, -0.24, 0.98), g.body, name="belt")
    box((0, 0, 0), (0.62, 0.05, 0.09), "#4e342e", belt); box((0, -0.03, 0), (0.12, 0.02, 0.1), "#f1c40f", belt, emit=0.3)
    keys(belt, "location", [(kc, (0, -0.24, 0.98)), (kc + 10, (0.6, -2.0, 2.4)), (kc + 22, (1.2, -3.5, 0.5))])
    keys(belt, "rotation_euler", [(kc, (0, 0, 0)), (kc + 22, (6, 3, 2))])
    keys(belly, "scale", [(kc, (1.35, 1.5, 1.1)), (kc + 4, (1.6, 1.8, 1.15))])
    set_expr(g, "happy", kc + 3)
    ks = W("secondo")
    n = NONNA((-4.5, 0.3, 0), rotz=-1.2, expr="happy")
    keys(n.root, "location", [(ks - 14, (-4.5, 0.3, 0)), (ks + 4, (-1.0, 1.0, 0))])
    keys(n.root, "rotation_euler", [(ks + 4, (0, 0, -1.2)), (ks + 8, (0, 0, 0.6))])
    run(n, ks - 14, ks + 4, period=6, arms=False)
    pose_arm(n, 0, 1, rx=1.4, rz=0.3); pose_arm(n, 1, 1, rx=1.4, rz=-0.3)
    ch = chicken((0, -0.1, 0.0), n.body, s=1.4); ch.location = (0, -0.85, 1.05)
    set_expr(g, "shock", ks + 6)
    c, t = camera(30)
    cam_move(c, t, [(1, ks - 8, (0.6, -0.8, 1.6), (0.5, -0.5, 1.55), (0, 2.0, 1.1), (0, 2.0, 1.2)),
                    (ks - 7, N, (-0.2, -3.6, 2.3), (0.0, -3.1, 2.2), (-0.6, 1.3, 1.2), (-0.4, 1.4, 1.3))])
    shake(c, ks, ks + 8, 0.06)

def L3(N):  # Lo nascondi nel vaso. La nonna ti vede.
    reset(sky="#ffe7c2"); sun(color="#fff1d6")
    D = dining(p_expr="smug", nonna=False); g = D["p"]
    vase((0.75, 2.2, 0), s=1.2)
    kv = W("vaso"); kn = W("nonna"); kd = W("vede")
    pose_arm(g, 0, 1, rx=1.2, rz=0.2); pose_arm(g, 0, kv - 8, rx=1.3, rz=-0.5); pose_arm(g, 0, kv, rx=0.5, rz=-1.3)
    ch = chicken((0, 0, 0), s=0.7)
    keys(ch, "location", [(1, (0, 1.4, 0.82)), (kv - 8, (0.2, 1.6, 1.2)), (kv, (0.75, 2.2, 1.4)), (kv + 6, (0.75, 2.2, 0.6))])
    keys(ch, "scale", [(kv + 3, (0.7,) * 3), (kv + 6, (0.001,) * 3)])
    set_expr(g, "happy", kv + 4)
    n = NONNA((-1.6, 1.4, 0), rotz=math.pi, expr="neutral")
    keys(n.root, "rotation_euler", [(kn - 4, (0, 0, math.pi)), (kn + 2, (0, 0, 0.9))])
    set_expr(n, "angry", kn + 2); set_expr(g, "shock", kd)
    c, t = camera(30)
    cam_move(c, t, [(1, kn - 3, (1.2, -0.9, 1.7), (1.3, -0.6, 1.6), (0.4, 2.0, 1.0), (0.6, 2.1, 0.9)),
                    (kn - 2, kd - 1, (-1.0, -0.6, 2.3), (-1.1, -0.3, 2.3), (-1.6, 1.4, 2.1), (-1.6, 1.4, 2.1)),
                    (kd, N, (0.3, 0.6, 1.9), (0.25, 0.8, 1.9), (0, 2.05, 1.85), (0, 2.05, 1.85))])
    shake(c, kd, kd + 6, 0.04)

def L4(N):  # Te ne porta il doppio. Cazzo!
    reset(sky="#ffe7c2"); sun(color="#fff1d6")
    D = dining(p_expr="shock", nonna=False); g = D["p"]
    kd = W("doppio"); kc = W("Cazzo")
    n = NONNA((-1.0, 1.0, 0), rotz=0.6, expr="happy")
    pose_arm(n, 0, 1, rx=2.6, rz=0.2); pose_arm(n, 1, 1, rx=2.6, rz=-0.2)
    tower = empty((0, -0.4, 2.55), n.body, name="tower")
    for k in range(4):
        chicken((0.05 * (k % 2), 0, k * 0.42), tower, s=1.0)
    keys(n.root, "location", [(1, (-2.6, 0.6, 0)), (kd, (-0.9, 1.2, 0))])
    run(n, 1, kd, period=6, arms=False)
    wobble(tower, "rotation_euler", 1, 1, N, 0.08, 7, base=0)
    # la torre cade sul tavolo
    keys(tower, "location", [(kc - 6, (0, -0.4, 2.55)), (kc, (0.6, -0.9, 0.3))])
    set_expr(g, "scream", kc)
    keys(g.body, "location", [(kc - 1, tuple(g.body.location)), (kc + 4, (0, 0, 0.0))])
    for l in g.legs: keys(l, "rotation_euler", [(kc - 1, tuple(l.rotation_euler)), (kc + 4, (0, 0, 0))])
    arms_up(g, kc + 4, 2.5)
    c, t = camera(30)
    cam_move(c, t, [(1, kc - 1, (-0.6, -3.0, 2.4), (-0.4, -2.6, 2.6), (-0.6, 1.3, 2.0), (-0.4, 1.4, 2.3)),
                    (kc, N, (0.0, -0.2, 2.3), (0.0, 0.1, 2.4), (0, 2.05, 2.15), (0, 2.05, 2.25))])
    shake(c, kc, N, 0.1)

def L5(N):  # Lo zio chiede quando ti laurei.
    reset(sky="#ffe7c2"); sun(color="#fff1d6")
    D = dining(p_expr="annoyed", nonna=False); g, z = D["p"], D["zio"]
    talk_head(z, 1, N, 0.07, 7)
    kl = W("laurei")
    b = bubble((1.15, 1.45, 2.8), "LA LAUREA?", f0=max(2, kl - 4), size=0.15, w=1.35)
    cap = empty((0, 0, 0.45), z.head, name="tocco")
    box((0, 0, 0), (0.6, 0.6, 0.05), "#111111", cap, rot=(0.1, 0, 0.4)); box((0, 0, -0.1), (0.35, 0.35, 0.2), "#111111", cap)
    keys(cap, "scale", [(0, (0.001,) * 3), (kl - 1, (0.001,) * 3), (kl + 4, (1, 1, 1))])
    set_expr(g, "shock", kl + 2); sweat(g, kl + 2, N)
    c, t = camera(32)
    cam_move(c, t, [(1, N, (0.75, -0.6, 2.15), (0.8, -0.3, 2.15), (1.25, 2.0, 2.05), (1.25, 2.0, 2.1))])

def L6(N):  # La zia chiede se hai la ragazza.
    reset(sky="#ffe7c2"); sun(color="#fff1d6")
    D = dining(p_expr="annoyed", nonna=False); g, z = D["p"], D["zia"]
    talk_head(z, 1, N, 0.07, 7)
    kr = W("ragazza")
    bubble((2.3, 1.45, 2.8), "LA RAGAZZA?", col="#e84393", f0=max(2, kr - 8), size=0.15, w=1.45)
    set_expr(z, "laugh", kr + 2)
    set_expr(g, "shock", kr)
    keys(g.root, "scale", [(kr, (1, 1, 1)), (kr + 10, (0.7, 0.7, 0.7))])
    keys(g.root, "location", [(kr, (0, 2.05, 0)), (kr + 10, (0, 2.05, 0.2))])
    sweat(g, kr, N, seed=3)
    c, t = camera(30)
    cam_move(c, t, [(1, kr + 6, (2.0, -0.6, 2.15), (2.05, -0.3, 2.15), (2.45, 2.0, 2.05), (2.45, 2.0, 2.1)),
                    (kr + 7, N, (0.6, -1.0, 2.0), (0.5, -0.7, 2.0), (0.6, 2.05, 1.6), (0.5, 2.05, 1.6))])

def L7(N):  # Scappi dalla finestra. Fuori nevica.
    reset(sky="#bcd4e6", sky_strength=0.8); sun(energy=2.6, color="#eaf2ff")
    snow_ground(); house_front((0, 4, 0))
    for x in (-7, 6, 9): pine((x, 6, 0), s=1.6)
    snowfall((0, 1, 0), w=16, d=10, h=8, n=130, f0=-60, seed=7)
    kf = W("finestra"); kn = W("nevica")
    g = P((2.5, 2.4, 2.0), rotz=0.2, expr="scream")
    arms_up(g, 1, 2.6); run(g, 1, N, period=6, arms=False)
    fly(g.root, kf - 6, kf + 14, (2.5, 2.4, 1.8), (1.0, -2.5, 0.0), h=1.8, spin=(0, 0, 0), steps=6)
    keys(g.root, "rotation_euler", [(kf + 14, (0, 0, 0.2)), (kf + 18, (-1.45, 0, 0.2))])
    for k in range(10):   # vetri
        o = box((2.5, 2.42, 2.4), (0.25, 0.03, 0.2), "#bfe9ff", emit=1.0)
        fly(o, kf - 5, kf + 18, (2.5 + random.uniform(-0.6, 0.6), 2.42, 2.4 + random.uniform(-0.4, 0.4)),
            (2.5 + random.uniform(-2.5, 2.5), random.uniform(-2.5, 0.5), 0.02), h=1.2, spin=(5, 3, 2), steps=5)
    set_expr(g, "happy", kn)
    c, t = camera(28)
    cam_move(c, t, [(1, N, (-1.5, -8.5, 2.6), (-0.5, -8.0, 2.4), (1.5, 1.5, 1.6), (0.8, -1.0, 1.0))])

def L8(N):  # Salti sulla slitta di Babbo Natale.
    reset(sky="#bcd4e6", sky_strength=0.8); sun(energy=2.6, color="#eaf2ff")
    snow_ground(); house_front((-2, 9, 0))
    for x in (-9, 6, 10): pine((x, 10, 0), s=1.6)
    snowfall((0, 0, 0), w=16, d=10, h=8, n=110, f0=-60, seed=8)
    sl, dl = sleigh((1.2, 2.0, 0), rotz=-math.pi / 2)
    s = SANTA((0, 0.55, 0.35), expr="happy"); s.root.parent = sl; sit(s, 0.6)
    s.root.location = (-0.35, 0.55, 0.35)
    ks = W("slitta")
    g = P((5.5, -1.5, 0), rotz=1.8, expr="scream")
    run(g, 1, ks - 4, period=6)
    keys(g.root, "location", [(1, (5.5, -1.5, 0)), (ks - 4, (3.4, 1.4, 0))], 'LINEAR')
    fly(g.root, ks - 4, ks + 8, (3.4, 1.4, 0), (1.75, 1.65, 0.6), h=1.6, spin=(0, 0, 0), steps=6)
    keys(g.root, "rotation_euler", [(1, (0, 0, 1.8)), (ks + 8, (0, 0, 1.8)), (ks + 11, (0, 0, -math.pi / 2))])
    arms_up(g, ks - 4, 2.6)
    set_expr(g, "happy", ks + 9); set_expr(s, "shock", ks + 8)
    c, t = camera(28)
    cam_move(c, t, [(1, N, (2.0, -7.5, 2.4), (1.2, -3.6, 2.3), (3.5, 0.5, 1.0), (1.5, 2.0, 1.5))])

def L9(N):  # La slitta decolla. Babbo Natale ti fissa.
    night(sky="#101a3d"); stars(); moon((12, 60, 22), 4); snow_ground("#dfe9f5"); night_town(30)
    sl, dl = sleigh((0, 0, 0), rotz=math.pi)
    s = SANTA((0, 0, 0), expr="neutral"); s.root.parent = sl; sit(s, 0.6); s.root.location = (-0.3, 0.55, 0.35)
    g = P((0, 0, 0), expr="happy"); g.root.parent = sl; sit(g, 0.6); g.root.location = (0.35, 0.55, 0.35)
    kd = W("decolla"); kf = W("fissa"); kb = W("Babbo")
    keys(sl, "location", [(1, (0, 0, 0)), (kd, (0, 0, 0)), (kd + 30, (0, 12, 6)), (N, (0, 22, 9))])
    keys(sl, "rotation_euler", [(kd, (0, 0, math.pi)), (kd + 8, (-0.3, 0, math.pi)), (kd + 30, (-0.1, 0, math.pi))])
    for d in dl: gallop(d, 1, N, period=8)
    keys(s.head, "rotation_euler", [(kb - 2, (0, 0, 0)), (kb + 3, (0, 0, 0.45))])
    set_expr(s, "annoyed", kf)
    c, t = camera(30)
    cam_move(c, t, [(1, N, (-3.5, -6.0, 1.5), (-3.0, 2.0, 4.0), (0, 0, 1.0), (0, 13, 6.5))])
    c2, t2 = camera(30)
    c2.parent = sl; t2.parent = sl
    c2.location = (0.45, -1.9, 2.25); t2.location = (-0.1, 0.55, 2.0)
    sc = bpy.context.scene
    m1 = sc.timeline_markers.new("a", frame=1); m1.camera = c
    m2 = sc.timeline_markers.new("b", frame=kb - 2); m2.camera = c2
    sc.camera = c

def flying_sleigh_scene(N, s_expr="annoyed", p_expr="happy", tilt=None):
    night(sky="#101a3d"); stars(); moon((-14, 70, 26), 4)
    for (x, y, z, sc) in [(-10, 40, 4, 3), (14, 50, 8, 4), (0, 60, -4, 5)]: cloud((x, y, z), sc)
    root = empty((0, 0, 0), name="flight")
    sl, dl = sleigh((0, 0, 0), rotz=0.0)
    sl.parent = root
    s = SANTA((0, 0, 0), expr=s_expr); s.root.parent = sl; sit(s, 0.6); s.root.location = (-0.35, 0.55, 0.35)
    g = P((0, 0, 0), expr=p_expr); g.root.parent = sl; sit(g, 0.6); g.root.location = (0.35, 0.55, 0.35)
    wobble(root, "location", 2, 1, N, 0.15, 24, base=0)
    for d in dl: gallop(d, 1, N, period=8)
    return root, sl, dl, s, g

def L10(N):  # Ti offre un biscotto. Ma vaffanculo!
    root, sl, dl, s, g = flying_sleigh_scene(N, s_expr="happy")
    kb = W("biscotto"); kv = W("vaffanculo")
    keys(s.head, "rotation_euler", [(1, (0, 0, 0.9))])
    pose_arm(s, 1, 1, rx=0.3); pose_arm(s, 1, kb - 4, rx=1.4, rz=-0.9)
    ck = cookie((0, -0.05, -0.62), s.arms[1], s=1.6)
    set_expr(g, "angry", kv - 3)
    pose_arm(g, 0, kv - 2, rx=1.6, rz=1.2); pose_arm(g, 0, kv + 2, rx=1.4, rz=-0.6)
    vis(ck, kv + 1, False)
    ck2 = cookie((0, 0, 0), s=1.6); vis(ck2, 1, False, start_hidden=True); vis(ck2, kv + 1, True)
    fly(ck2, kv + 1, kv + 22, (0, -0.1, 1.9), (-6, -4, 4), h=1.5, spin=(8, 6, 3), steps=6)
    set_expr(s, "shock", kv + 2)
    c, t = camera(30)
    cam_move(c, t, [(1, kv - 4, (0.2, -2.2, 2.0), (0.1, -2.0, 2.0), (-0.1, 0.55, 1.75), (-0.1, 0.55, 1.75)),
                    (kv - 3, N, (1.3, -1.6, 2.0), (1.4, -1.5, 2.0), (0.3, 0.55, 1.9), (0.3, 0.55, 1.9))])
    shake(c, kv, kv + 8, 0.05)

def L11(N):  # Le renne si spaventano. Precipitate!
    root, sl, dl, s, g = flying_sleigh_scene(N, s_expr="shock", p_expr="shock")
    root.animation_data_clear()
    ks = W("spaventano"); kp = W("Precipitate")
    for d in dl:
        legs, hd = EXTRA[d.name]
        keys(hd, "rotation_euler", [(ks - 2, (0, 0, 0)), (ks + 2, (0.5, 0, 0.6)), (ks + 6, (0.5, 0, -0.6)), (ks + 10, (0.5, 0, 0.6))])
        keys(d, "location", [(ks, tuple(d.location)), (ks + 4, (d.location.x, d.location.y, d.location.z + 0.4))])
    keys(root, "rotation_euler", [(kp - 2, (0, 0, 0)), (kp + 8, (0.6, 0.3, 0.4)), (N, (0.9, 1.6, 2.4))])
    keys(root, "location", [(kp - 2, (0, 0, 0)), (N, (0, -3, -14))])
    smoke((0, 1.2, 1.0), kp, N, n=8, parent=sl, s=1.2)
    set_expr(g, "scream", kp); set_expr(s, "scream", kp)
    arms_up(g, kp + 2, 2.6); arms_up(s, kp + 2, 2.6)
    fol = empty((0, 0, 0), name="follow")
    keys(fol, "location", [(kp - 2, (0, 0, 0)), (N, (0, -3, -14))])
    c, t = camera(28); c.parent = fol; t.parent = fol
    keys(c, "location", [(1, (-3.2, -5.5, 2.4)), (kp - 1, (-3.0, -5.2, 2.4)), (N, (-4.5, -6.5, 4.5))])
    t.location = (0, -0.8, 0.9)
    shake(c, kp, N, 0.06)

def L12(N):  # Atterri al Polo Nord. Silenzio. Pace.
    reset(sky="#0f1a3a", sky_strength=0.6, amb="#7f9cff"); set_amb(0.5); sun(energy=1.2, color="#c7d6ff", rot=(0.9, 0.1, -0.4))
    stars(); snow_ground("#eaf2f8")
    for (x, y, s) in [(-6, 8, 1.2), (7, 10, 1.5), (-10, 14, 1.4)]: igloo((x, y, 0), s)
    pole_sign((-2.2, 2.0, 0))
    sl, dl = sleigh((3.0, 3.5, 0), rotz=0.6)
    sl.rotation_euler = (0.3, 0.5, 0.6)
    ka = W("Atterri"); kn = W("Nord"); ks = W("Silenzio")
    g = P((0, 0, 0), expr="shock")
    fly(g.root, 1, ka + 8, (6, -2, 9), (0.3, 0.8, 0.0), h=0.5, spin=(4, 2, 0), steps=6)
    g.root.rotation_euler = (0, 0, 0)
    keys(g.root, "rotation_euler", [(ka + 8, (-math.pi / 2, 0, 0))])
    keys(g.root, "location", [(ka + 8, (0.3, 0.8, 0.25))])
    pose_leg(g, 0, ka + 10, rx=0.0); pose_leg(g, 1, ka + 10, rx=0.0)
    arms_up(g, ka + 10, 1.4)
    dust((0.3, 0.8, 0.3), ka + 8, ka + 30, n=10, r1=2.2)
    set_expr(g, "happy", ks)
    c, t = camera(30)
    cam_move(c, t, [(1, kn, (-1.0, -7.0, 2.2), (-0.7, -6.6, 2.0), (0.3, 0.8, 1.0), (0.3, 0.8, 0.5)),
                    (kn + 1, N, (0.6, -0.4, 3.4), (0.5, -0.1, 3.0), (0.3, 1.2, 0.2), (0.3, 1.2, 0.2))])
    shake(c, ka + 8, ka + 16, 0.1)

def L13(N):  # Gli elfi ti portano a tavola.
    reset(sky="#0f1a3a", sky_strength=0.6, amb="#7f9cff"); set_amb(0.5); sun(energy=1.2, color="#c7d6ff", rot=(0.9, 0.1, -0.4))
    stars(); snow_ground("#eaf2f8")
    cabin((0, 8, 0), s=1.4, rotz=0)
    for (x, y, s) in [(-7, 10, 1.2), (8, 12, 1.5)]: igloo((x, y, 0), s)
    carry = empty((0, 0, 0), name="carry")
    elves = []
    for k, (x, y) in enumerate([(-0.35, -0.6), (0.35, -0.6), (-0.35, 0.6), (0.35, 0.6)]):
        e = ELF((x, y, 0), rotz=math.pi, col=["#27ae60", "#e74c3c"][k % 2]); e.root.parent = carry; elves.append(e)
        arms_up(e, 1, 0.3)
        run(e, 1, N, period=6, arms=False)
    g = P((0, 0, 1.55), expr="shock"); g.root.parent = carry
    g.root.rotation_euler = (-math.pi / 2, 0, math.pi / 2); g.root.location = (0.0, 0.0, 1.45)
    keys(carry, "location", [(1, (0, -3.0, 0)), (N, (0, 5.0, 0))], 'LINEAR')
    keys(carry, "rotation_euler", [(1, (0, 0, 0))])
    kt = W("tavola")
    set_expr(g, "annoyed", kt)
    c, t = camera(30)
    cam_move(c, t, [(1, N, (3.6, -6.5, 2.2), (2.6, -1.0, 2.4), (0, -3.0, 1.2), (0, 5.0, 1.4))])

def L14(N):  # C'è la nonna degli elfi. Con le lasagne. Porca troia!
    reset(sky="#1b2a5a"); point((0, -1, 3.5), 600, "#ffd9a0", 1.0); sun(energy=1.5, color="#ffd9a0")
    elf_room()
    table((0, 1.0, 0), w=2.6, d=1.1, h=0.55, cloth="#27ae60")
    g = P((0, 2.0, 0), expr="neutral"); sit(g, 0.38)
    pose_arm(g, 0, 1, rx=1.0, rz=0.25); pose_arm(g, 1, 1, rx=1.0, rz=-0.25)
    for k, (x, rz) in enumerate([(-1.0, 0.3), (1.0, -0.3)]):
        e = ELF((x, 1.9, 0), rotz=rz, expr="happy", col=["#27ae60", "#e74c3c"][k]); sit(e, 0.3)
    kn = W("nonna"); kl = W("lasagne"); kp = W("Porca")
    n = NONNA_ELFO((-3.2, 0.6, 0), rotz=-1.3, expr="happy")
    keys(n.root, "location", [(kn - 4, (-3.2, 0.6, 0)), (kn + 14, (-1.1, 0.8, 0))])
    run(n, kn - 4, kn + 14, period=6, arms=False)
    keys(n.root, "rotation_euler", [(kn + 14, (0, 0, -1.3)), (kn + 18, (0, 0, -0.4))])
    pose_arm(n, 0, 1, rx=2.7, rz=0.2); pose_arm(n, 1, 1, rx=2.7, rz=-0.2)
    las = lasagna((0, -0.3, 2.75), n.body, s=1.3)
    keys(las, "scale", [(kl - 2, (1.3,) * 3), (kl + 6, (2.2,) * 3)])
    set_expr(g, "shock", kn + 6); set_expr(g, "scream", kp)
    keys(g.body, "location", [(kp - 1, tuple(g.body.location)), (kp + 4, (0, 0, 0.0))])
    for l in g.legs: keys(l, "rotation_euler", [(kp - 1, tuple(l.rotation_euler)), (kp + 4, (0, 0, 0))])
    arms_up(g, kp + 4, 2.5)
    c, t = camera(30)
    cam_move(c, t, [(1, kn + 6, (-0.4, -3.3, 2.0), (-0.6, -3.0, 2.0), (-0.8, 1.2, 1.2), (-1.2, 1.0, 1.2)),
                    (kn + 7, kp - 1, (-0.4, -2.2, 1.4), (-0.5, -2.0, 1.5), (-1.1, 0.8, 1.6), (-1.1, 0.8, 1.9)),
                    (kp, N, (0.1, -0.1, 2.3), (0.1, 0.2, 2.4), (0, 2.0, 2.15), (0, 2.0, 2.25))])
    shake(c, kp, N, 0.1)

def L15(N):  # Rubi la slitta e torni a casa.
    night(sky="#101a3d"); stars(); moon((10, 70, 20), 5)
    snow_ground("#dfe9f5")
    root = empty((0, 0, 0), name="flight")
    sl, dl = sleigh((0, 0, 0), rotz=0.0); sl.parent = root
    g = P((0, 0, 0), expr="angry"); g.root.parent = sl; sit(g, 0.6); g.root.location = (0, 0.55, 0.35)
    pose_arm(g, 0, 1, rx=1.5, rz=0.2); pose_arm(g, 1, 1, rx=1.5, rz=-0.2)
    for d in dl: gallop(d, 1, N, period=6)
    kc = W("casa")
    set_expr(g, "laugh", kc)
    keys(root, "location", [(1, (0, 30, 8)), (N, (0, -20, 8))], 'LINEAR')
    keys(root, "rotation_euler", [(1, (0, 0, 0))])
    night_town(-10, seed=4)
    for (x, y, sc) in [(-8, 5, 3), (9, -5, 3.5), (0, -25, 4)]: cloud((x, y, 12), sc)
    c, t = camera(30)
    # la camera segue la slitta da davanti-lato
    c.parent = root; t.parent = root
    c.location = (2.6, -4.8, 2.2); t.location = (0, 0.4, 1.2)
    wobble(root, "location", 2, 1, N, 0.3, 20, base=None)

def L16(N):  # Sfondi il tetto. Atterri sulla tavola.
    reset(sky="#ffe7c2"); sun(color="#fff1d6")
    D = dining(p_expr="happy")
    g = D["p"]; vis(g.root, 1, False)   # il tuo posto è vuoto
    n, z, a = D["nonna"], D["zio"], D["zia"]
    kt = W("tetto"); ka = W("Atterri"); kv = W("tavola")
    sl, dl = sleigh((0, 1.0, 7.5), rotz=0.0, deer=0)
    sl.scale = (0.75,) * 3
    me = P((0, 0, 0), expr="scream"); me.root.parent = sl; sit(me, 0.6); me.root.location = (0, 0.55, 0.35)
    arms_up(me, 1, 2.6)
    keys(sl, "location", [(1, (0, 1.0, 7.5)), (kt, (0, 1.0, 5.2)), (ka + 4, (0, 1.0, 0.85))], 'LINEAR')
    keys(sl, "rotation_euler", [(1, (0.5, 0.2, 0.3)), (ka + 4, (0.05, 0, 0.1)), (ka + 7, (0, 0, 0))])
    stock_roof_hole((0, 1.0, 5.0), kt, N)
    dust((0, 1.0, 1.0), ka + 4, N, n=10, r1=2.4)
    for k in range(10):   # cibo che vola
        o = ico((0, 1, 0.9), 0.1, ["#f5b041", "#c0392b", "#b9651b"][k % 3], sub=1)
        fly(o, ka + 4, ka + 20, (random.uniform(-0.5, 0.5), 1.0, 0.9), (random.uniform(-3, 3), random.uniform(-1.5, 2.5), 0.05), h=1.5, spin=(5, 3, 1), steps=5)
    for x in (n, z, a): set_expr(x, "shock", kt + 2)
    set_expr(me, "shock", ka + 6)
    c, t = camera(28)
    cam_move(c, t, [(1, N, (0.3, -4.6, 2.4), (0.3, -4.4, 2.2), (0, 1.0, 2.6), (0, 1.0, 1.4))])
    shake(c, ka + 4, ka + 14, 0.12)

def wreck_table(D):
    g = D["p"]; vis(g.root, 1, False)
    sl, dl = sleigh((0, 1.0, 0.85), rotz=0.1, deer=0); sl.scale = (0.75,) * 3
    me = P((0, 0, 0), expr="shock"); me.root.parent = sl; sit(me, 0.6); me.root.location = (0, 0.55, 0.35)
    for k in range(10):
        ico((random.uniform(-2.5, 2.5), random.uniform(0.2, 2.6), 0.03), random.uniform(0.1, 0.25), ["#7b241c", "#ffffff", "#f5b041"][k % 3], sub=1, scale=(1, 1, 0.4))
    return me, sl

def L17(N):  # Tutti zitti. La nonna sorride.
    reset(sky="#ffe7c2"); sun(color="#fff1d6")
    D = dining(); n, z, a = D["nonna"], D["zio"], D["zia"]
    random.seed(17); me, sl = wreck_table(D)
    for x in (n, z, a): set_expr(x, "shock", 1)
    pose_arm(me, 0, 1, rx=0.4, rz=0.5); pose_arm(me, 1, 1, rx=0.4, rz=-0.5)
    kn = W("nonna"); ks = W("sorride")
    keys(n.root, "rotation_euler", [(kn, (0, 0, 0.75)), (kn + 5, (0, 0, 0.3))])
    set_expr(n, "happy", ks)
    c, t = camera(30)
    cam_move(c, t, [(1, kn - 1, (0.6, -5.0, 2.3), (0.5, -4.8, 2.3), (0.3, 1.4, 1.5), (0.3, 1.4, 1.5)),
                    (kn, N, (-0.6, 0.0, 2.0), (-0.65, 0.3, 2.0), (-1.0, 1.85, 1.85), (-1.0, 1.85, 1.85))])

def L18(N):  # Sei in ritardo. Mangia, che si fredda!
    reset(sky="#ffe7c2"); sun(color="#fff1d6")
    D = dining(); n = D["nonna"]
    random.seed(18); me, sl = wreck_table(D)
    km = W("Mangia"); kf = W("fredda")
    set_expr(n, "angry", 1); talk_head(n, 1, N, 0.08, 6)
    for k in range(3):
        pose_arm(n, 1, 2 + k * 8, rx=2.4, rz=-0.5); pose_arm(n, 1, 6 + k * 8, rx=2.4, rz=-0.1)
    pose_arm(n, 0, km - 4, rx=0.3); pose_arm(n, 0, km + 2, rx=1.5, rz=0.6)
    pl = plate((0, 0, 0)); pile = food_pile((0, 0, 0.03), pl)
    keys(pl, "location", [(1, (-1.4, 1.0, 0.82)), (km - 2, (-1.4, 1.0, 0.82)), (km + 6, (-0.15, 0.6, 0.86))])
    keys(pile, "scale", [(km + 6, (1.0,) * 3), (kf, (2.6,) * 3), (N, (3.0,) * 3)])
    set_expr(n, "happy", kf)
    set_expr(me, "annoyed", km + 6)
    c, t = camera(30)
    cam_move(c, t, [(1, km - 1, (-0.1, 0.75, 1.95), (-0.15, 0.85, 1.95), (-1.0, 1.85, 1.8), (-1.0, 1.85, 1.8)),
                    (km, N, (0.3, -2.4, 2.0), (0.2, -2.1, 2.0), (-0.1, 1.0, 1.3), (-0.1, 1.0, 1.4))])

def L19(N):  # Pranzo di Santo Stefano. La nonna ti riempie il piatto.
    reset(sky="#ffe7c2"); sun(color="#fff1d6")
    D = dining(cal="26 DIC", p_expr="annoyed"); g, n = D["p"], D["nonna"]
    ks = W("Stefano"); kr = W("riempie"); kp = W("piatto")
    pile = food_pile((0, 1.35, 0.83))
    keys(pile, "scale", [(1, (0.6,) * 3), (kr, (1.0,) * 3), (kp, (2.4,) * 3), (N, (3.6,) * 3)])
    lad = ladle(n, 1, 1); ladle_scoops(n, 1, 2, N, period=9)
    set_expr(g, "shock", kp)
    c, t = camera(30)
    cam_move(c, t, [(1, ks + 4, (-1.4, 0.4, 3.0), (-1.3, 0.6, 2.9), (-1.2, 2.95, 2.75), (-1.2, 2.95, 2.75)),   # calendario
                    (ks + 5, N, (0.3, -3.0, 2.4), (0.2, -2.0, 2.2), (0, 1.5, 1.4), (0, 1.8, 1.7))])


def L20(N):  # Porco Dio! Vi ho già detto che la ragazza non ce l'ho!
    reset(sky="#ffe7c2"); sun(color="#fff1d6")
    D = dining(p_expr="angry", nonna=False); g, z, a = D["p"], D["zio"], D["zia"]
    kv = W("Vi"); kr = W("ragazza"); kn = W("NON")
    # ti alzi di scatto
    keys(g.body, "location", [(1, tuple(g.body.location)), (4, (0, 0, 0.0))])
    for l in g.legs: keys(l, "rotation_euler", [(1, tuple(l.rotation_euler)), (4, (0, 0, 0))])
    set_expr(g, "scream", 2); arms_up(g, 5, 2.5)
    pose_arm(g, 1, kv - 2, rx=0.2, ry=-2.5); pose_arm(g, 1, kv + 3, rx=1.6, rz=0.9)   # dito puntato sugli zii
    pose_arm(g, 0, kv - 2, rx=0.2, ry=2.5); pose_arm(g, 0, kv + 3, rx=0.3, ry=0.4)
    set_expr(g, "angry", kv)
    # pugni sul tavolo su NON CE L'HO
    pose_arm(g, 0, kn - 3, rx=2.6, rz=0); pose_arm(g, 1, kn - 3, rx=2.6, rz=0)
    pose_arm(g, 0, kn + 1, rx=1.0, rz=0); pose_arm(g, 1, kn + 1, rx=1.0, rz=0)
    set_expr(g, "scream", kn)
    pile = food_pile((0, 1.35, 0.83))
    keys(pile, "location", [(kn, (0, 1.35, 0.83)), (kn + 5, (0, 1.2, 1.6)), (kn + 11, (0, 1.35, 0.83))])
    for q in (z, a):
        set_expr(q, "shock", 6)
        keys(q.root, "scale", [(5, (1, 1, 1)), (12, (0.85, 0.85, 0.85))])
    sweat(z, 8, N); sweat(a, 8, N, seed=3)
    c, t = camera(32)
    cam_move(c, t, [(1, kv - 1, (0.0, -0.3, 2.45), (0.0, -0.05, 2.55), (0, 2.05, 2.2), (0, 2.05, 2.3)),     # urlo in faccia
                    (kv, kn - 1, (1.0, -3.1, 2.4), (1.2, -2.8, 2.5), (1.2, 1.9, 1.7), (1.3, 1.9, 1.7)),     # tutta la tavola
                    (kn, N, (0.0, -0.1, 2.4), (0.0, 0.25, 2.45), (0, 2.05, 2.2), (0, 2.05, 2.25))])  # di nuovo in faccia
    shake(c, 1, kv - 1, 0.1); shake(c, kn, N, 0.12)

SHOTS = {i: globals()[f"L{i}"] for i in range(21)}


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
