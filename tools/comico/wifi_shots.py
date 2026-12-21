"""Scene del video 'Il Wi-Fi non va'. Uso: python3 shots.py <riga> [still|anim] [frames]"""
import sys, json, math, random
sys.path.insert(0, '/home/claude/wifi')
from lib3d import *

P_SHIRT, P_PANTS, P_HAIR = "#27c46b", "#2c3e80", "#2b1d16"

def P(loc=(0, 0, 0), rotz=0.0, expr="annoyed", **kw):
    a = dict(shirt=P_SHIRT, pants=P_PANTS, hair=P_HAIR)
    a.update(kw)
    return guy(loc, rotz, expr=expr, **a)

def sit(g, seat_h=0.5):
    g.body.location.z = seat_h - 0.82 + 0.05
    for l in g.legs: l.rotation_euler = (math.pi / 2 * 0.95, 0, 0)
    # in posizione seduta le gambe vanno verso -Y (avanti)
    for l in g.legs: l.rotation_euler = (-math.pi / 2 * 0.95, 0, 0)

def hold_phone_front(g, side=0, f=1):
    pose_arm(g, side, f, rx=1.25, ry=0.0, rz=(0.35 if side == 0 else -0.35))
    return phone((0, -0.06, -0.62), g.arms[side], rot=(0.3, 0, 0))

def phone_ear(g, side=1, f=1):
    s = -1 if side == 0 else 1
    pose_arm(g, side, f, rx=0.25, ry=-s * 2.75)
    return phone((s * g.headr * 1.08, -0.02, -0.02), g.head, rot=(0, s * 0.15, s * 0.0))

def arms_up(g, f=1, spread=2.5):
    pose_arm(g, 0, f, rx=0.2, ry=spread); pose_arm(g, 1, f, rx=0.2, ry=-spread)

def fly(o, f0, f1, p0, p1, h=2.0, spin=(6, 4, 0), steps=8):
    for i in range(steps + 1):
        k = i / steps; f = f0 + (f1 - f0) * k
        loc = tuple(p0[j] + (p1[j] - p0[j]) * k for j in range(3))
        loc = (loc[0], loc[1], loc[2] + h * 4 * k * (1 - k))
        key(o, "location", int(f), loc, 'LINEAR')
        key(o, "rotation_euler", int(f), (spin[0] * k, spin[1] * k, spin[2] * k), 'LINEAR')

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

def condo(loc, color="#f0a35e", w=5, h=9, rotz=0.0):
    b = building(loc, w, 4, h, color, rotz=rotz)
    return b

def rubble(center=(0, 0, 0), n=60, rad=3.2, seed=1, cols=("#f0a35e", "#d98c4a", "#bdc3c7", "#95a5a6", "#7f8c8d")):
    rnd = random.Random(seed)
    for i in range(n):
        r = rad * math.sqrt(rnd.random()); a = rnd.uniform(0, 2 * math.pi)
        hgt = max(0.0, (1 - r / rad)) * 1.3
        s = rnd.uniform(0.35, 0.9)
        box((center[0] + r * math.cos(a), center[1] + r * math.sin(a), center[2] + hgt * rnd.uniform(0.3, 1.0)),
            (s, s * rnd.uniform(0.5, 1.2), s * 0.5), rnd.choice(cols),
            rot=(rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(0, 3)), bevel=0.03)

def dust(center, f0, f1, n=14, seed=2, r0=0.5, r1=3.5):
    rnd = random.Random(seed)
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        o = ico(center, rnd.uniform(0.5, 1.0), "#ecf0f1", sub=1, emit=0.15)
        p1 = (center[0] + r1 * math.cos(a), center[1] + r1 * math.sin(a) * 0.6, center[2] + rnd.uniform(0.3, 2.5))
        keys(o, "location", [(f0, center), (f1, p1)])
        keys(o, "scale", [(f0, (0.2, 0.2, 0.2)), (f0 + 4, (1.3, 1.3, 1.3)), (f1, (0.01, 0.01, 0.01))])

def office():
    for i in range(-6, 7):
        for j in range(-4, 5):
            box((i, j - 0.5, -0.05), (1, 1, 0.1), "#7a4a2a" if (i + j) % 2 else "#8e5a34")
    box((0, 3.1, 2.5), (14, 0.2, 5), "#f3e2c3")
    box((0, 3.0, 0.5), (14, 0.1, 1.0), "#a0703f")
    window_frame((0, 2.98, 2.8), 2.2, 1.8, sky="#cbeeff")
    # bandiere tricolori (generiche) ai lati
    for x in (-2.0, 2.0):
        cyl((x, 2.6, 1.4), 0.04, 2.8, "#c9a227", seg=6)
        for k, c in enumerate(("#009246", "#ffffff", "#ce2b37")):
            box((x + 0.25 + k * 0.3, 2.6, 2.3), (0.3, 0.04, 0.8), c)
    # scrivania
    box((0, 0.9, 0.42), (2.6, 1.1, 0.12), "#5d3a1e", bevel=0.02)
    box((0, 1.0, 0.22), (2.4, 0.9, 0.44), "#6e4424", bevel=0.02)

def throne_room():
    for i in range(-6, 7):
        for j in range(-4, 6):
            box((i, j - 0.5, -0.05), (1, 1, 0.1), "#c7b08a" if (i + j) % 2 else "#e6d3ae")
    box((0, 4.1, 3), (14, 0.2, 6), "#8e2b3a")
    for x in (-3, -1.6, 1.6, 3):
        cyl((x, 3.6, 2.5), 0.3, 5.0, "#f0e2c0", seg=8)
    box((0, 0.5, 0.01), (1.6, 7, 0.04), "#c0392b")
    # stendardi con corona
    for x in (-2.3, 2.3):
        box((x, 3.95, 3.2), (0.9, 0.05, 1.8), "#f5c518")
    t = empty((0, 2.4, 0), name="throne")
    box((0, 0, 0.3), (1.4, 1.1, 0.6), "#f5c518", t, bevel=0.05)
    box((0, 0.45, 1.5), (1.4, 0.2, 2.4), "#f5c518", t, bevel=0.05)
    box((0, 0.33, 1.4), (1.05, 0.06, 1.9), "#c0392b", t)
    box((0, 0, 0.64), (1.1, 0.9, 0.1), "#c0392b", t)
    for s in (-1, 1): box((s * 0.75, 0, 0.85), (0.2, 1.0, 0.25), "#f5c518", t, bevel=0.03)
    ico((0, 0.45, 2.85), 0.25, "#e74c3c", t, sub=1)
    return t

def lab():
    for i in range(-6, 7):
        for j in range(-4, 5):
            box((i, j - 0.5, -0.05), (1, 1, 0.1), "#dfe6e9" if (i + j) % 2 else "#b2bec3")
    box((0, 3.1, 2.5), (14, 0.2, 5), "#a8e6cf")
    # schermo gigante con wifi e punto di domanda
    box((0, 2.95, 2.6), (3.6, 0.12, 2.2), "#1e272e", bevel=0.03)
    box((0, 2.88, 2.6), (3.3, 0.02, 1.9), "#0a3d62", emit=0.4)
    wifi_symbol((-0.6, 2.82, 2.35), s=0.9, color="#ff5252", bars=0, emit=1.5, grey="#ff5252")
    text("?", (0.9, 2.82, 2.6), 1.4, "#ffeaa7", emit=1.5)
    # banconi
    for x in (-2.8, 2.8):
        box((x, 1.6, 0.5), (1.8, 0.9, 1.0), "#ffffff", bevel=0.03)
        for k in range(3):
            cyl((x - 0.5 + k * 0.5, 1.6, 1.15), 0.09, 0.3, ("#e84393", "#00cec9", "#fdcb6e")[k], seg=8, emit=0.6)

# ------------------------------------------------------------------ righe
def L0(N):  # Il Wi-Fi non va.
    reset(); sun(); living_room()
    couch((0, 0.9, 0))
    g = P((0, 0.55, 0), expr="annoyed"); sit(g, 0.55)
    ph = hold_phone_front(g, 0)
    pose_arm(g, 1, 1, rx=0.2, rz=-0.1)
    sp = spinner((0, 0.2, 2.75), s=0.45); spin(sp, 1, N, axis=1)
    router((-2.4, 2.4, 0.8), s=1.0, leds="#e74c3c")
    talk_head(g, 1, N, 0.04, 14)
    c, t = camera(35)
    cam_move(c, t, [(1, N, (0.3, -4.6, 2.2), (0.1, -3.0, 2.0), (0, 0.5, 1.5), (0, 0.5, 1.75))])

def L1(N):  # Spegni e riaccendi il router.
    reset(); sun(); living_room()
    box((0, 0.6, 0.35), (1.4, 0.8, 0.7), "#8e5a2b", bevel=0.03)
    r = router((0, 0.6, 0.7), s=1.2)
    leds = EXTRA[r.name]
    half = N // 2
    for l in leds:
        vis(l, 1, True); vis(l, int(N * 0.3), False); vis(l, half + 4, True)
    # dito (braccio) che preme
    arm = empty((0.55, 0.45, 1.75), name="arm")
    box((0, 0, -0.35), (0.12, 0.14, 0.7), SKIN, arm, bevel=0.02)
    box((0, 0, 0.3), (0.22, 0.24, 0.6), P_SHIRT, arm, bevel=0.03)
    up, dn = (0, -0.5, 0), (0, -0.62, 0)
    keys(arm, "rotation_euler", [(1, up), (int(N * 0.22), dn), (int(N * 0.32), up), (half - 2, dn), (half + 6, up)])
    c, t = camera(40)
    cam_move(c, t, [(1, N, (0.2, -2.0, 1.4), (0.1, -1.6, 1.3), (0.1, 0.6, 0.95), (0.1, 0.6, 0.95))])

def L2(N):  # Niente.
    reset(); sun(); living_room()
    g = P((0, 0, 0), expr="annoyed")
    router((-1.2, 1.5, 0.8), s=1.0, leds="#e74c3c")
    box((-1.2, 1.5, 0.4), (1.2, 0.7, 0.8), "#8e5a2b")
    c, t = camera(45)
    cam_move(c, t, [(1, N, (0, -2.6, 2.05), (0, -2.2, 2.05), (0, 0, 1.95), (0, 0, 1.95))])

def L3(N):  # Lo prendi a calci.
    reset(); sun(); living_room()
    g = P((0.5, 0, 0), rotz=-0.6, expr="angry")
    r = router((-0.25, -0.45, 0.0), s=1.0, leds="#e74c3c")
    k0 = int(N * 0.35)
    pose_leg(g, 0, 1, rx=-0.5); pose_leg(g, 0, k0 - 2, rx=-0.7); pose_leg(g, 0, k0, rx=1.4); pose_leg(g, 0, k0 + 8, rx=0.3)
    pose_arm(g, 1, 1, rx=-0.4, rz=-0.4); pose_arm(g, 0, k0, rx=0.6, rz=0.6)
    key(r, "location", k0, r.location.copy())
    fly(r, k0, N, (-0.25, -0.45, 0.0), (-3.5, 2.6, 2.6), h=2.5, spin=(9, 6, 3))
    c, t = camera(30)
    cam_move(c, t, [(1, N, (0.6, -4.4, 1.3), (0.6, -4.8, 1.5), (0, 0, 0.9), (-0.8, 0.5, 1.3))])
    shake(c, k0, k0 + 8, 0.12)

def L4(N):  # Niente. Porco dio!
    reset(); sun(); living_room()
    g = P((0, 0, 0), expr="annoyed")
    router((-1.4, 1.6, 0.8), s=1.0, leds="#e74c3c"); box((-1.4, 1.6, 0.4), (1.2, 0.7, 0.8), "#8e5a2b")
    sw = int(N * 0.26)
    set_expr(g, "scream", sw)
    pose_arm(g, 0, sw - 2, rx=0.1); pose_arm(g, 1, sw - 2, rx=0.1)
    pose_arm(g, 0, sw + 3, rx=2.7, rz=0.5); pose_arm(g, 1, sw + 3, rx=2.7, rz=-0.5)
    wobble(g.body, "location", 0, sw, N, 0.03, 4, base=0)
    c, t = camera(40)
    cam_move(c, t, [(1, sw, (0, -2.7, 2.0), (0, -2.5, 2.0), (0, 0, 1.95), (0, 0, 1.95)),
                    (sw, N, (0, -3.6, 1.7), (0, -3.3, 1.7), (0, 0, 1.75), (0, 0, 1.8))])
    shake(c, sw, sw + 12, 0.07)

def L5(N):  # Chiami il tecnico.
    reset(); sun(); living_room()
    g = P((0.3, 0.4, 0), rotz=0.2, expr="angry")
    phone_ear(g, 1)
    pose_arm(g, 0, 1, rx=0.3, rz=0.5)
    talk_head(g, 1, N, 0.08, 6)
    c, t = camera(35)
    cam_move(c, t, [(1, N, (-0.6, -3.4, 2.0), (-0.3, -2.9, 2.0), (0.3, 0.4, 1.6), (0.3, 0.4, 1.8))])

def technician(loc, rotz=0.0, expr="neutral"):
    return guy(loc, rotz, shirt="#ffffff", overall="#1f5fa8", pants="#1f5fa8", hat="cap", hair="#5a3825",
               beard="#5a3825", expr=expr, hairstyle="bald")

def L6(N):  # Arriva dopo tre settimane.
    reset(); sun(rot=(0.9, 0, 0.3)); hallway()
    door = empty((-0.65, 2.95, 0), name="doorhinge")
    box((0.65, 0, 1.2), (1.3, 0.1, 2.4), "#c0392b", door, bevel=0.02)
    ico((1.15, -0.1, 1.15), 0.07, "#f1c40f", door, sub=1)
    box((0, 5.2, 1.5), (3.0, 0.2, 3.5), "#fcf3cf", emit=0.8)  # luce fuori
    tc = technician((0, 3.1, 0), expr="neutral")
    keys(tc.root, "location", [(1, (0, 3.6, 0)), (int(N * 0.45), (0, 3.6, 0)), (N, (0, 2.4, 0))])
    box((0.45, -0.1, -0.55), (0.5, 0.25, 0.35), "#c0392b", tc.arms[0], bevel=0.02)  # cassetta attrezzi
    keys(door, "rotation_euler", [(1, (0, 0, 0)), (int(N * 0.3), (0, 0, 0)), (int(N * 0.45), (0, 0, 1.9))])
    bob(tc, int(N * 0.45), N, 0.04, 8)
    # ragnatele/barba lunga: tecnico impolverato
    c, t = camera(32)
    cam_move(c, t, [(1, N, (0.2, -2.2, 1.7), (0.1, -1.6, 1.7), (0, 2.9, 1.4), (0, 2.6, 1.6))])

def L7(N):  # Guarda il router e ti chiede:
    reset(); sun(); living_room()
    tc = technician((0, 0.2, 0), expr="neutral")
    r = router((0, -0.25, -0.62), tc.arms[0], s=0.8, leds="#e74c3c")
    pose_arm(tc, 0, 1, rx=1.3, rz=0.5); pose_arm(tc, 1, 1, rx=1.3, rz=-0.5)
    r.parent = None; r.location = (0, -0.55, 1.25)
    keys(tc.neck, "rotation_euler", [(1, (0.25, 0, -0.15)), (int(N * 0.5), (0.25, 0, 0.15)), (N, (0, 0, 0))])
    c, t = camera(40)
    cam_move(c, t, [(1, N, (0.6, -2.8, 1.8), (0.4, -2.4, 1.8), (0, 0, 1.5), (0, 0, 1.75))])

def L8(N):  # «Ha provato a spegnere e riaccendere?»
    reset(); sun(); living_room()
    tc = technician((0, 0.2, 0), expr="smug")
    talk_head(tc, 1, int(N * 0.7), 0.06, 6)
    g = P((0, -6, 0), rotz=math.pi, expr="angry")  # controcampo (lontano)
    cut = int(N * 0.7)
    c, t = camera(45)
    # controcampo: P davanti a un'altra parete
    box((0, -9, 2.5), (14, 0.2, 5), "#3fa9f5")
    cam_move(c, t, [(1, cut, (0.1, -2.3, 2.05), (0.0, -2.0, 2.05), (0, 0.2, 1.95), (0, 0.2, 1.95)),
                    (cut, N, (0, -3.5, 2.05), (0, -3.8, 2.05), (0, -6, 1.98), (0, -6, 1.98))])
    wobble(g.head, "rotation_euler", 1, cut, N, 0.05, 3, base=0)

def L9(N):  # Prendi a calci anche lui.
    reset(); sun(); living_room()
    g = P((0.6, -0.2, 0), rotz=-0.7, expr="angry")
    tc = technician((-0.3, 0.2, 0), rotz=0.5, expr="shock")
    k0 = int(N * 0.3)
    pose_leg(g, 0, 1, rx=-0.5); pose_leg(g, 0, k0 - 2, rx=-0.8); pose_leg(g, 0, k0, rx=1.5); pose_leg(g, 0, k0 + 8, rx=0.3)
    key(tc.root, "location", k0, (-0.3, 0.2, 0))
    fly(tc.root, k0, N, (-0.3, 0.2, 0), (-2.0, 6.5, 7.0), h=2.0, spin=(5, 3, 2), steps=10)
    pose_arm(tc, 0, k0, rx=0.0); pose_arm(tc, 0, k0 + 4, rx=2.8, rz=0.8); pose_arm(tc, 1, k0 + 4, rx=2.8, rz=-0.8)
    # buco nel soffitto: niente soffitto, vola via in cielo
    c, t = camera(28)
    cam_move(c, t, [(1, N, (1.8, -4.5, 1.5), (2.0, -4.8, 1.3), (0, 0.2, 1.0), (-0.6, 1.5, 2.6))])
    shake(c, k0, k0 + 8, 0.14)

def L10(N):  # Arrivano gli scienziati.
    reset(); sun(rot=(0.9, 0.1, 0.4)); lab()
    cols = [("#bfa58a", True, "bald"), ("#3d2b1f", True, "bob"), ("#888888", False, "spiky")]
    for k, (hc, gl, hs) in enumerate(cols):
        x = -1.1 + k * 1.1
        s = guy((x, -0.2, 0), shirt="#74b9ff", coat=True, glasses=gl, hair=hc, hairstyle=hs, expr="shock", old=(k == 0))
        keys(s.root, "location", [(1, (x + 4, -0.2 + k * 0.3, 0)), (int(N * 0.6), (x, -0.2, 0))])
        bob(s, 1, int(N * 0.6), 0.05, 6)
        for side in (0, 1):
            keys(s.legs[side], "rotation_euler", [(f, ((0.4 if (f // 6 + side) % 2 else -0.4), 0, 0)) for f in range(1, int(N * 0.6), 6)] + [(int(N * 0.6), (0, 0, 0))])
    c, t = camera(30)
    cam_move(c, t, [(1, N, (0.3, -5.0, 1.9), (0, -4.5, 1.8), (0, 0.5, 1.6), (0, 0.5, 1.6))])

def L11(N):  # Il segnale si è perso nello spazio.
    reset(sky="#070b24", sky_strength=1.0); sun(energy=3.0, rot=(0.6, 0.6, 0.8))
    stars(); earth((0, 6, -9), r=8)
    w = wifi_symbol((0, 0, 1.0), s=1.0, color="#00e5ff", bars=3, emit=3)
    keys(w, "location", [(1, (-0.5, 0, 0.6)), (N, (1.4, 4, 2.6))])
    keys(w, "rotation_euler", [(1, (math.pi / 2, 0, -0.2)), (N, (math.pi / 2 + 0.3, 0.6, 0.6))])
    keys(w, "scale", [(1, (1, 1, 1)), (N, (0.6, 0.6, 0.6))])
    c, t = camera(35)
    cam_move(c, t, [(1, N, (0, -6, 1.5), (0, -5.5, 1.8), (0, 0, 1.0), (0.5, 2, 1.8))])

def L12(N):  # Mandano un satellite a riprenderlo.
    reset(sky="#070b24", sky_strength=1.0); sun(energy=3.0, rot=(0.6, 0.6, 0.8))
    stars(); earth((0, 10, -12), r=9)
    s = satellite((0, 0, 0), s=0.9)
    keys(s, "location", [(1, (-4, 2, -1)), (N, (2.2, 0, 1.5))])
    keys(s, "rotation_euler", [(1, (0.2, 0, -0.3)), (N, (0.4, 0.3, 0.4))])
    w = wifi_symbol((4, 3, 2.5), s=0.6, color="#00e5ff", bars=3, emit=3)
    c, t = camera(32)
    cam_move(c, t, [(1, N, (0, -8, 1.0), (0.5, -7, 1.2), (-1, 1, 0), (2, 1, 1.5))])

def street(cx=0):
    outdoor(); road(y=-3, w=5)
    box((0, -0.3, 0.06), (200, 1.6, 0.12), "#d5dbdb")
    for x in (-9, -4.5, 4.5, 9):
        tree((x, 0.4, 0), s=1.1)

def L13(N):  # Il satellite ti cade sul condominio.
    reset(sky="#7fd3ff"); sun(); street()
    condo((0, 3, 0), "#f0a35e", w=6, h=10)
    condo((-7, 4, 0), "#e17055", w=5, h=7); condo((7, 4, 0), "#74b9ff", w=5, h=8)
    s = satellite((0, 0, 0), s=1.0)
    keys(s, "location", [(1, (-6, 6, 22)), (N, (0, 2.5, 10.5))])
    keys(s, "rotation_euler", [(1, (0, 0, 0)), (N, (2, 1, 3))])
    # scia di fuoco
    for k in range(5):
        f = ico((0, 0, 0), 0.6 - k * 0.08, ("#ff7675", "#fdcb6e", "#e17055", "#fab1a0", "#ffeaa7")[k], s, sub=1, emit=3)
        f.location = (0, 0.6 + k * 0.5, 0.9 + k * 0.6)
    c, t = camera(26)
    cam_move(c, t, [(1, N, (0, -10, 1.2), (0, -9.5, 1.0), (0, 3, 9), (0, 3, 9.5))])

def L14(N):  # Cazzo.
    reset(sky="#7fd3ff"); sun(); street()
    rubble((0, 2.5, 0), n=70, rad=3.5)
    satellite((0.6, 3.0, 1.6), s=0.9, rot=(0.6, 0.4, 0.3))
    condo((-7, 4, 0), "#e17055", w=5, h=7); condo((7, 4, 0), "#74b9ff", w=5, h=8)
    g = P((0, 0.6, 0.0), expr="shock", hair="#111111")
    # fuliggine: macchie scure sul viso
    for (x, z) in [(-0.15, -0.05), (0.18, 0.1), (0.05, -0.2)]:
        ico((x, -0.36, z), 0.06, "#2d2d2d", g.head, sub=1, scale=(1, 0.3, 1))
    keys(g.head, "rotation_euler", [(1, (0, 0, 0))])
    dust((0, 2.5, 0.5), 1, N, n=16)
    c, t = camera(38)
    cam_move(c, t, [(1, N, (0, -3.0, 2.0), (0, -2.7, 2.0), (0, 0.6, 1.9), (0, 0.6, 1.95))])
    shake(c, 1, 10, 0.1)

def L15(N):  # Però adesso hai cinque tacche.
    reset(sky="#7fd3ff"); sun(); street()
    rubble((0, 2.5, 0), n=70, rad=3.5)
    satellite((0.9, 3.2, 1.6), s=0.9, rot=(0.6, 0.4, 0.3))
    g = P((0, 0.6, 0.0), expr="happy")
    pose_arm(g, 1, 1, rx=0.3, ry=-2.6)
    phone((0, -0.06, -0.65), g.arms[1], rot=(0, 0, 0))
    b = bars_icon((0.0, 0.4, 2.85), n_on=0, s=0.9)
    items = EXTRA[b.name]
    on = [box(it.location.copy(), (0.16, 0.12, 0.2 + k * 0.18), "#2ecc71", b, emit=2.5, bevel=0.02) for k, it in enumerate(items)]
    for k, o in enumerate(on):
        vis(o, int(N * 0.15) + k * 4, True, start_hidden=True)
    c, t = camera(35)
    cam_move(c, t, [(1, N, (0, -4.0, 2.0), (0, -3.6, 2.2), (0, 0.6, 1.9), (0, 0.6, 2.4))])

def crowd(n=14, seed=7, center=(0, 0), spread=(5, 3), phones=True):
    rnd = random.Random(seed)
    shirts = ["#e74c3c", "#9b59b6", "#f1c40f", "#e67e22", "#1abc9c", "#3498db", "#fd79a8", "#ffffff", "#00b894"]
    hairs = ["#2b1d16", "#f1c27d", "#7f4f24", "#111111", "#c0392b", "#dddddd"]
    gs = []
    for i in range(n):
        x = center[0] + rnd.uniform(-spread[0], spread[0]); y = center[1] + rnd.uniform(-spread[1], spread[1])
        g = guy((x, y, 0), rotz=math.pi + rnd.uniform(-0.3, 0.3), shirt=rnd.choice(shirts), pants=rnd.choice(["#2c3e80", "#34495e", "#6d4c41"]),
                hair=rnd.choice(hairs), hairstyle=rnd.choice(["spiky", "bob", "bald"]), expr=rnd.choice(["happy", "shock", "laugh"]),
                skin=rnd.choice([SKIN, "#d9a066", "#8d5524", "#f6d5b8"]), old=rnd.random() < 0.15)
        if phones:
            pose_arm(g, 1, 1, rx=0.3, ry=-2.6)
            phone((0, -0.06, -0.65), g.arms[1])
        gs.append(g)
    return gs

def L16(N):  # Tutto il quartiere viene a scroccare.
    reset(sky="#7fd3ff"); sun(); street()
    rubble((0, 3.5, 0), n=50, rad=3.0)
    condo((-7, 5, 0), "#e17055", w=5, h=7); condo((7, 5, 0), "#74b9ff", w=5, h=8)
    gs = crowd(16, center=(0, -1.0), spread=(4.5, 2.2))
    for g in gs:
        x, y, _ = g.root.location
        keys(g.root, "location", [(1, (x * 1.6, y - 4, 0)), (N, (x, y, 0))])
        bob(g, 1, N, 0.05, 7)
    c, t = camera(28)
    cam_move(c, t, [(1, N, (0, 3.0, 4.5), (0, 2.6, 4.2), (0, -2, 1.2), (0, -1.5, 1.2))])

def L17(N):  # Password: un euro al minuto.
    reset(sky="#7fd3ff"); sun(); street()
    rubble((0, 3.5, 0), n=40, rad=2.6)
    # bancarella
    box((0, 0.6, 0.5), (2.4, 0.9, 1.0), "#ffffff", bevel=0.03)
    box((0, 0.6, 0.98), (2.5, 1.0, 0.06), "#e74c3c")
    for x in (-1.1, 1.1): cyl((x, 0.95, 1.7), 0.05, 1.4, "#7f8c8d", seg=6)
    box((0, 0.95, 2.6), (2.6, 0.08, 0.7), "#e74c3c", bevel=0.02)
    text("WI-FI 1 EURO/MIN", (0, 0.88, 2.6), 0.32, "#ffffff")
    g = P((0, 1.3, 0), expr="smug")
    router((0.6, 0.5, 1.02), s=0.7)
    # cliente che paga, monete che volano
    cl = guy((-1.0, -0.5, 0), rotz=math.pi - 0.4, shirt="#9b59b6", hair="#c0392b", hairstyle="bob", expr="happy")
    rnd = random.Random(3)
    for k in range(8):
        cn = coin((0, 0, 0), s=1.2)
        f0 = 1 + k * max(1, N // 10)
        fly(cn, f0, min(N, f0 + 12), (-0.8, 0.0, 1.4), (rnd.uniform(-0.3, 0.3), 0.7, 1.1), h=0.9, spin=(8, 0, 4), steps=6)
    c, t = camera(32)
    cam_move(c, t, [(1, N, (0.3, -3.6, 1.9), (0, -3.2, 2.0), (0, 0.8, 1.8), (0, 0.8, 1.9))])

def L18(N):  # Diventi l'uomo più ricco d'Italia.
    reset(sky="#7fd3ff"); sun(); street()
    rnd = random.Random(9)
    for i in range(160):  # montagna di monete
        r = 2.6 * math.sqrt(rnd.random()); a = rnd.uniform(0, 2 * math.pi)
        z = max(0, 1.6 * (1 - r / 2.6)) * rnd.uniform(0.6, 1.0)
        coin((r * math.cos(a), 1 + r * math.sin(a), z), rot=(rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), 0))
    g = P((0, 1, 1.4), expr="laugh")
    for s in (-1, 1):  # occhiali da sole
        box((s * 0.13, -0.38, 0.06), (0.17, 0.03, 0.1), "#111111", g.head, bevel=0.01)
    box((0, -0.38, 0.08), (0.36, 0.02, 0.03), "#111111", g.head)
    arms_up(g)
    wobble(g.arms[0], "rotation_euler", 1, 1, N, 0.25, 8, base=2.5)
    wobble(g.arms[1], "rotation_euler", 1, 1, N, 0.25, 8, base=-2.5)
    for i in range(40):  # banconote che cadono
        b = money_bill((0, 0, 0), (0, 0, 0), s=1.0)
        x, y = rnd.uniform(-2.5, 2.5), rnd.uniform(-1, 2)
        f0 = rnd.randint(-N // 2, N // 2)
        keys(b, "location", [(f0, (x, y, 7)), (f0 + N, (x + rnd.uniform(-1, 1), y, -0.5))], 'LINEAR')
        keys(b, "rotation_euler", [(f0, (0, 0, 0)), (f0 + N, (rnd.uniform(3, 8), rnd.uniform(2, 6), 1))], 'LINEAR')
    c, t = camera(30)
    cam_move(c, t, [(1, N, (0, -3.4, 2.4), (0, -3.0, 2.8), (0, 1, 2.7), (0, 1, 3.0))])

def president(loc=(0, 1.6, 0), expr="neutral"):
    return guy(loc, shirt="#ffffff", pants="#2d3436", tie="#c0392b", old=True, beard=None, expr=expr,
               sash=None, hairstyle="bald", skin="#f3c9a5")

def L19(N):  # Ti chiama il presidente: «Mi dai la password?»
    reset(); sun(rot=(0.9, 0.1, 0.3)); office()
    pr = president((0, 1.7, 0), expr="neutral")
    pr.torso.data.materials[0] = mat("#2d3436")
    for a in pr.arms:
        for ch in a.children:
            if ch.dimensions.z > 0.2 or ch.dimensions.x > 0.17: ch.data.materials[0] = mat("#2d3436")
    box((0, -0.17, 1.27), (0.07, 0.02, 0.34), "#c0392b", pr.body)
    for k, c_ in enumerate(("#009246", "#ffffff", "#ce2b37")):  # fascia
        box((-0.05 + k * 0.05, -0.18, 1.15), (0.05, 0.02, 0.85), c_, pr.body, rot=(0, 0.55, 0))
    phone_ear(pr, 1)
    cut = int(N * 0.45)
    set_expr(pr, "shock", cut)
    talk_head(pr, cut, N, 0.07, 6)
    c, t = camera(32)
    cam_move(c, t, [(1, cut, (0, -3.6, 2.0), (0, -3.3, 2.0), (0, 1.5, 1.4), (0, 1.5, 1.5)),
                    (cut, N, (0.1, -0.4, 2.15), (0.0, -0.2, 2.15), (0, 1.7, 2.0), (0, 1.7, 2.05))])

def sunglasses(g):
    for s in (-1, 1):
        box((s * 0.13, -0.38, 0.06), (0.17, 0.03, 0.1), "#111111", g.head, bevel=0.01)
    box((0, -0.38, 0.08), (0.36, 0.02, 0.03), "#111111", g.head)

def L20(N):  # Gli rispondi: «Spegni e riaccendi.»
    reset(sky="#7fd3ff"); sun(); street()
    for i in range(120):
        rnd = random.Random(i)
        r = 2.6 * math.sqrt(rnd.random()); a = rnd.uniform(0, 2 * math.pi)
        coin((r * math.cos(a), 1.5 + r * math.sin(a), max(0, 1.3 * (1 - r / 2.6)) * rnd.uniform(0.5, 1)), rot=(rnd.uniform(-0.5, 0.5), 0.3, 0))
    g = P((0, 1.2, 1.1), expr="smug"); sunglasses(g)
    phone_ear(g, 1)
    pose_arm(g, 0, 1, rx=0.3, rz=0.4)
    talk_head(g, 1, N, 0.05, 8)
    c, t = camera(40)
    cam_move(c, t, [(1, N, (-0.3, -2.2, 3.0), (-0.1, -1.9, 3.0), (0, 1.2, 2.95), (0, 1.2, 3.0))])

def battlefield():
    outdoor(ground="#d6b679")
    for (x, y) in [(-9, 12), (9, 14), (-14, 20), (15, 22)]:
        ico((x, y, -1), 4, "#a3cb38", sub=1, scale=(1.5, 1, 0.6))

def L21(N):  # Ti dichiarano guerra.
    reset(sky="#8ec5ff"); sun(); battlefield()
    tanks = []
    for k, x in enumerate((-4.5, 0, 4.5)):
        tk = tank((x, 6 + abs(x) * 0.3, 0), rotz=0.0)
        keys(tk, "location", [(1, (x, 9 + abs(x) * 0.3, 0)), (N, (x, 4.5 + abs(x) * 0.3, 0))], 'LINEAR')
        tanks.append(tk)
    for k in range(6):
        x = -6 + k * 2.4
        s = guy((x, 2.6, 0), rotz=0, shirt="#556b2f", pants="#4b5320", hat="helmet", expr="angry", hairstyle="bald")
        keys(s.root, "location", [(1, (x, 5, 0)), (N, (x, 2.4, 0))], 'LINEAR')
        for side in (0, 1):
            keys(s.legs[side], "rotation_euler", [(f, ((0.45 if (f // 5 + side) % 2 else -0.45), 0, 0)) for f in range(1, N, 5)])
    c, t = camera(30)
    cam_move(c, t, [(1, N, (0, -6, 1.0), (0, -5.5, 0.9), (0, 4, 1.5), (0, 4, 1.6))])

def L22(N):  # Ma i carri armati vanno col Wi-Fi.
    reset(sky="#8ec5ff"); sun(); battlefield()
    for k, x in enumerate((-4.5, 0, 4.5)):
        tank((x, 4.5 + abs(x) * 0.3, 0))
        sp = spinner((x, 4.5 + abs(x) * 0.3, 3.1), s=1.5)
        spin(sp, 1, N, axis=1)
    for k in range(6):
        x = -6 + k * 2.4
        s = guy((x, 2.4, 0), shirt="#556b2f", pants="#4b5320", hat="helmet", expr="annoyed", hairstyle="bald")
        phone((0, -0.06, -0.62), s.arms[1]); pose_arm(s, 1, 1, rx=1.3, rz=-0.3)
    c, t = camera(30)
    cam_move(c, t, [(1, N, (0, -4.5, 2.2), (0, -4.0, 2.5), (0, 4, 2.0), (0, 4, 2.2))])

def L23(N):  # E il Wi-Fi ce l'hai solo tu.
    reset(sky="#8ec5ff"); sun(); battlefield()
    g = P((0, 0, 0), expr="smug"); sunglasses(g)
    arms_up(g, spread=2.75)
    r = router((0, 0, 2.55), s=1.1)
    w = wifi_symbol((0, 0.1, 3.6), s=1.2, color="#00e5ff", bars=3, emit=3)
    keys(w, "scale", [(1, (0.9, 0.9, 0.9)), (N // 2, (1.3, 1.3, 1.3)), (N, (1.0, 1.0, 1.0))])
    c, t = camera(32)
    cam_move(c, t, [(1, N, (0, -4.5, 1.2), (0, -4.0, 1.0), (0, 0, 2.2), (0, 0, 2.5))])
    point((0, -0.5, 3.4), energy=200, color="#00e5ff")

def L24(N):  # Vinci la guerra. Diventi re.
    reset(); sun(rot=(0.8, 0.1, 0.3)); throne_room()
    g = P((0, 2.3, 0), expr="laugh", crown=True)
    sit(g, 0.7)
    box((0, 0.2, 1.1), (0.7, 0.05, 1.0), "#c0392b", g.body)  # mantello
    arms_up(g)
    rnd = random.Random(4)
    for i in range(60):  # coriandoli
        cf = box((0, 0, 0), (0.08, 0.08, 0.01), rnd.choice(["#e74c3c", "#f1c40f", "#3498db", "#2ecc71", "#9b59b6"]))
        x, y = rnd.uniform(-2.5, 2.5), rnd.uniform(0, 2.5)
        f0 = rnd.randint(-N // 2, N // 3)
        keys(cf, "location", [(f0, (x, y, 5)), (f0 + N, (x + rnd.uniform(-.5, .5), y, -0.2))], 'LINEAR')
        keys(cf, "rotation_euler", [(f0, (0, 0, 0)), (f0 + N, (rnd.uniform(4, 12), rnd.uniform(4, 12), 0))], 'LINEAR')
    c, t = camera(30)
    cam_move(c, t, [(1, N, (0, -3.0, 1.6), (0, -2.4, 1.9), (0, 2.3, 1.7), (0, 2.3, 1.9))])

def oldP(expr="annoyed"):
    g = P((0, 2.3, 0), expr=expr, old=True, beard="#eeeeee", crown=True, hair=None)
    sit(g, 0.7)
    g.neck.rotation_euler = (0.15, 0, 0)
    return g

def L25(N):  # Trent'anni dopo, sul trono,
    reset(); sun(rot=(0.8, 0.1, 0.3), energy=2.0); throne_room()
    g = oldP("annoyed")
    pose_arm(g, 0, 1, rx=0.6, rz=0.1); pose_arm(g, 1, 1, rx=0.6, rz=-0.1)
    for i in range(10):  # ragnatele: fili grigi
        box((rnd_x := -0.7 + i * 0.15, 2.8, 2.6 + (i % 3) * 0.1), (0.01, 0.01, 0.6), "#dfe6e9")
    c, t = camera(30)
    cam_move(c, t, [(1, N, (0, -2.5, 1.5), (0, -2.1, 1.55), (0, 2.3, 1.5), (0, 2.3, 1.6))])

def L26(N):  # prendi il telefono.
    reset(); sun(rot=(0.8, 0.1, 0.3), energy=2.0); throne_room()
    g = oldP("neutral")
    ph = hold_phone_front(g, 0)
    keys(g.arms[0], "rotation_euler", [(1, (-0.4, 0, 0.2)), (int(N * 0.6), (-1.25, 0, 0.35))])
    c, t = camera(38)
    cam_move(c, t, [(1, N, (0.0, 0.3, 1.9), (0.0, 0.6, 1.95), (0, 2.3, 1.6), (0, 2.3, 1.7))])

def L27(N):  # Il Wi-Fi non va.
    reset(); sun(rot=(0.8, 0.1, 0.3), energy=2.0); throne_room()
    g = oldP("annoyed")
    hold_phone_front(g, 0)
    sp = spinner((0, 1.9, 2.9), s=0.4); spin(sp, 1, N, axis=1)
    sw = int(N * 0.55)
    set_expr(g, "scream", sw)
    c, t = camera(40)
    cam_move(c, t, [(1, N, (0, 0.2, 2.05), (0, 0.6, 2.05), (0, 2.3, 1.95), (0, 2.3, 2.0))])
    shake(c, sw, sw + 10, 0.05)


# ------------------------------------------------------------------ spezzoni aggiunti
def L28(N):  # Atterra in Francia, di testa.
    reset(sky="#8fd3ff"); sun(); outdoor(ground="#8fd14f")
    for (x, y) in [(-6, 10), (7, 12), (-12, 18)]: tree((x, y, 0), s=1.3)
    cyl((1.6, 1.5, 1.6), 0.05, 3.2, "#bdc3c7", seg=6)
    for k, c_ in enumerate(("#0055a4", "#ffffff", "#ef4135")):
        box((1.85 + k * 0.32, 1.5, 2.8), (0.32, 0.04, 0.75), c_)
    tc = technician((0, 0.5, 2.05), expr="scream")
    tc.root.rotation_euler = (math.pi, 0, 0.3)
    box((0, 0.5, 0.15), (1.4, 1.2, 0.3), "#7a5230", bevel=0.1)  # buca
    for side in (0, 1):
        keys(tc.legs[side], "rotation_euler", [(f, ((0.5 if (f // 4 + side) % 2 else -0.5), 0, 0)) for f in range(1, N + 1, 4)])
    dust((0, 0.5, 0.3), 1, max(8, N // 2), n=10)
    c, t = camera(32)
    cam_move(c, t, [(1, N, (0.2, -4.0, 1.5), (0.1, -3.5, 1.6), (0.4, 0.8, 1.6), (0.4, 0.8, 1.7))])
    shake(c, 1, 8, 0.08)

def cat_head(loc, s=1.0, col="#f39c12"):
    e = empty(loc, name="cat"); e.scale = (s, s, s)
    ico((0, 0, 0), 0.35, col, e, sub=1, scale=(1.1, 1, 0.95))
    for sx in (-1, 1):
        cyl((sx * 0.22, 0, 0.3), 0.13, 0.25, col, e, seg=4, r2=0.0)
        box((sx * 0.13, -0.32, 0.06), (0.06, 0.04, 0.1), "#1a1412", e)
    ico((0, -0.34, -0.05), 0.04, "#e84393", e, sub=1)
    return e

def L29(N):  # Tua nonna scarica tremila gattini al secondo.
    reset(); sun(); living_room(wall="#f8a5c2", floor_a="#fbe3d6", floor_b="#e9b8a0")
    couch((0, 0.9, 0), color="#6c5ce7")
    n = guy((0, 0.55, 0), shirt="#a29bfe", pants="#636e72", old=True, hairstyle="bob", hair="#dfe6e9", glasses=True, expr="laugh")
    sit(n, 0.55)
    hold_phone_front(n, 0)
    rnd = random.Random(8)
    for k in range(12):
        ct = cat_head((0, 0, 0), s=0.7, col=rnd.choice(["#f39c12", "#2d3436", "#dfe6e9", "#e17055"]))
        f0 = 1 + k * max(1, N // 14)
        p1 = (rnd.choice([-1, 1]) * rnd.uniform(0.9, 2.3), rnd.uniform(-0.6, 0.8), rnd.uniform(2.4, 4.3))
        keys(ct, "location", [(f0, (-0.3, -0.45, 0.95)), (f0 + 14, p1)])
        keys(ct, "scale", [(f0 - 1, (0.01, 0.01, 0.01)), (f0, (0.2, 0.2, 0.2)), (f0 + 8, (0.75, 0.75, 0.75))])
        keys(ct, "rotation_euler", [(f0, (0, 0, 0)), (f0 + 14, (0, rnd.uniform(-0.5, 0.5), rnd.uniform(-0.6, 0.6)))])
    c, t = camera(32)
    cam_move(c, t, [(1, N, (0, -4.2, 2.1), (0, -3.8, 2.3), (0, 0.5, 1.9), (0, 0.5, 2.3))])

def L30(N):  # Ti compri uno yacht a forma di router.
    reset(sky="#7fd3ff"); sun()
    box((0, 0, -0.1), (300, 300, 0.2), "#1e90ff")
    rnd = random.Random(2)
    for k in range(40):
        box((rnd.uniform(-20, 20), rnd.uniform(-5, 40), 0.02), (rnd.uniform(0.6, 1.6), 0.12, 0.03), "#d6f0ff")
    for (x, y, z, s_) in [(-12, 60, 14, 3), (15, 70, 18, 4)]: cloud((x, y, z), s_)
    y = empty((0, 2, 0), name="yacht")
    box((0, 0, 0.45), (7.0, 2.6, 0.9), "#ffffff", y, bevel=0.3)
    box((0, 0, 0.92), (7.2, 2.7, 0.08), "#c0392b", y)
    r = router((0.2, 0.1, 0.95), y, s=5.0)
    keys(y, "location", [(1, (-1.0, 2, 0)), (N, (1.0, 2, 0))], 'LINEAR')
    wobble(y, "rotation_euler", 0, 1, N, 0.03, 30, base=0)
    g = P((-2.2, -0.6, 0.95), expr="laugh"); g.root.parent = y; sunglasses(g)
    pose_arm(g, 1, 1, rx=0.2, ry=-2.6)
    wobble(g.arms[1], "rotation_euler", 1, 1, N, 0.3, 8, base=-2.6)
    c, t = camera(28)
    cam_move(c, t, [(1, N, (-2.2, -5.2, 2.6), (-1.4, -4.6, 2.5), (-0.6, 2, 1.8), (0.4, 2, 1.8))])

def L31(N):  # Prima legge: vietato spegnere e riaccendere.
    reset(); sun(rot=(0.8, 0.1, 0.3)); throne_room()
    g = P((0, 0.9, 0), expr="angry", crown=True)
    box((0, 0.2, 1.1), (0.7, 0.05, 1.0), "#c0392b", g.body)
    pose_arm(g, 0, 1, rx=0.9, rz=0.45); pose_arm(g, 1, 1, rx=0.9, rz=-0.45)
    sc_ = empty((0, 0.35, 1.0), name="scroll")
    box((0, 0, 0), (0.55, 0.02, 0.4), "#fdf2d0", sc_)
    for z in (0.21, -0.21): cyl((0, 0, z), 0.04, 0.62, "#c9a227", sc_, seg=8, rot=(0, math.pi / 2, 0))
    sg = empty((1.6, 2.2, 2.2), name="sign")
    box((0, 0, 0), (1.4, 0.1, 1.4), "#ffffff", sg, bevel=0.04)
    arc((0, -0.07, -0.05), 0.35, 0.47, math.radians(115), math.radians(425), 0.04, "#2d3436", sg)
    box((0, -0.08, 0.2), (0.11, 0.03, 0.45), "#2d3436", sg)
    ring_ = arc((0, -0.1, 0), 0.58, 0.68, 0, 2 * math.pi, 0.04, "#e74c3c", sg, seg=24)
    box((0, -0.11, 0), (1.25, 0.03, 0.1), "#e74c3c", sg, rot=(0, -0.8, 0))
    talk_head(g, 1, N, 0.08, 6)
    c, t = camera(32)
    cam_move(c, t, [(1, N, (0.6, -2.6, 1.8), (0.5, -2.2, 1.85), (0.5, 1.2, 1.7), (0.6, 1.2, 1.8))])

def L32(N):  # Il router lo mettono in un museo.
    reset(); sun(rot=(0.9, 0.1, 0.3))
    for i in range(-6, 7):
        for j in range(-4, 5):
            box((i, j - 0.5, -0.05), (1, 1, 0.1), "#ecf0f1" if (i + j) % 2 else "#bdc3c7")
    box((0, 3.1, 2.5), (14, 0.2, 5), "#c8a77e")
    for x in (-3.2, 3.2):
        box((x, 2.98, 2.4), (1.6, 0.06, 1.2), "#c9a227"); box((x, 2.94, 2.4), (1.4, 0.06, 1.0), rnd_col := "#74b9ff" if x < 0 else "#55efc4")
    box((0, 1.2, 0.6), (1.0, 1.0, 1.2), "#ffffff", bevel=0.03)
    r = router((0, 1.2, 1.2), s=1.3)
    for (x, z) in [(-0.6, 1.75), (0.6, 1.75)]: box((x, 1.2, z), (0.04, 1.2, 1.1), "#d0ecff")
    box((0, 1.2, 2.3), (1.24, 1.24, 0.04), "#d0ecff"); box((0, 0.6, 1.75), (1.2, 0.04, 0.04), "#d0ecff")
    for x in (-1.3, 1.3):
        cyl((x, 0.2, 0.45), 0.05, 0.9, "#c9a227", seg=6); ico((x, 0.2, 0.95), 0.08, "#c9a227", sub=1)
    box((0, 0.2, 0.8), (2.6, 0.06, 0.06), "#c0392b")
    box((0, 0.55, 0.15), (0.7, 0.02, 0.25), "#2d3436")
    point((0, 0.6, 3.2), energy=120, color="#fff3c4")
    vs = [guy((-1.0, -0.4, 0), rotz=math.pi + 0.5, shirt="#e17055", hairstyle="bob", hair="#6d4c41", expr="shock"),
          guy((1.1, -0.3, 0), rotz=math.pi - 0.4, shirt="#0984e3", glasses=True, expr="shock", old=True)]
    c, t = camera(32)
    cam_move(c, t, [(1, N, (0, -5.6, 2.3), (0, -4.8, 2.1), (0, 1.0, 1.3), (0, 1.0, 1.35))])

SHOTS = {i: globals()[f"L{i}"] for i in range(33)}

if __name__ == "__main__":
    i = int(sys.argv[1]); mode = sys.argv[2] if len(sys.argv) > 2 else "still"
    N = int(sys.argv[3]) if len(sys.argv) > 3 else 48
    SHOTS[i](N)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, N
    if mode == "still":
        for fr in [int(a) for a in (sys.argv[4].split(",") if len(sys.argv) > 4 else [str(N // 2)])]:
            sc.frame_set(fr)
            sc.render.filepath = f"/home/claude/wifi/stills/L{i:02d}_{fr:03d}.png"
            bpy.ops.render.render(write_still=True)
    else:
        import os; os.makedirs(f"/home/claude/wifi/frames/L{i:02d}", exist_ok=True)
        done = 0
        for fr in range(1, N + 1):
            fp = f"/home/claude/wifi/frames/L{i:02d}/f{fr:04d}.png"
            if os.path.exists(fp): continue
            sc.frame_set(fr); sc.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            done += 1
            if done >= 40: break
