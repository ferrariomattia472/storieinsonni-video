"""Scene del video 'Il vicino col trapano'. Uso: python3 shots.py <riga> [still|anim] [frames] [f1,f2]"""
import sys, json, math, random
sys.path.insert(0, '/home/claude/vicino')
from lib3d import *
from mathutils import Vector
from lib3d import _fcurves

BASE = "/home/claude/vicino"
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
def L0(N):  # Domenica, sette del mattino. Il vicino trapana.
    reset(sky="#ffd8a8"); sun(color="#ffe2b8"); bedroom()
    g = P((0, 0.6, 0.9), expr="happy"); lie(g)
    k0 = int(N * 0.55)
    keys(g.root, "rotation_euler", [(k0, (-math.pi / 2, 0, 0)), (k0 + 6, (0, 0, 0))])
    keys(g.root, "location", [(k0, (0, 0.6, 0.9)), (k0 + 6, (0, 1.9, 0.0))])
    keys(g.body, "location", [(k0, (0, 0, 0)), (k0 + 6, (0, 0, -0.05))])
    for l in g.legs: keys(l, "rotation_euler", [(k0, (0, 0, 0)), (k0 + 6, (-math.pi / 2 * 0.95, 0, 0))])
    set_expr(g, "shock", k0 + 3)
    wall_bit(1.3, 1.7, k0 - 4, N, seed=1)
    c, t = camera(30)
    cam_move(c, t, [(1, N, (0.4, -2.9, 2.8), (0.5, -2.4, 2.6), (0.3, 1.8, 1.2), (0.6, 2.2, 1.5))])
    shake(c, k0, k0 + 10, 0.06)

def L1(N):  # Batti sul muro. Lui trapana più forte.
    reset(sky="#ffd8a8"); sun(color="#ffe2b8"); bedroom()
    g = P((0.6, 2.3, 0), rotz=math.pi * 0.8, expr="angry")
    k = 2
    for i in range(4):
        pose_arm(g, 1, k, rx=1.2, ry=0, rz=0); pose_arm(g, 1, k + 3, rx=2.4, rz=-0.3); k += 7
    pose_arm(g, 1, k, rx=0.1)
    k0 = int(N * 0.5)
    for j, (x, z) in enumerate([(1.4, 2.0), (2.0, 1.4), (1.1, 1.15), (2.3, 2.3)]):
        wall_bit(x, z, k0 + j * 3, N, seed=j + 2)
    set_expr(g, "shock", k0 + 3)
    c, t = camera(30)
    cam_move(c, t, [(1, N, (-0.9, -1.6, 1.9), (-0.8, -1.2, 1.9), (1.2, 2.4, 1.6), (1.5, 2.6, 1.7))])
    shake(c, k0, N, 0.04)

def L2(N):  # Ti metti i tappi. Lo senti nei sogni.
    reset(sky="#ffd8a8"); sun(color="#ffe2b8"); bedroom()
    g = P((0, 0.6, 0.9), expr="happy"); lie(g)
    tappi(g)
    k0 = int(N * 0.4)
    bub = empty((0.2, 1.6, 2.9), name="bubble")
    for (x, z, r) in [(0, 0, 0.75), (0.65, 0.1, 0.55), (-0.65, 0.1, 0.55), (0.2, 0.5, 0.55), (-0.3, -0.35, 0.5), (0.4, -0.35, 0.5)]:
        ico((x, 0.3, z), r, "#ffffff", bub, sub=2, scale=(1, 0.4, 1), emit=0.4)
    for k, (x, z, r) in enumerate([(0.0, -1.0, 0.13), (0.05, -1.35, 0.08)]):
        ico((x, 0.3, z), r, "#ffffff", bub, sub=1, emit=0.4)
    d = drill((0, 0.0, 0.05), bub, s=1.3, rot=(0, 0, 0.6), spin_rng=(1, N))
    wobble(d, "location", 0, k0, N, 0.04, 3, base=0)
    vn = VICINO((0.95, 0.0, -0.5), rotz=-0.3, expr="laugh"); vn.root.parent = bub; vn.root.scale = (0.32,) * 3
    keys(bub, "scale", [(k0 - 1, (0.001,) * 3), (k0 + 6, (1, 1, 1))])
    set_expr(g, "scream", k0 + 8)
    c, t = camera(30)
    cam_move(c, t, [(1, N, (0.6, -3.2, 3.6), (0.5, -2.8, 3.6), (0.1, 1.4, 1.8), (0.1, 1.4, 2.0))])

def L3(N):  # Vai a bussare. Ti apre con due trapani.
    reset(); sun(); hallway(wall="#95a5a6")
    door = box((0, 3.0, 1.3), (1.4, 0.1, 2.5), "#6e4424")
    k0 = int(N * 0.42)
    keys(door, "location", [(k0, (0, 3.0, 1.3)), (k0 + 4, (0.7, 3.6, 1.3))])
    keys(door, "rotation_euler", [(k0, (0, 0, 0)), (k0 + 4, (0, 0, -1.4))])
    box((0, 3.6, 1.3), (1.4, 1.0, 2.6), "#2d3436")
    v = VICINO((0, 3.4, 0), rotz=0.0, expr="smug")
    hand_drill(v, 0, 1, s=1.0, spin_rng=(k0, N), rz=1.0, rx=1.2); hand_drill(v, 1, 1, s=1.0, spin_rng=(k0, N), col="#00b894", rz=-1.0, rx=1.2)
    g = P((-0.3, 1.1, 0), rotz=math.pi, expr="angry")
    for i in range(3):
        f = 2 + i * 6
        pose_arm(g, 0, f, rx=1.6); pose_arm(g, 0, f + 3, rx=1.2)
    set_expr(g, "shock", k0 + 3)
    c, t = camera(30)
    cam_move(c, t, [(1, k0, (-1.4, -1.6, 2.0), (-1.2, -1.3, 2.0), (0, 2.8, 1.5), (0, 2.8, 1.5)),
                    (k0 + 1, N, (0.4, 0.1, 1.9), (0.4, 0.4, 1.9), (0, 3.4, 1.5), (0, 3.4, 1.5))])

def L4(N):  # Gli rubi il trapano. Ne tira fuori un altro.
    reset(); sun(); hallway(wall="#95a5a6")
    box((0, 3.6, 1.3), (1.4, 1.0, 2.6), "#2d3436")
    v = VICINO((0, 2.6, 0), rotz=0.0, expr="smug")
    g = P((-0.8, 1.3, 0), rotz=math.pi * 0.85, expr="smug")
    k0 = int(N * 0.15); k1 = int(N * 0.55)
    # tu prendi il trapano
    d = hand_drill(g, 1, k0 + 2, s=1.0, spin_rng=(k0, N))
    vis(d, 1, False, start_hidden=True); vis(d, k0 + 2, True)
    pose_arm(g, 1, 1, rx=0.5, rz=0.4)
    pose_arm(v, 0, 1, rx=1.3, rz=0.3); pose_arm(v, 0, k0 + 2, rx=0.1)
    d0 = drill((0, -0.05, -0.62), v.arms[0], rot=(math.pi / 2, 0, 0)); vis(d0, k0 + 2, False)
    # il vicino ne tira fuori un altro da dietro la schiena
    pose_arm(v, 1, k1 - 4, rx=-0.6); pose_arm(v, 1, k1 + 3, rx=1.5, rz=-0.3)
    d2 = drill((0, -0.05, -0.62), v.arms[1], rot=(math.pi / 2, 0, 0), col="#e84393", spin_rng=(k1, N))
    vis(d2, 1, False, start_hidden=True); vis(d2, k1, True)
    set_expr(v, "laugh", k1 + 2); set_expr(g, "shock", k1 + 4)
    c, t = camera(30)
    cam_move(c, t, [(1, N, (0.8, -2.4, 1.9), (0.6, -2.0, 1.9), (-0.3, 2.0, 1.5), (-0.3, 2.0, 1.5))])

def L5(N):  # Chiami l'amministratore. Trapana anche lui.
    reset(); sun(); hallway(wall="#95a5a6")
    a = ADMIN((0.7, 1.6, 0), rotz=-0.4, expr="neutral")
    g = P((-0.8, 1.2, 0), rotz=0.5, expr="annoyed")
    hold_phone_front(g, 0)
    k0 = int(N * 0.55)
    pose_arm(a, 0, 1, rx=0.2); pose_arm(a, 0, k0, rx=1.6, rz=0.6)
    d = drill((0, -0.05, -0.62), a.arms[0], rot=(math.pi / 2, 0, 0), col="#3498db", spin_rng=(k0, N))
    vis(d, 1, False, start_hidden=True); vis(d, k0, True)
    set_expr(a, "laugh", k0); set_expr(g, "shock", k0 + 4)
    box((0.2, 1.75, 1.8), (0.45, 0.06, 0.32), "#ffffff", a.body)  # cartellina
    sparks((1.9, 3.0, 2.0), k0 + 4, N, n=16, r=0.6, cols=("#d7ccc8", "#bcaaa4", "#efebe9"))
    c, t = camera(30)
    cam_move(c, t, [(1, N, (0, -2.8, 1.9), (0, -2.4, 1.9), (0, 1.4, 1.6), (0, 1.4, 1.6))])

def L6(N):  # Tutto il condominio trapana. Cazzo.
    reset(); sun(); outdoor(ground="#bdc3c7", sky_objects=True)
    box((0, 6, 6), (12, 3, 12), "#f8c291", bevel=0.05)
    box((0, 6, 12.2), (12.4, 3.4, 0.4), "#b33939")
    rnd = random.Random(4)
    k0 = 2
    for r in range(4):
        for cc in range(4):
            x = -4.2 + cc * 2.8; z = 1.8 + r * 2.8
            box((x, 4.48, z), (1.6, 0.06, 1.5), "#2c3e50")
            box((x, 4.3, z - 0.8), (1.9, 0.5, 0.1), "#ecf0f1")
            h = guy((x, 4.7, z - 1.75), rotz=0, shirt=rnd.choice(["#e74c3c", "#9b59b6", "#f1c40f", "#1abc9c", "#3498db", "#ffffff"]),
                    hair=rnd.choice(["#2b1d16", "#f1c27d", "#e8e8e8", "#111111"]), hairstyle=rnd.choice(["spiky", "bob", "bald"]),
                    expr=rnd.choice(["laugh", "smug", "angry"]), skin=rnd.choice([SKIN, "#d9a066", "#8d5524"]), old=rnd.random() < 0.2)
            hand_drill(h, rnd.randint(0, 1), 1, s=1.0, spin_rng=(1, N), col=rnd.choice(["#f39c12", "#e84393", "#00b894", "#3498db"]))
            wobble(h.body, "location", 0, 1, N, 0.03, 3 + rnd.random(), base=0)
    g = P((0, -1.2, 0), rotz=math.pi, expr="shock")
    k1 = int(N * 0.72)
    keys(g.root, "rotation_euler", [(k1 - 2, (0, 0, math.pi)), (k1 + 2, (0, 0, 0))])
    set_expr(g, "scream", k1 + 2)
    c, t = camera(26)
    cam_move(c, t, [(1, k1, (0, -10, 2.0), (0, -9.0, 3.0), (0, 5, 6.5), (0, 5, 6.0)),
                    (k1 + 1, N, (0, -3.6, 1.9), (0, -3.3, 1.9), (0, -1.2, 1.7), (0, -1.2, 1.7))])
    shake(c, 1, N, 0.05)

def L7(N):  # Compri un martello pneumatico per vendetta.
    reset(sky="#ffd8a8"); sun(color="#ffe2b8"); bedroom()
    g = P((0, -0.2, 0), expr="angry")
    pose_arm(g, 0, 1, rx=0.9, rz=0.5); pose_arm(g, 1, 1, rx=0.9, rz=-0.5)
    j = jackhammer((0, -0.75, 1.02), s=1.0)
    k0 = int(N * 0.25)
    for o in (g.body, j):
        wobble(o, "location", 2, k0, N, 0.035, 2, base=o.location.z)
    sparks((0, -0.75, 0.05), k0, N, n=30, r=0.8, cols=("#d7ccc8", "#bcaaa4", "#e9c46a"))
    set_expr(g, "scream", k0)
    c, t = camera(30)
    cam_move(c, t, [(1, N, (0.9, -3.8, 1.4), (0.7, -3.3, 1.6), (0, -0.3, 1.2), (0, -0.3, 1.3))])
    shake(c, k0, N, 0.04)

def L8(N):  # Sfondi il pavimento. Atterri dalla vecchietta.
    reset(); sun(); living_room(wall="#f5b7b1", floor_a="#f9e79f", floor_b="#f7dc6f")
    box((2.2, 2.0, 0.35), (1.1, 1.0, 0.7), "#16a085", bevel=0.1)
    box((2.2, 2.45, 0.95), (1.1, 0.2, 0.9), "#16a085", bevel=0.1)
    v = VECCHIA((2.2, 1.95, 0), rotz=0.0, expr="shock"); sit(v, 0.65)
    k0 = int(N * 0.18); k1 = k0 + 9
    g = P((0, 0.6, 5.5), expr="scream")
    arms_up(g, 1, 2.4)
    keys(g.root, "location", [(k0, (0, 0.6, 5.5)), (k1, (0, 0.6, 0))], 'LINEAR')
    keys(g.root, "rotation_euler", [(k1, (0, 0, 0)), (k1 + 3, (0.0, 0, 0))])
    j = jackhammer((0.5, 0.0, 0.6), s=0.9, rot=(0, 1.3, 0))
    keys(j, "location", [(k0, (0.5, 0.2, 5.8)), (k1 + 2, (0.9, 0.2, 0.08))], 'LINEAR')
    debris((0, 0.6, 4.6), k0, N, n=16)
    dust((0, 0.6, 0.4), k1, N, n=12, r1=2.5)
    sit(g, 0.12); pose_arm(g, 0, k1 + 4, rx=0.3, ry=0.8); pose_arm(g, 1, k1 + 4, rx=0.3, ry=-0.8)
    set_expr(g, "shock", k1 + 2)
    c, t = camera(28)
    cam_move(c, t, [(1, N, (0.8, -4.2, 2.6), (0.8, -3.9, 2.4), (0.9, 1.0, 1.4), (0.9, 1.0, 1.2))])
    shake(c, k1, k1 + 10, 0.12)

def L9(N):  # La vecchietta tira fuori un trapano.
    reset(); sun(); living_room(wall="#f5b7b1", floor_a="#f9e79f", floor_b="#f7dc6f")
    v = VECCHIA((0.6, 1.2, 0), rotz=-0.35, expr="neutral")
    g = P((-0.8, 0.4, 0), rotz=0.7, expr="shock"); sit(g, 0.12)
    pose_arm(g, 0, 1, rx=0.3, ry=0.8); pose_arm(g, 1, 1, rx=0.3, ry=-0.8)
    k0 = int(N * 0.5)
    pose_arm(v, 0, 1, rx=-0.4); pose_arm(v, 0, k0, rx=1.5, rz=0.4)
    d = drill((0, -0.05, -0.62), v.arms[0], rot=(math.pi / 2, 0, 0), col="#8e44ad", spin_rng=(k0, N), s=1.2)
    vis(d, 1, False, start_hidden=True); vis(d, k0, True)
    set_expr(v, "angry", k0); set_expr(g, "scream", k0 + 5)
    c, t = camera(32)
    cam_move(c, t, [(1, N, (0.2, -2.8, 1.6), (0.1, -2.4, 1.55), (-0.1, 0.9, 1.0), (-0.1, 0.9, 1.0))])

def L10(N):  # Scappi in strada. Trapanano pure i piccioni.
    reset(); sun(); street()
    for x in (-8, 0, 8): building((x, 5, 0), 4, 3, 7, ("#74b9ff", "#fab1a0", "#a29bfe")[int(x / 8) + 1])
    g = P((0, 6, 0), expr="scream")
    keys(g.root, "location", [(1, (0, 3.0, 0)), (N, (0, -0.5, 0))], 'LINEAR')
    run(g, 1, N, 8, 0.9, arms=False); arms_up(g, 1, 2.4)
    for k, (x, y) in enumerate([(-1.3, -1.6), (1.2, -1.4), (-0.6, -2.5), (0.7, -2.4), (-1.6, -0.2), (1.6, 0.0), (0.0, -3.0)]):
        p = pigeon((x, y, 0), rotz=math.atan2(-x, 4) * 0.5, f_spin=(1, N)); p.scale = (1.15,) * 3
        wobble(p, "location", 2, 1, N, 0.04, 6 + k % 3, base=0)
    c, t = camera(28)
    cam_move(c, t, [(1, N, (0, -5.2, 1.3), (0, -5.4, 1.3), (0, 1.0, 0.8), (0, -0.5, 1.0))])

def L11(N):  # Prendi il primo treno per la montagna.
    reset(sky="#87ceeb"); sun(); outdoor(ground="#7bc96f")
    mountains_bg(45)
    box((0, 2, 0.06), (300, 2.4, 0.12), "#7f8c8d")
    for x in range(-60, 60, 1): box((x, 2, 0.15), (0.2, 2.6, 0.08), "#6e4424")
    for y in (1.3, 2.7): box((0, y, 0.22), (300, 0.08, 0.08), "#bdc3c7")
    tr = empty((0, 2, 0), name="train")
    for k in range(4):
        box((-k * 4.6, 0, 1.6), (4.4, 2.4, 2.4), "#c0392b" if k else "#e74c3c", tr, bevel=0.2)
        box((-k * 4.6, 0, 2.9), (4.4, 2.0, 0.2), "#7f8c8d", tr)
        for w in range(3): box((-k * 4.6 - 1.3 + w * 1.3, -1.22, 2.0), (0.9, 0.05, 0.75), "#bfe6ff", tr, emit=0.3)
    box((2.3, 0, 1.6), (0.3, 2.2, 2.0), "#f1c40f", tr)
    g = P((-1.3, 2.6, 0.95), rotz=0, expr="happy"); g.root.parent = tr; g.root.location = (-0.0, 0.3, 0.6)
    g.root.scale = (0.8,) * 3
    keys(tr, "location", [(1, (-6, 2, 0)), (N, (14, 2, 0))], 'LINEAR')
    for k in range(6): pine((-20 + k * 8, -3 + (k % 2), 0), 1.2)
    c, t = camera(26)
    cam_move(c, t, [(1, N, (-4, -9, 2.4), (11, -9, 2.4), (-3, 2, 2.0), (12, 2, 2.0))])

def L12(N):  # Una baita sperduta. Silenzio totale.
    reset(sky="#a3d8f4"); sun(rot=(0.9, 0.1, 0.8)); outdoor(ground="#f0f3f4", sky_objects=True)
    mountains_bg(30)
    cabin((0, 4, 0))
    rnd = random.Random(1)
    for k in range(14):
        x = rnd.uniform(-12, 12); y = rnd.uniform(1, 12)
        if abs(x) < 3 and y < 7: continue
        pine((x, y, 0), rnd.uniform(1.0, 1.8))
    sm = empty((-1.0, 4.4, 3.8))
    smoke((0, 0, 0), 1, N, n=4, parent=sm, s=0.6)
    c, t = camera(28)
    cam_move(c, t, [(1, N, (2, -9, 3), (1, -7, 2.6), (0, 4, 2.2), (0, 4, 2.0))])

def cabin_room():
    for i in range(-5, 6):
        for j in range(-4, 5):
            box((i, j - 0.5, -0.05), (1, 1, 0.1), "#a0522d" if (i + j) % 2 else "#8b4513")
    for k in range(13): cyl((0, 3.1, 0.2 + k * 0.4), 0.2, 14, "#a0522d" if k % 2 else "#8b4513", seg=8, rot=(0, math.pi / 2, 0))
    for k in range(13): cyl((-4.6, 0, 0.2 + k * 0.4), 0.2, 10, "#a0522d" if k % 2 else "#8b4513", seg=8, rot=(math.pi / 2, 0, 0))
    window_frame((-2.5, 2.95, 2.4), 1.3, 1.1, sky="#a3d8f4")
    box((2.6, 2.8, 1.0), (1.2, 0.5, 2.0), "#5d4037")   # camino
    fire((2.6, 2.5, 0.2), 0.5, 1, 400)

def L13(N):  # Ti stendi sul letto. Finalmente.
    reset(sky="#a3d8f4", amb="#ffe0c0"); sun(color="#ffd8a8"); cabin_room()
    bed((0, 1.75, 0), blanket="#c0392b")
    g = P((0, 0.6, 0), expr="happy")
    k0 = int(N * 0.25)
    keys(g.root, "rotation_euler", [(k0, (0, 0, 0)), (k0 + 7, (-math.pi / 2, 0, 0))])
    keys(g.root, "location", [(k0, (0, 0.6, 0)), (k0 + 7, (0, 0.6, 0.9))])
    arms_up(g, k0 + 7, 2.8)
    zzz((0.3, 2.0, 1.6), k0 + 14, N)
    c, t = camera(30)
    cam_move(c, t, [(1, N, (0.5, -3.4, 3.3), (0.4, -3.0, 3.3), (0, 1.5, 1.2), (0, 1.5, 1.2))])

def L14(N):  # Toc toc toc. Un picchio sul tetto.
    reset(sky="#a3d8f4"); sun(rot=(0.9, 0.1, 0.8)); outdoor(ground="#f0f3f4")
    mountains_bg(30)
    cabin((0, 4, 0))
    rz = EXTRA["ridge"]
    woodpecker((0.6, 4.0, rz), rotz=0.0, f0=1, f1=N)
    sparks((0.6, 3.8, rz + 0.05), 1, N, n=24, r=0.6, cols=("#8b4513", "#a0522d", "#d4a373"))
    for x in (-6, 6): pine((x, 6, 0), 1.6)
    k0 = int(N * 0.42)
    c, t = camera(28)
    cam_move(c, t, [(1, k0, (0, -5, 3.0), (0, -4.6, 3.2), (0, 4, 2.6), (0, 4, 2.8)),
                    (k0 + 1, N, (0.9, 1.2, 3.8), (0.8, 1.6, 3.8), (0.6, 4.0, 3.7), (0.6, 4.0, 3.7))])

def L15(N):  # Gli tiri una pietra con la fionda. Lo manchi.
    reset(sky="#a3d8f4"); sun(rot=(0.9, 0.1, 0.8)); outdoor(ground="#f0f3f4")
    mountains_bg(30)
    cabin((0, 6, 0))
    rz = EXTRA["ridge"]
    woodpecker((0.6, 6.0, rz), f0=1, f1=N)
    g = P((-0.9, 0.5, 0), rotz=math.pi, expr="angry")
    pose_arm(g, 0, 1, rx=2.1, rz=-0.1); pose_arm(g, 1, 1, rx=2.0, rz=0.3)
    slingshot(g.arms[0])
    k0 = int(N * 0.5)
    pose_arm(g, 1, k0, rx=2.0, rz=0.3); pose_arm(g, 1, k0 + 2, rx=1.6, rz=-0.3)
    st = ico((0, 0, 0), 0.12, "#7f8c8d", sub=1)
    keys(st, "location", [(k0, (-0.9, 1.2, 2.3)), (k0 + 6, (1.4, 6.0, 4.4)), (N, (6, 22, 7))], 'LINEAR')
    set_expr(g, "shock", k0 + 7)
    c, t = camera(26)
    cam_move(c, t, [(1, N, (0.9, -3.4, 1.8), (0.8, -3.0, 1.9), (0.0, 5, 2.8), (0.0, 5, 3.0))])

def L16(N):  # Colpisci la diga. La diga si crepa.
    reset(sky="#a3d8f4"); sun(rot=(0.9, 0.1, 0.8)); outdoor(ground="#7bc96f")
    for x in (-18, 18): mountain((x, 18, 0), 12, 16, snow=False, col="#7f8c8d")
    box((0, 18, 5), (18, 3, 10), "#bdc3c7", bevel=0.2)
    box((0, 18, 10.1), (18.4, 3.2, 0.3), "#95a5a6")
    box((0, 30, 4.8), (40, 20, 9.6), "#1e90ff", emit=0.15)
    st = ico((0, 0, 0), 0.25, "#7f8c8d", sub=1)
    k0 = int(N * 0.25)
    keys(st, "location", [(1, (-3, -6, 6)), (k0, (0.5, 16.4, 6.5))], 'LINEAR')
    vis(st, k0 + 1, False)
    rnd = random.Random(3)
    p = Vector((0.5, 16.45, 6.5))
    for k in range(10):
        d = Vector((rnd.uniform(-1, 1), 0, rnd.uniform(-1, 0.6))).normalized() * rnd.uniform(1.2, 2.2)
        cr = rod(p, p + d, 0.08, "#2d3436")
        keys(cr, "scale", [(0, (0.001,) * 3), (k0 + 2 + k * 2, (0.001,) * 3), (k0 + 5 + k * 2, (1, 1, 1))])
        if k % 3 == 2: p = p + d
    for k in range(3):
        j = cyl((0.5 + (k - 1) * 1.5, 15.6, 5.0 - k * 0.8), 0.15, 1.6, "#74b9ff", rot=(math.pi / 2 + 0.6, 0, 0), emit=0.5)
        keys(j, "scale", [(0, (0.001,) * 3), (k0 + 14 + k * 3, (0.001,) * 3), (k0 + 18 + k * 3, (1, 1, 1))])
    g = P((0, 2, 0), rotz=math.pi, expr="shock")
    slingshot(g.arms[0]); pose_arm(g, 0, 1, rx=1.6)
    c, t = camera(26)
    cam_move(c, t, [(1, N, (2.5, -4, 1.8), (2.3, -2.5, 2.2), (0, 16, 6), (0.5, 16, 6.5))])
    shake(c, k0, k0 + 8, 0.08)

def L17(N):  # L'acqua si porta via tutta la valle.
    reset(sky="#a3d8f4"); sun(rot=(0.9, 0.1, 0.8)); outdoor(ground="#7bc96f")
    mountains_bg(40)
    cb = cabin((0, 4, 0))
    for k in range(10): pine((-14 + k * 3, 8 + (k % 3), 0), 1.4)
    w = empty((0, 0, 0), name="wave")
    box((0, 0, 3), (60, 14, 6), "#1e90ff", w, bevel=0.6, emit=0.15)
    for k in range(10): ico((-25 + k * 5.5, -7, 5.6), 1.4, "#ffffff", w, sub=1, emit=0.4)
    keys(w, "location", [(1, (0, 32, -1)), (N, (0, -4, 0))], 'LINEAR')
    k0 = int(N * 0.5)
    keys(cb, "location", [(k0, (0, 4, 0)), (N, (3, -10, 3.5))], 'LINEAR')
    keys(cb, "rotation_euler", [(k0, (0, 0, 0)), (N, (0.4, 0.3, 1.2))], 'LINEAR')
    c, t = camera(24)
    cam_move(c, t, [(1, N, (8, -18, 6), (6, -24, 8), (0, 6, 2), (0, 0, 2))])

def L18(N):  # Galleggi su una porta fino al mare.
    reset(sky="#87ceeb"); sun(); sea()
    r = door_raft((0, 0, 0.0))
    g = P((0, 0.0, 0.3), expr="annoyed"); g.root.parent = r; g.root.location = (0, -0.9, 0.12)
    g.root.rotation_euler = (-math.pi / 2, 0, 0)
    arms_up(g, 1, 2.8)
    wobble(r, "rotation_euler", 0, 1, N, 0.08, 20, base=0)
    wobble(r, "rotation_euler", 1, 1, N, 0.06, 26, base=0)
    keys(r, "location", [(1, (0, 0, 0.02)), (N, (0, 2.5, 0.02))], 'LINEAR')
    for (x, y) in [(-6, 25), (8, 35)]: cloud((x, 60, 15), 3)
    c, t = camera(28)
    cam_move(c, t, [(1, N, (2.5, -3.5, 2.6), (1.0, -2.4, 3.6), (0, 0.5, 0.2), (0, 2.5, 0.2))])

def L19(N):  # Ti ripescano su un'isola deserta.
    reset(sky="#87ceeb"); sun(); sea()
    island((0, 4, 0), r=5)
    b = empty((0, 0, 0), name="boat")
    box((0, 0, 0.3), (1.6, 4.0, 0.7), "#e67e22", b, bevel=0.2)
    box((0, 0, 0.7), (1.2, 3.6, 0.1), "#8e5a2b", b)
    fm = guy((0, 0.8, 0.7), rotz=0, shirt="#2980b9", pants="#f1c40f", hat="cap", beard="#ecf0f1", expr="happy", old=True); fm.root.parent = b; fm.root.location = (0, 0.8, 0.75)
    k0 = int(N * 0.35)
    g = P((0, -0.6, 0.75), expr="shock"); g.root.parent = b; g.root.location = (0, -0.6, 0.75)
    keys(b, "location", [(1, (-3.5, 0.4, 0)), (k0, (-1.5, 0.4, 0)), (N, (-6, -1, 0))], 'LINEAR')
    keys(b, "rotation_euler", [(1, (0, 0, -1.4)), (N, (0, 0, -1.4))])
    # ti butta sulla sabbia
    pose_arm(fm, 0, k0 - 3, rx=0.3); pose_arm(fm, 0, k0, rx=1.6)
    keys(g.root, "location", [(k0, (0, -0.6, 0.75)), (k0 + 8, (0.3, -3.8, 0.3))])
    keys(g.root, "rotation_euler", [(k0, (0, 0, 0)), (k0 + 8, (0, 0, 1.6))])
    splash((0, 2.0, 0.2), k0 + 8, k0 + 18)
    c, t = camera(26)
    cam_move(c, t, [(1, N, (3, -6, 3), (3, -5.2, 3.2), (0, 2.0, 0.6), (0, 2.5, 0.6))])

def L20(N):  # Nessun vicino per mille chilometri.
    reset(sky="#87ceeb"); sun(); sea()
    island((0, 0, 0), r=5)
    g = P((0, -0.5, 0.25), expr="happy"); arms_up(g, 1, 2.5)
    c, t = camera(30)
    cam_move(c, t, [(1, N, (0, -6, 2.5), (0, -40, 55), (0, 0, 1.4), (0, 0, 0))])

def L21(N):  # Ti costruisci una capanna. Paradiso.
    reset(sky="#ffb88c", amb="#ffe0c0"); sun(color="#ffd08a"); sea()
    island((0, 3, 0), r=5)
    hut((1.6, 4.0, 0.2), 1.2)
    k0 = int(N * 0.2)
    # amaca tra due palme
    for x in (-2.6, 0.0): cyl((x, 1.5, 1.0), 0.09, 2.0, "#8b6b4a", seg=6)
    ham = empty((-1.3, 1.5, 1.0), name="ham")
    box((0, 0, -0.1), (2.4, 0.8, 0.06), "#e74c3c", ham, bevel=0.02)
    g = P((0, 0, 0), expr="happy"); g.root.parent = ham
    g.root.rotation_euler = (-math.pi / 2, 0, math.pi / 2); g.root.location = (1.1, 0, 0.15)
    arms_up(g, 1, 2.9)
    wobble(ham, "rotation_euler", 0, 1, N, 0.12, 30, base=0)
    c, t = camera(28)
    cam_move(c, t, [(1, N, (-1.0, -4.8, 2.2), (-0.6, -4.2, 2.4), (-0.6, 2.0, 1.2), (-0.4, 2.0, 1.4))])

def L22(N):  # Ti svegli. Arriva una nave da crociera.
    reset(sky="#87ceeb"); sun(); sea()
    island((0, 3, 0), r=5)
    hut((1.6, 4.0, 0.2), 1.2)
    for x in (-2.6, 0.0): cyl((x, 1.5, 1.0), 0.09, 2.0, "#8b6b4a", seg=6)
    ham = empty((-1.3, 1.5, 1.0), name="ham")
    box((0, 0, -0.1), (2.4, 0.8, 0.06), "#e74c3c", ham, bevel=0.02)
    g = P((0, 0, 0), expr="happy"); g.root.parent = ham
    g.root.location = (1.1, 0, 0.15)
    k0 = int(N * 0.25); k1 = int(N * 0.45)
    keys(g.root, "rotation_euler", [(k0, (-math.pi / 2, 0, math.pi / 2)), (k0 + 5, (-0.3, 0, 0.0))])
    set_expr(g, "shock", k0 + 4)
    sh = cruise_ship((0, 0, 0), s=1.4)
    keys(sh, "location", [(1, (-40, -22, 0)), (N, (-8, -20, 0))], 'LINEAR')
    keys(sh, "rotation_euler", [(1, (0, 0, 0.0)), (N, (0, 0, 0.0))])
    c, t = camera(28)
    cam_move(c, t, [(1, k1, (-1.0, -3.6, 2.2), (-0.8, -3.2, 2.2), (-0.4, 1.5, 1.4), (-0.4, 1.5, 1.4)),
                    (k1 + 1, N, (4, -8, 2.5), (4, -8.5, 2.7), (-12, -20, 3), (-9, -20, 3.5))])

def L23(N):  # Ti costruiscono un resort accanto.
    reset(sky="#87ceeb"); sun(); sea()
    island((0, 3, 0), r=5)
    island((9, 6, 0), r=7, palms=False)
    hut((0.5, 3.5, 0.2), 1.2)
    g = P((-1.0, 1.6, 0.25), rotz=-0.9, expr="shock")
    rnd = random.Random(2)
    for k in range(4):
        x = 6 + k * 2.6; h = 3 + k * 1.6
        b = building((x, 7 + (k % 2), 0), 2.2, 2.2, h, ("#ffffff", "#ffeaa7", "#81ecec", "#fab1a0")[k], win="#74b9ff")
        f = 2 + k * int(N / 6)
        keys(b, "scale", [(f, (1, 1, 0.001)), (f + 10, (1, 1, 1))])
    crane((13, 10, 0), h=12)
    c, t = camera(26)
    cam_move(c, t, [(1, N, (-4, -6, 2.4), (-3.5, -5.6, 2.8), (4, 6, 3.0), (6, 6, 4.0))])

def L24(N):  # I lavori iniziano alle sette del mattino.
    reset(sky="#ffb88c", amb="#ffe0c0"); sun(color="#ffd08a"); sea()
    island((0, 3, 0), r=5)
    island((8, 6, 0), r=7, palms=False)
    hut((0.5, 3.5, 0.2), 1.2)
    for k in range(4):
        building((5 + k * 2.6, 7 + (k % 2), 0), 2.2, 2.2, 3 + k * 1.6, ("#ffffff", "#ffeaa7", "#81ecec", "#fab1a0")[k], win="#74b9ff")
    crane((12, 10, 0), h=12)
    clock((3.6, 3.5, 2.4), s=3.0)
    rnd = random.Random(5)
    for k in range(4):
        w = guy((3.2 + k * 0.9, 1.5 + (k % 2) * 0.6, 0.2), rotz=-0.4, shirt="#e67e22", pants="#2c3e50", hat="helmet", expr="laugh")
        if k % 2: hand_drill(w, 0, 1, spin_rng=(1, N))
        else:
            pose_arm(w, 0, 1, rx=0.9, rz=0.5); pose_arm(w, 1, 1, rx=0.9, rz=-0.5)
            jackhammer((0, -0.55, 1.02), w.root, s=0.9)
        wobble(w.body, "location", 2, 1, N, 0.03, 2, base=0)
    g = P((-1.0, 1.4, 0.25), rotz=0.4, expr="angry")
    pose_arm(g, 0, 1, rx=0.2, ry=2.6, rz=0.0); pose_arm(g, 1, 1, rx=0.2, ry=-2.6)
    sparks((4.5, 1.8, 0.4), 1, N, n=30, r=1.0, cols=("#d7ccc8", "#bcaaa4", "#fff36b"))
    c, t = camera(26)
    cam_move(c, t, [(1, N, (-1.5, -5.5, 2.4), (-1.2, -5.0, 2.6), (1.5, 2.5, 2.0), (1.5, 2.5, 2.2))])
    shake(c, 1, N, 0.03)

def L25(N):  # Ti arrendi. Torni a casa a nuoto.
    reset(sky="#87ceeb"); sun(); sea()
    island((0, 18, 0), r=5)
    building((3, 21, 0), 2.2, 2.2, 6, "#ffeaa7", win="#74b9ff")
    g = P((0, 0, 0.25), expr="annoyed")
    swim(g, 1, N)
    keys(g.root, "location", [(1, (0, 6, 0.2)), (N, (0, 0, 0.2))], 'LINEAR')
    for k in range(4):
        splash((0, 0, 0.2), 2 + k * 12, 12 + k * 12, n=8, seed=k, r=0.6)
    keys(EXTRA.setdefault("x", empty((0, 0, 0))), "location", [(1, (0, 0, 0))])
    c, t = camera(28)
    cam_move(c, t, [(1, N, (1.3, 3.6, 1.4), (1.3, -2.4, 1.4), (0, 6.0, 0.3), (0, 0.0, 0.3))])

def L26(N):  # Ti compri il trapano più grosso del mondo.
    reset(sky="#ffd8a8"); sun(color="#ffe2b8"); bedroom()
    g = P((-0.4, 0.3, 0), expr="laugh")
    pose_arm(g, 0, 1, rx=1.3, rz=0.6); pose_arm(g, 1, 1, rx=1.3, rz=-0.6)
    k0 = int(N * 0.3)
    d = drill((0.7, -0.2, 1.3), s=3.2, rot=(0, 0, -0.6), col="#e74c3c", spin_rng=(k0, N))
    keys(d, "scale", [(1, (0.001,) * 3), (k0 - 6, (0.001,) * 3), (k0, (3.2,) * 3)])
    sparks((0.7, -0.6, 1.4), k0, N, n=30, r=1.6)
    wobble(g.body, "location", 2, k0, N, 0.03, 2, base=0)
    c, t = camera(28)
    cam_move(c, t, [(1, N, (0.2, -4.6, 1.8), (0.2, -4.0, 2.0), (0.1, 0.3, 1.5), (0.1, 0.3, 1.6))])

def L27(N):  # Domenica, sette del mattino. Il vicino bussa.
    reset(sky="#ffd8a8"); sun(color="#ffe2b8"); bedroom(clock_on=False)
    clock((-1.55, 2.4, 0.75), s=1.0)
    door = empty((-4.48, -1.2, 0), name="door")
    box((0, 0, 1.25), (0.08, 1.3, 2.5), "#6e4424", door)
    ico((0.06, -0.45, 1.2), 0.06, "#f1c40f", door, sub=1)
    k0 = int(N * 0.6)
    f = k0
    while f < N - 3:
        key(door, "location", f, (-4.48, -1.2, 0)); key(door, "location", f + 2, (-4.38, -1.2, 0)); f += 5
    g = P((0.3, 0.2, 0), rotz=0, expr="smug")
    pose_arm(g, 0, 1, rx=1.3, rz=0.6); pose_arm(g, 1, 1, rx=1.3, rz=-0.6)
    drill((0.95, -0.25, 1.3), s=3.2, rot=(0, 0, -0.6), col="#e74c3c", spin_rng=(1, N))
    set_expr(g, "laugh", k0 + 4)
    c, t = camera(28)
    cam_move(c, t, [(1, N, (1.6, -4.6, 2.4), (1.2, -4.2, 2.4), (-0.6, 0.5, 1.5), (-0.8, 0.3, 1.5))])

def L28(N):  # Ora il vicino che trapana sei tu.
    reset(sky="#ffd8a8"); sun(color="#ffe2b8"); bedroom()
    # dall'altra parte del muro: la camera del vicino, che dorme
    for i in range(-6, 7):
        for j in range(4, 9): box((i, j - 0.5 + 0.2, -0.05), (1, 1, 0.1), "#c7ecee" if (i + j) % 2 else "#dff9fb")
    box((0, 8.4, 2.5), (14, 0.2, 5), "#55efc4")
    bed((0, 4.5, 0), blanket="#e84393").rotation_euler = (0, 0, math.pi)
    v = VICINO((0, 3.6, 0), rotz=math.pi, expr="happy"); sit(v, 0.72)
    k0 = int(N * 0.42)
    g = P((1.25, 1.2, 0), rotz=math.pi, expr="laugh")
    pose_arm(g, 0, 1, rx=1.4, rz=-0.2); pose_arm(g, 1, 1, rx=1.4, rz=0.2)
    d = drill((1.25, 2.55, 1.6), s=2.4, rot=(0, 0, math.pi), col="#e74c3c", spin_rng=(1, N))
    keys(d, "location", [(1, (1.25, 2.1, 1.6)), (8, (1.25, 2.6, 1.6))])
    wobble(g.body, "location", 2, 8, N, 0.03, 2, base=0)
    # la punta esce nella camera del vicino
    sparks((1.25, 3.3, 1.6), 8, N, n=20, r=0.8, cols=("#d7ccc8", "#bcaaa4", "#efebe9"))
    set_expr(v, "shock", k0 + 2)
    c, t = camera(28)
    cam_move(c, t, [(1, k0, (-1.6, 0.4, 2.2), (-1.5, 0.7, 2.2), (1.2, 2.2, 1.5), (1.2, 2.2, 1.5)),
                    (k0 + 1, N, (-0.8, 7.6, 2.6), (-0.7, 7.2, 2.6), (0.3, 3.4, 1.6), (0.3, 3.4, 1.7))])

SHOTS = {i: globals()[f"L{i}"] for i in range(29)}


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
