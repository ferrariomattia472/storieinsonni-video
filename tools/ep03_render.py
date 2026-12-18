import sys, json, os, math, subprocess
sys.path.insert(0, "/home/claude/storia2")
import numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import render as R  # helpers from episode 1

W, H, FPS = R.W, R.H, R.FPS
OUT = "/home/claude/storia4/out"; os.makedirs(OUT, exist_ok=True)
VO = "/home/claude/voce3"
info = json.load(open(f"{VO}/lines.json"))
LINES = [info[str(i)] for i in range(len(info))]
for i, l in enumerate(LINES): l["file"] = f"{VO}/l{i:02d}.wav"
smooth, ease, kb, comp, bgr, radial = R.smooth, R.ease, R.kb, R.comp, R.bgr, R.radial
rng = np.random.default_rng(5)

# ---------- new layers ----------
def under_up_layer():
    """POV from under the bed, looking up at slats and springs."""
    im = Image.new("RGB", (W, H), (5, 6, 10)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 1180], fill=(12, 14, 22))
    for k in range(-20, 40):  # spring mesh
        x = k * 60
        d.line([(x, 0), (x + 700, 1180)], fill=(22, 25, 38), width=3)
        d.line([(x + 700, 0), (x, 1180)], fill=(22, 25, 38), width=3)
    for y in range(40, 1180, 190):  # slats
        d.rectangle([0, y, W, y + 78], fill=(26, 29, 44)); d.rectangle([0, y + 78, W, y + 90], fill=(6, 7, 11))
    d.rectangle([0, 1180, W, 1210], fill=(2, 2, 4))
    for y in range(1210, H):  # floor fading to a thin strip of room light at the bottom
        c = int(6 + 16 * ((y - 1210) / (H - 1210)) ** 3)
        d.line([0, y, W, y], fill=(c, c + 2, c + 8))
    im = im.filter(ImageFilter.GaussianBlur(2))
    return bgr(im)

def out_view_layer(day=True):
    """From under the bed, looking out into the room at floor level."""
    wall = (52, 58, 78) if day else (14, 16, 27)
    floor = (40, 42, 56) if day else (16, 18, 28)
    im = Image.new("RGB", (W, H), wall); d = ImageDraw.Draw(im)
    for y in range(1180, 1520):
        k = (y - 1180) / 340; c = tuple(int(floor[i] * (1 - 0.75 * k)) for i in range(3)); d.line([0, y, W, y], fill=c)
    d.rectangle([0, 1520, W, H], fill=(5, 6, 9))  # floor under the bed (close to camera)
    if day:  # wardrobe and baseboard
        d.rectangle([640, 560, 980, 1185], fill=(30, 33, 46)); d.line([810, 560, 810, 1185], fill=(18, 20, 28), width=4)
    else:
        d.rectangle([640, 560, 980, 1185], fill=(9, 10, 17))
    d.rectangle([0, 1170, W, 1186], fill=tuple(int(c * 0.6) for c in wall))
    d.rectangle([0, 0, W, 520], fill=(3, 3, 6))  # bed frame side, from below
    d.rectangle([0, 500, W, 545], fill=(1, 1, 2))
    d.rectangle([30, 520, 95, H], fill=(2, 2, 4)); d.rectangle([W - 95, 520, W - 30, H], fill=(2, 2, 4))
    im = bgr(im)
    if day: im = cv2.add(im, radial(300, 820, 650, 520, (40, 40, 34), 1.6))
    return im

def legs_sprite():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for cx in (470, 610):
        d.polygon([(cx - 42, 0), (cx + 42, 0), (cx + 34, 1150), (cx - 30, 1150)], fill=(5, 5, 8, 255))
        d.ellipse([cx - 40, 1130, cx + 70, 1195], fill=(5, 5, 8, 255))
    return np.array(im)

def mirror_layer():
    im = Image.new("RGB", (W, H), (40, 44, 60)); d = ImageDraw.Draw(im)
    d.rectangle([0, 1420, W, H], fill=(18, 20, 28))
    d.rectangle([280, 260, 800, 1240], fill=(8, 8, 12))
    d.rectangle([304, 284, 776, 1216], fill=(62, 70, 92))
    for k in range(3):  # sheen
        x = 330 + k * 70
        d.polygon([(x, 284), (x + 40, 284), (x + 230, 1216), (x + 190, 1216)], fill=(70, 79, 102))
    d.ellipse([440, 500, 640, 750], fill=(7, 7, 11))  # reflected head
    d.rectangle([505, 730, 575, 800], fill=(7, 7, 11))
    d.polygon([(330, 1216), (360, 900), (440, 800), (640, 800), (720, 900), (750, 1216)], fill=(7, 7, 11))
    d.rectangle([380, 1240, 700, 1300], fill=(14, 15, 22))  # sink shelf
    im = bgr(im)
    return cv2.add(im, radial(540, 650, 500, 600, (30, 30, 26), 1.5))

SMILE = {}
def smile_sprite(s):
    q = round(s * 20) / 20
    if q in SMILE: return SMILE[q]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w = 40 + 160 * q  # wider than a smile should be
    d.arc([540 - w / 2, 600 - 30 - 25 * q, 540 + w / 2, 690 + 10 * q], 15, 165, fill=(225, 225, 215, 255), width=6)
    for ex in (505, 575): d.ellipse([ex - 6, 598, ex + 6, 606], fill=(200, 205, 215, 255))
    im = Image.alpha_composite(im.filter(ImageFilter.GaussianBlur(6)), im)
    SMILE[q] = np.array(im); return SMILE[q]

def door_open_layer(open_w):
    im = Image.new("RGB", (W, H), (10, 11, 18)); d = ImageDraw.Draw(im)
    d.rectangle([0, 1450, W, H], fill=(6, 7, 11))
    d.rectangle([330, 400, 750, 1460], fill=(4, 4, 7))
    if open_w > 0:
        x1 = 360 + int(360 * open_w)
        d.rectangle([360, 430, x1, 1460], fill=(150, 146, 136))
        d.polygon([(360, 1460), (x1, 1460), (x1 + 200 * open_w, H), (300, H)], fill=(30, 30, 32))
    d.rectangle([720 if open_w > 0 else 360, 430, 720, 1460], fill=(16, 18, 28))
    return bgr(im)

def mom_sprite():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([590, 640, 680, 740], fill=(30, 28, 30, 255))
    d.polygon([(560, 1460), (585, 780), (685, 780), (705, 1460)], fill=(30, 28, 30, 255))
    return im

def mom_arm(t):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    a = math.radians(-60 + 18 * math.sin(t * 7))
    x0, y0 = 595, 820; x1, y1 = x0 - 140 * math.cos(a), y0 + 140 * math.sin(a)
    d.line([(x0, y0), (x1, y1)], fill=(30, 28, 30, 255), width=26); d.ellipse([x1 - 18, y1 - 18, x1 + 18, y1 + 18], fill=(30, 28, 30, 255))
    return np.array(im)

def boy_back_sprite():
    im = Image.new("RGBA", (500, 1100), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([170, 0, 330, 170], fill=(3, 3, 5, 255))
    d.polygon([(90, 1100), (110, 250), (180, 190), (320, 190), (390, 250), (410, 1100)], fill=(3, 3, 5, 255))
    d.rounded_rectangle([140, 240, 360, 560], 40, fill=(10, 10, 16, 255))  # backpack
    d.line([(180, 240), (160, 200)], fill=(10, 10, 16, 255), width=14); d.line([(320, 240), (340, 200)], fill=(10, 10, 16, 255), width=14)
    return im
BOY_BACK = boy_back_sprite()
MOM = np.array(mom_sprite())

def arm_sprite(reach, y_tip=1150):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    yt = H + (y_tip - H) * reach
    d.polygon([(420, H), (660, H), (590, yt + 60), (500, yt + 60)], fill=(9, 10, 15, 255))
    d.ellipse([480, yt - 20, 610, yt + 90], fill=(9, 10, 15, 255))
    for fx in (490, 525, 560, 592): d.rounded_rectangle([fx, yt - 60, fx + 26, yt + 20], 12, fill=(9, 10, 15, 255))
    return np.array(im)

def palms_sprite():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for cx in (370, 710):
        d.rounded_rectangle([cx - 85, 950, cx + 85, 1130], 50, fill=(8, 9, 14, 255))
        for k, fx in enumerate((-80, -38, 4, 46)):
            top = 760 + [40, 0, 10, 50][k]
            d.rounded_rectangle([cx + fx, top, cx + fx + 36, 990], 18, fill=(8, 9, 14, 255))
        d.rounded_rectangle([cx + 70 if cx < 540 else cx - 120, 1000, cx + 120 if cx < 540 else cx - 70, 1060], 24, fill=(8, 9, 14, 255))
        d.polygon([(cx - 70, 1110), (cx + 70, 1110), (cx + 60, H), (cx - 80, H)], fill=(8, 9, 14, 255))
    return np.array(im)

def glass_sheen():
    im = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([95, 545, W - 95, 1520], fill=(14, 20, 30))
    for x in (180, 260, 700):
        d.polygon([(x, 545), (x + 50, 545), (x + 190, 1520), (x + 140, 1520)], fill=(46, 58, 78))
    return bgr(im.filter(ImageFilter.GaussianBlur(8)))

def ripple(fr, cx, cy, age, amp=1.0):
    if age < 0 or age > 1.2: return fr
    ov = np.zeros_like(fr)
    for k in range(3):
        r = 40 + 380 * (age - 0.12 * k)
        if r > 0: cv2.ellipse(ov, (int(cx), int(cy)), (int(r), int(r * 0.6)), 0, 0, 360, (120, 105, 90), 5, cv2.LINE_AA)
    ov = cv2.GaussianBlur(ov, (0, 0), 4)
    return cv2.addWeighted(fr, 1, ov, amp * (1 - age / 1.2), 0)

def phone_floor_sprite(lit):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(460, 1190), (640, 1190), (676, 1258), (430, 1258)], fill=(10, 10, 12, 255))
    if lit: d.polygon([(471, 1195), (630, 1195), (661, 1252), (443, 1252)], fill=(170, 200, 255, 255))
    return np.array(im)

def shoulder_layer(base):
    im = Image.fromarray(cv2.cvtColor(base, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
    d.ellipse([-120, 620, 330, 1010], fill=(3, 3, 5))  # head on the floor (left, foreground)
    d.polygon([(0, 1000), (200, 930), (520, 960), (700, 1100), (760, 1300), (0, 1300)], fill=(3, 3, 5))
    rim = Image.new("L", (W, H), 0); rd = ImageDraw.Draw(rim)
    rd.polygon([(200, 925), (520, 955), (700, 1095), (760, 1295), (745, 1300), (690, 1110), (515, 975), (200, 945)], fill=110)
    rim = rim.filter(ImageFilter.GaussianBlur(10))
    im = Image.composite(Image.new("RGB", (W, H), (110, 140, 200)), im, rim)
    return bgr(im)

def pale_hand_sprite():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = (150, 156, 172, 255); c2 = (112, 118, 134, 255)
    d.polygon([(W + 20, 790), (W + 20, 850), (560, 958), (545, 918)], fill=c2)  # thin forearm out of the dark
    d.ellipse([440, 905, 575, 985], fill=c)  # back of the hand, resting on the shoulder
    for (x0, y0, x1, y1) in [(455, 915, 360, 952), (450, 935, 345, 985), (455, 955, 360, 1012), (468, 972, 395, 1030)]:
        d.line([(x0, y0), (x1, y1)], fill=c, width=19); d.ellipse([x1 - 10, y1 - 10, x1 + 10, y1 + 10], fill=c)
    d.line([(520, 975), (470, 1010)], fill=c, width=20)  # thumb
    return np.array(im.filter(ImageFilter.GaussianBlur(2.5)))

def lock2(notif=None, sender="Marco", time_txt="3:17", date="venerdì 19 dicembre"):
    sw, sh = 520, 1080
    im = Image.new("RGB", (sw, sh)); d = ImageDraw.Draw(im)
    for y in range(sh):
        c = int(18 + 30 * (y / sh)); d.line([0, y, sw, y], fill=(c // 2, c // 2 + 4, c + 20))
    d.text((sw / 2, 90), date, font=ImageFont.truetype(R.FS, 24), fill=(220, 225, 240), anchor="mm")
    d.text((sw / 2, 190), time_txt, font=ImageFont.truetype(R.FB, 120), fill=(240, 242, 250), anchor="mm")
    if notif:
        d.rounded_rectangle([24, 330, sw - 24, 480], 30, fill=(60, 64, 78))
        d.rounded_rectangle([44, 352, 92, 400], 12, fill=(52, 199, 89))
        d.text((108, 352), sender, font=ImageFont.truetype(R.FB, 26), fill=(255, 255, 255))
        d.text((sw - 44, 354), "ora", font=ImageFont.truetype(R.FS, 20), fill=(190, 190, 200), anchor="ra")
        d.text((108, 400), notif, font=ImageFont.truetype(R.FS, 28), fill=(235, 235, 240))
    return im

UBUP = under_up_layer()
OUT_DAY = out_view_layer(True)
OUT_NIGHT = out_view_layer(False)
LEGS = legs_sprite()
MIRROR = mirror_layer()
ARM_CACHE = {}
PALMS = palms_sprite()
SHEEN = glass_sheen()
PH_OFF, PH_ON = phone_floor_sprite(False), phone_floor_sprite(True)
FLOOR_GLOW = radial(550, 1160, 620, 520, (70, 95, 160), 1.5)
NIGHT_ON = OUT_NIGHT.copy(); comp(NIGHT_ON, PH_ON, 0, 0, 1)
NIGHT_OFF = OUT_NIGHT.copy(); comp(NIGHT_OFF, PH_OFF, 0, 0, 1)
SHOULDER_ON = shoulder_layer(cv2.addWeighted(NIGHT_ON, 1, FLOOR_GLOW, 0.75, 0))
SHOULDER_OFF = shoulder_layer(NIGHT_OFF)
PALE = pale_hand_sprite()
SCR = {"plain": lock2(None), "msg": lock2("Ti piace il tuo nuovo posto?")}
DUST = [(rng.uniform(0, W), rng.uniform(0, 1250), rng.uniform(1.5, 4), rng.uniform(-14, 14), rng.uniform(4, 18), rng.uniform(0, 6.3)) for _ in range(70)]

def dust(fr, t, k=1.0):
    ov = np.zeros_like(fr)
    for x, y, r, vx, vy, ph in DUST:
        xx = (x + vx * t + 12 * math.sin(t * 0.7 + ph)) % W; yy = (y + vy * t) % 1250
        cv2.circle(ov, (int(xx), int(yy)), int(r), (95, 100, 110), -1, cv2.LINE_AA)
    return cv2.addWeighted(fr, 1, cv2.GaussianBlur(ov, (0, 0), 1.5), 0.55 * k, 0)

# ---------- timeline from voice ----------
SC = {1: 6.2, 2: 3.6, 3: 3.8, 4: 5.6, 5: 5.6, 6: 5.4, 7: 2.8, 8: 4.2, 9: 3.8, 10: 4.4, 11: 4.2, 12: 3.6}
LEAD = {1: 0.8, 2: 0.3, 3: 0.4, 4: 0.3, 5: 0.3, 6: 0.3, 7: 0.3, 8: 0.4, 9: 0.9, 10: 0.4, 11: 0.4}
TAIL = {1: 0.5, 2: 0.7, 3: 0.9, 4: 0.8, 5: 0.9, 6: 0.6, 7: 0.7, 8: 0.6, 9: 1.0, 10: 0.9, 11: 1.8}
GAP = 0.3
placed = {}
for sc in range(1, 12):
    t = LEAD[sc]; lst = []
    for l in LINES:
        if l["scene"] == sc:
            lst.append((t, t + l["dur"], l)); t += l["dur"] + GAP
    placed[sc] = lst
    end = lst[-1][1] if lst else 0
    SC[sc] = max(SC[sc], end + TAIL[sc])

# ---------- scenes ----------
def sc1(f, t, D):  # wakes up under the bed
    eye = smooth((t - 0.2) / 1.4)
    fr = dust(UBUP, t)
    fr = cv2.convertScaleAbs(fr, alpha=0.35 + 0.75 * eye)
    if 0.9 < t < 1.05: fr = (fr * 0.3).astype(np.uint8)  # blink
    return kb(fr, 1.12 - 0.08 * smooth(t / D), 540, 700)

def sc2(f, t, D):
    fr = dust(UBUP, t + 8)
    return kb(fr, 1.0 + 0.06 * smooth(t / D), 540, 900, dx=40 * math.sin(t * 1.3))

def sc3(f, t, D):  # the other Marco gets up
    fr = dust(OUT_DAY, t, 0.6)
    drop = ease((t - 0.5) / 0.35)
    if drop > 0: comp(fr, LEGS, 0, -650 * (1 - drop) + (8 if 0.85 < t < 0.95 else 0), 1)
    return kb(fr, 1.0 + 0.05 * smooth(t / D), 540, 1100)

def sc4(f, t, D):  # mirror smile
    fr = MIRROR.copy()
    s = smooth((t - 0.6) / (D - 1.2))
    comp(fr, smile_sprite(s), 0, 0, smooth((t - 0.4) / 0.4))
    return kb(fr, 1.0 + 1.1 * smooth(t / D), 540, 640)

def sc5(f, t, D):  # leaves for school
    close0 = D - 1.1
    ow = 1 - smooth((t - close0) / 0.5)
    fr = door_open_layer(ow)
    if ow > 0.05:
        x0 = 360; x1 = 360 + int(360 * ow)
        lay = fr.copy(); comp(lay, MOM, 0, 0, 1); comp(lay, mom_arm(t), 0, 0, 1)
        fr[430:1460, x0:x1] = lay[430:1460, x0:x1]
        p = smooth(t / (close0 - 0.2))
        sc_ = 1.15 - 0.55 * p
        bw, bh = int(500 * sc_), int(1100 * sc_)
        spr = np.array(BOY_BACK.resize((bw, bh)))
        cx = 470 + 60 * p; by = 1900 - 440 * p
        a = 1 - smooth((p - 0.85) / 0.15)
        tmp = fr.copy(); comp(tmp, spr, cx - bw / 2, by - bh, 1)
        fr = cv2.addWeighted(fr, 1 - a, tmp, a, 0)
    return kb(fr, 1.05 - 0.04 * smooth(t / D), 540, 1000)

def arm(reach):
    q = round(reach * 40) / 40
    if q not in ARM_CACHE: ARM_CACHE[q] = arm_sprite(q)
    return ARM_CACHE[q]

T_HIT = None
def sc6(f, t, D):  # crawls out, hits invisible glass
    th = placed[6][1][0] + 0.15
    fr = OUT_DAY.copy()
    reach = 0.15 + 0.85 * smooth(t / th) if t < th else 1.0 - 0.06 * ease((t - th) / 0.15) * (1 - smooth((t - th - 0.2) / 0.6))
    comp(fr, arm(reach), 0, 0, 1)
    if t > th: fr = cv2.addWeighted(fr, 1, SHEEN, 0.5 * (1 - 0.5 * smooth((t - th) / 1.5)), 0)
    fr = ripple(fr, 545, 1130, t - th, 1.2)
    sh = 12 * math.sin(t * 70) * (1 - smooth((t - th) / 0.3)) if t > th else 0
    return kb(fr, 1.02 + 0.08 * smooth(t / D), 540, 1050, dx=sh)

def sc7(f, t, D):  # palms on glass
    fr = cv2.addWeighted(OUT_DAY, 1, SHEEN, 0.65, 0)
    knocks = [0.25, 0.55, 0.85]
    sh = sum(10 * math.sin((t - k) * 80) * (1 - smooth((t - k) / 0.2)) for k in knocks if t > k)
    comp(fr, PALMS, sh, 0, 1)
    for k, x in zip(knocks, (370, 710, 540)): fr = ripple(fr, x, 1000, t - k, 0.9)
    return kb(fr, 1.04 + 0.08 * smooth(t / D), 540, 1000)

def sc8(f, t, D):  # 3:17, phone lights up under the bed
    t_on = placed[8][0][1] - 0.6
    if t < t_on: fr = NIGHT_OFF.copy()
    else:
        fr = cv2.addWeighted(NIGHT_ON, 1, FLOOR_GLOW, 0.75 * smooth((t - t_on) / 0.2), 0)
    sh = 6 * math.sin(t * 95) if t_on < t < t_on + 0.6 else 0
    return kb(fr, 1.0 + 0.2 * smooth(t / D), 550, 1220, dx=sh)

def sc9(f, t, D):
    t_n = 0.45
    scr = SCR["msg"] if t > t_n else SCR["plain"]
    fr = R.phone_closeup(t, scr, 1.0, 9 if t_n < t < t_n + 0.6 else 0)
    return kb(fr, 1.0 + 0.1 * smooth((t - t_n) / max(0.1, D - t_n)), W / 2, 600)

def sc10(f, t, D):  # a hand touches his shoulder
    fr = SHOULDER_ON.copy()
    th = placed[10][0][0] + 1.3
    p = smooth((t - (th - 1.4)) / 1.4)
    if p > 0: comp(fr, PALE, 260 * (1 - p), -20 * (1 - p), min(1, p * 1.4))
    return kb(fr, 1.0 + 0.12 * smooth(t / D), 470, 900)

def sc11(f, t, D):
    off = placed[11][0][1] + 0.4
    base = SHOULDER_ON if t < off else SHOULDER_OFF
    fr = base.copy(); comp(fr, PALE, 0, 0, 1 if t < off else 0.5)
    fr = cv2.convertScaleAbs(fr, alpha=1 - 0.75 * smooth((t - off) / 0.8))
    if t > D - 0.35: fr[:] = 0
    return kb(fr, 1.12 + 0.45 * smooth(t / D), 470, 920)

FE1 = ImageFont.truetype(R.FB, 92); FE2 = ImageFont.truetype(R.FS, 50)
E1 = np.array(R.text_sprite("PARTE 4 DOMANI", FE1, R.RED, maxw=1000)); E2 = np.array(R.text_sprite("Segui @storieinsonni", FE2, R.NARR))
def sc12(f, t, D):
    fr = np.zeros((H, W, 3), np.uint8)
    comp(fr, E1, 0, 780, ease((t - 0.2) / 0.6)); comp(fr, E2, 0, 930, ease((t - 0.8) / 0.5))
    return fr

FN = {1: sc1, 2: sc2, 3: sc3, 4: sc4, 5: sc5, 6: sc6, 7: sc7, 8: sc8, 9: sc9, 10: sc10, 11: sc11, 12: sc12}
STARTS = {}; s = 0
for sc in range(1, 13): STARTS[sc] = s / FPS; s += int(round(SC[sc] * FPS))
TOTAL = s / FPS

def subs_for(sc):
    return [(t0 - 0.05, t1 + 0.15, R.sub(l["text"].replace("...", "…"), l["who"])) for t0, t1, l in placed.get(sc, [])]
subs_for_cache = {sc: subs_for(sc) for sc in range(1, 13)}

def frame(sc, f, t):
    D = SC[sc]
    fr = FN[sc](f, t, D)
    fr = cv2.multiply(fr, R.VIG3, scale=1 / 255)
    cv2.add(fr, R.GRAIN[(int(STARTS[sc] * FPS) + f) % 6], dst=fr)
    for a, b, spr in subs_for_cache[sc]:
        al = min(ease((t - a) / 0.15), 1 - ease((t - (b - 0.12)) / 0.12))
        comp(fr, spr, 0, R.SUBY, al)
    k = min(1, t / 0.15, (D - t) / 0.15)
    if k < 1: fr = (fr.astype(np.uint16) * int(max(k, 0) * 255) // 255).astype(np.uint8)
    return fr

def render(sc):
    D = SC[sc]; N = int(round(D * FPS))
    tmp = f"{OUT}/s{sc:02d}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "24", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-f", "mp4", tmp], stdin=subprocess.PIPE)
    for f in range(N): p.stdin.write(frame(sc, f, f / FPS).tobytes())
    p.stdin.close(); p.wait(); assert p.returncode == 0
    os.rename(tmp, f"{OUT}/s{sc:02d}.mp4")

def audio():
    sr = 44100; n = int(TOTAL * sr); tA = np.arange(n) / sr
    a = 0.09 * np.sin(2 * np.pi * 55 * tA) + 0.05 * np.sin(2 * np.pi * 82.4 * tA + .3) + 0.025 * np.sin(2 * np.pi * 116.5 * tA)
    a *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.1 * tA)
    a += np.convolve(np.random.default_rng(4).normal(0, 1, n), np.ones(220) / 220, mode="same") * 0.22
    def add(t0, sig):
        st = int(t0 * sr); e = min(n, st + len(sig))
        if st < n: a[st:e] += sig[:e - st]
    def tone(L, fq, amp, dec): tt = np.arange(int(L * sr)) / sr; return amp * np.sin(2 * np.pi * fq * tt) * np.exp(-tt * dec)
    def ping(t0): add(t0, tone(.35, 1320, .2, 14)); add(t0 + .17, tone(.35, 1760, .2, 14))
    def buzz(t0):
        tt = np.arange(int(.6 * sr)) / sr; add(t0, 0.18 * np.sign(np.sin(2 * np.pi * 150 * tt)) * (np.sin(2 * np.pi * 12 * tt) > 0) * np.exp(-tt * 1.5))
    def hit(t0, amp=.55): tt = np.arange(int(1.8 * sr)) / sr; add(t0, amp * np.sin(2 * np.pi * (50 - 12 * tt) * tt) * np.exp(-tt * 2.2))
    def beat(t0): add(t0, tone(.25, 45, .35, 18)); add(t0 + .22, tone(.25, 45, .35, 18))
    def knock(t0, amp=.3):
        tt = np.arange(int(.25 * sr)) / sr
        add(t0, amp * (np.sin(2 * np.pi * 180 * tt) + 0.5 * np.random.default_rng(int(t0 * 100)).normal(0, 1, len(tt))) * np.exp(-tt * 30))
        add(t0, tone(.4, 2400, .05, 9))  # glassy ring
    S = STARTS
    hit(S[1] + 0.3, 0.6)
    for k in range(int(SC[2] / 0.55)): beat(S[2] + k * 0.55)
    knock(S[3] + 0.88, 0.35); knock(S[3] + 0.95, 0.25)  # feet on the floor
    hit(S[4] + SC[4] * 0.55, 0.5)
    knock(S[5] + SC[5] - 0.75, 0.4)  # door closes
    th = S[6] + placed[6][1][0] + 0.15; knock(th, 0.45); hit(th, 0.4)
    for k in (0.25, 0.55, 0.85): knock(S[7] + k, 0.4)
    t = S[8] + placed[8][0][1] - 0.6; ping(t); buzz(t)
    ping(S[9] + 0.45); buzz(S[9] + 0.45)
    hit(S[10] + placed[10][0][0] + 1.3, 0.85)
    for k in range(int(SC[11] / 0.5)): beat(S[11] + k * 0.5)
    hit(S[11] + SC[11] - 0.35, 0.9)
    a *= np.clip(tA / 1.0, 0, 1) * np.clip((TOTAL - tA) / 1.2, 0, 1)
    bg = a * 0.45
    vo = np.zeros(n)
    for sc, lst in placed.items():
        for t0, t1, l in lst:
            y, vsr = sf.read(l["file"], dtype="float32")
            if vsr != sr:
                idx = np.arange(0, len(y), vsr / sr); y = np.interp(idx, np.arange(len(y)), y)
            st = int((S[sc] + t0) * sr); e = min(n, st + len(y)); vo[st:e] += y[:e - st]
    vo = vo / max(1e-6, np.abs(vo).max()) * 0.85
    mix = bg + vo
    mix = mix / max(1, np.abs(mix).max() / 0.95)
    sf.write(f"{OUT}/audio.wav", mix.astype(np.float32), sr)

def still(sc, t, path): cv2.imwrite(path, frame(sc, int(t * FPS), t))

if __name__ == "__main__":
    cmd = sys.argv[1]
    print("TOTAL", round(TOTAL, 2), {k: round(v, 2) for k, v in SC.items()})
    if cmd == "stills":
        for sc in range(1, 13):
            t = SC[sc] * 0.8
            if sc == 11: t = placed[11][0][0] + 0.5
            still(sc, t, f"{OUT}/st{sc:02d}.jpg")
    elif cmd == "one":
        render(int(sys.argv[2]))
    elif cmd == "all":
        for sc in range(1, 13): render(sc)
        audio()
