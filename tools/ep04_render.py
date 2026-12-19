import sys, json, os, math, subprocess
sys.path.insert(0, "/home/claude/storia2")
import numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import render as R  # helpers from episode 1

W, H, FPS = R.W, R.H, R.FPS
OUT = "/home/claude/storia5/out"; os.makedirs(OUT, exist_ok=True)
VO = "/home/claude/voce4"
info = json.load(open(f"{VO}/lines.json"))
LINES = [info[str(i)] for i in range(len(info))]
for i, l in enumerate(LINES): l["file"] = f"{VO}/l{i:02d}.wav"
smooth, ease, kb, comp, bgr, radial = R.smooth, R.ease, R.kb, R.comp, R.bgr, R.radial
rng = np.random.default_rng(9)
NSC = 13  # scene 13 = end card

# ---------- layers reused from episode 3 ----------
def under_up_layer():
    im = Image.new("RGB", (W, H), (5, 6, 10)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 1180], fill=(12, 14, 22))
    for k in range(-20, 40):
        x = k * 60
        d.line([(x, 0), (x + 700, 1180)], fill=(22, 25, 38), width=3)
        d.line([(x + 700, 0), (x, 1180)], fill=(22, 25, 38), width=3)
    for y in range(40, 1180, 190):
        d.rectangle([0, y, W, y + 78], fill=(26, 29, 44)); d.rectangle([0, y + 78, W, y + 90], fill=(6, 7, 11))
    d.rectangle([0, 1180, W, 1210], fill=(2, 2, 4))
    for y in range(1210, H):
        c = int(6 + 16 * ((y - 1210) / (H - 1210)) ** 3)
        d.line([0, y, W, y], fill=(c, c + 2, c + 8))
    return bgr(im.filter(ImageFilter.GaussianBlur(2)))

def out_view_night():
    wall, floor = (14, 16, 27), (16, 18, 28)
    im = Image.new("RGB", (W, H), wall); d = ImageDraw.Draw(im)
    for y in range(1180, 1520):
        k = (y - 1180) / 340; c = tuple(int(floor[i] * (1 - 0.75 * k)) for i in range(3)); d.line([0, y, W, y], fill=c)
    d.rectangle([0, 1520, W, H], fill=(5, 6, 9))
    d.rectangle([640, 560, 980, 1185], fill=(9, 10, 17))
    d.rectangle([0, 1170, W, 1186], fill=tuple(int(c * 0.6) for c in wall))
    d.rectangle([0, 0, W, 520], fill=(3, 3, 6)); d.rectangle([0, 500, W, 545], fill=(1, 1, 2))
    d.rectangle([30, 520, 95, H], fill=(2, 2, 4)); d.rectangle([W - 95, 520, W - 30, H], fill=(2, 2, 4))
    return bgr(im)

def phone_floor_sprite():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(460, 1190), (640, 1190), (676, 1258), (430, 1258)], fill=(10, 10, 12, 255))
    d.polygon([(471, 1195), (630, 1195), (661, 1252), (443, 1252)], fill=(170, 200, 255, 255))
    return np.array(im)

def shoulder_layer(base):
    im = Image.fromarray(cv2.cvtColor(base, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
    d.ellipse([-120, 620, 330, 1010], fill=(3, 3, 5))
    d.polygon([(0, 1000), (200, 930), (520, 960), (700, 1100), (760, 1300), (0, 1300)], fill=(3, 3, 5))
    rim = Image.new("L", (W, H), 0); rd = ImageDraw.Draw(rim)
    rd.polygon([(200, 925), (520, 955), (700, 1095), (760, 1295), (745, 1300), (690, 1110), (515, 975), (200, 945)], fill=110)
    rim = rim.filter(ImageFilter.GaussianBlur(10))
    im = Image.composite(Image.new("RGB", (W, H), (110, 140, 200)), im, rim)
    return bgr(im)

def pale_hand_sprite():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = (150, 156, 172, 255); c2 = (112, 118, 134, 255)
    d.polygon([(W + 20, 790), (W + 20, 850), (560, 958), (545, 918)], fill=c2)
    d.ellipse([440, 905, 575, 985], fill=c)
    for (x0, y0, x1, y1) in [(455, 915, 360, 952), (450, 935, 345, 985), (455, 955, 360, 1012), (468, 972, 395, 1030)]:
        d.line([(x0, y0), (x1, y1)], fill=c, width=19); d.ellipse([x1 - 10, y1 - 10, x1 + 10, y1 + 10], fill=c)
    d.line([(520, 975), (470, 1010)], fill=c, width=20)
    return np.array(im.filter(ImageFilter.GaussianBlur(2.5)))

# ---------- new layers ----------
def girl_layer(blink=False):
    """Giulia's pale face in the dark under the bed, lit from below by the phone."""
    im = Image.new("RGB", (W, H), (4, 5, 8)); d = ImageDraw.Draw(im)
    for y in range(0, 420, 150):  # slats just above her head
        d.rectangle([0, y, W, y + 70], fill=(14, 16, 25)); d.rectangle([0, y + 70, W, y + 80], fill=(3, 3, 5))
    d.rectangle([0, 1250, W, H], fill=(3, 3, 5))
    # hair (behind the face), with a faint cold rim so it reads against the dark
    hair = [(290, 1250), (320, 700), (360, 540), (440, 450), (540, 420), (640, 450), (720, 540), (760, 700), (790, 1250)]
    d.polygon(hair, fill=(15, 17, 27))
    for k in range(14):
        x0 = 330 + k * 32; d.line([(540 + (x0 - 540) * 0.3, 440), (x0, 760), (x0 - 20 + k * 3, 1250)], fill=(22, 25, 38), width=3)
    face = Image.new("L", (W, H), 0); fd = ImageDraw.Draw(face)
    fd.ellipse([425, 520, 655, 830], fill=255)
    fd.ellipse([455, 700, 625, 905], fill=255)  # narrower jaw and chin
    face = face.filter(ImageFilter.GaussianBlur(3))
    # light from below: brighter at the chin
    grad = np.zeros((H, W), np.float32)
    yy = np.arange(H, dtype=np.float32)[:, None]
    grad[:] = np.clip(0.45 + 0.55 * (yy - 520) / 380, 0.35, 1.0)
    skin = np.zeros((H, W, 3), np.float32); skin[:] = (150, 158, 178)
    skin *= grad[..., None]
    base = np.array(im).astype(np.float32)
    m = np.array(face).astype(np.float32)[..., None] / 255
    out = base * (1 - m) + skin * m
    im = Image.fromarray(out.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    # hair falling in front, over the sides of the face
    d.polygon([(410, 480), (545, 440), (480, 560), (440, 760), (405, 1060), (360, 1060)], fill=(13, 15, 24))
    d.polygon([(670, 480), (550, 450), (625, 560), (645, 780), (680, 1060), (725, 1060)], fill=(13, 15, 24))
    for ex in (492, 588): d.ellipse([ex - 44, 650, ex + 44, 722], fill=(105, 110, 128))  # tired shadows around the eyes
    # eyes: dark hollows with a faint glint
    for ex in (492, 588):
        if blink: d.line([(ex - 30, 682), (ex + 30, 682)], fill=(30, 32, 40), width=5)
        else:
            d.ellipse([ex - 32, 664, ex + 32, 702], fill=(22, 24, 32))
            d.ellipse([ex - 13, 672, ex + 13, 696], fill=(4, 4, 6))
            d.ellipse([ex + 2, 676, ex + 8, 682], fill=(200, 210, 230))
    d.line([(515, 815), (565, 815)], fill=(70, 72, 84), width=5)  # mouth
    im = im.filter(ImageFilter.GaussianBlur(1.5))
    out = bgr(im)
    return cv2.add(out, radial(540, 1150, 520, 380, (40, 55, 95), 1.6))

def memory_room():
    """The same bedroom in 2009: cold, faded, a girl standing at the window."""
    im = R.room_layer()
    d = ImageDraw.Draw(im)
    d.rectangle([150, 880, 760, 1040], fill=(5, 6, 10))  # bed made, nobody in it
    d.chord([150, 960, 760, 1060], 180, 360, fill=(26, 28, 40))
    # girl silhouette with long hair at the window
    d.ellipse([655, 640, 745, 740], fill=(3, 3, 5))
    d.polygon([(640, 700), (760, 700), (775, 900), (625, 900)], fill=(3, 3, 5))  # hair
    d.polygon([(625, 1250), (640, 800), (760, 800), (775, 1250)], fill=(3, 3, 5))  # dress
    fr = bgr(im)
    g = cv2.cvtColor(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    fr = cv2.addWeighted(fr, 0.35, g, 0.85, 0)
    fr = cv2.add(fr, np.full_like(fr, (18, 14, 8)))
    return fr

def ghosts_layer():
    """Faint pale outlines of the earlier victims, deep in the dark under the bed."""
    base = (out_view_night() * 0.45).astype(np.uint8)
    base[:] = cv2.addWeighted(base, 1, (UBUP * 0.35).astype(np.uint8), 0.6, 0)
    ov = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(ov)
    figs = [(200, 1120, 0.55), (390, 1080, 0.42), (720, 1100, 0.48), (900, 1140, 0.6), (560, 1060, 0.35)]
    for x, y, s in figs:
        hr = 70 * s * 1.6
        d.ellipse([x - hr, y - 300 * s - hr, x + hr, y - 300 * s + hr], outline=(70, 80, 105), width=4)
        d.arc([x - 170 * s, y - 230 * s, x + 170 * s, y + 200 * s], 190, 350, fill=(70, 80, 105), width=4)
        d.line([(x - 165 * s, y - 60 * s), (x - 175 * s, y + 60 * s)], fill=(70, 80, 105), width=4)
        d.line([(x + 165 * s, y - 60 * s), (x + 175 * s, y + 60 * s)], fill=(70, 80, 105), width=4)
    ov = bgr(ov.filter(ImageFilter.GaussianBlur(5)))
    return base, ov

# Names carved on the slats: a tall canvas the camera pans across.
NAMES = [("Luca", "1971"), ("Rosa", "1974"), ("Franco", "1976"), ("Lucia", "1979"), ("Piero", "1981"),
         ("Anna", "1983"), ("Sergio", "1985"), ("Laura", "1987"), ("Paolo", "1990"), ("Ines", "1992"),
         ("Marta", "1994"), ("Enzo", "1996"), ("Sara", "1998"), ("Davide", "2000"), ("Chiara", "2002"),
         ("Elena", "2004"), ("Matteo", "2006"), ("Giulia", "2009")]
CH = 4200  # canvas height
SLAT = 230; SLAT_GAP = 40; SLAT_Y0 = 60
MARCO_Y = None; EMPTY_Y = None
def names_canvas():
    global MARCO_Y, EMPTY_Y
    im = Image.new("RGB", (W, CH), (4, 4, 7)); d = ImageDraw.Draw(im)
    fn = ImageFont.truetype(R.FI, 58); fd = ImageFont.truetype(R.FS, 40)
    ys = list(range(SLAT_Y0, CH - SLAT, SLAT + SLAT_GAP))
    r2 = np.random.default_rng(3)
    for y in ys:  # wooden slats with grain
        d.rectangle([0, y, W, y + SLAT], fill=(96, 74, 54))
        for k in range(18):
            gy = y + r2.uniform(8, SLAT - 8)
            d.line([(0, gy), (W, gy + r2.uniform(-6, 6))], fill=(84, 64, 46), width=int(r2.integers(1, 4)))
        d.rectangle([0, y + SLAT - 10, W, y + SLAT], fill=(60, 46, 34))
    def carve(x, y, txt, font, ang):
        t = Image.new("RGBA", (520, 120), (0, 0, 0, 0)); td = ImageDraw.Draw(t)
        td.text((12, 12), txt, font=font, fill=(150, 125, 98, 255))  # lit edge
        td.text((8, 8), txt, font=font, fill=(34, 24, 16, 255))  # groove
        t = t.rotate(ang, resample=Image.BICUBIC, expand=True)
        im.paste(t, (int(x), int(y)), t)
    slot = 0
    for name, year in NAMES:
        y = ys[slot // 2]; x = 70 if slot % 2 == 0 else 590
        carve(x, y + 30, name, fn, r2.uniform(-4, 4)); carve(x + 20, y + 115, year, fd, r2.uniform(-3, 3))
        slot += 1
    if slot % 2: slot += 1
    y = ys[slot // 2]; MARCO_Y = y
    carve(300, y + 24, "Marco", ImageFont.truetype(R.FI, 76), -2)
    carve(320, y + 130, "19.12.2026", ImageFont.truetype(R.FS, 50), -1)
    y = ys[slot // 2 + 1]; EMPTY_Y = y
    # empty space: a carved frame waiting for the next name
    d.rectangle([250, y + 40, 830, y + SLAT - 40], outline=(40, 30, 22), width=5)
    d.line([(255, y + 46), (825, y + 46)], fill=(140, 115, 90), width=2)
    return bgr(im.filter(ImageFilter.GaussianBlur(1.2)))

def lock2(notif=None, sender="Numero sconosciuto", time_txt="3:17", date="venerdì 19 dicembre"):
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
NIGHT = out_view_night(); comp(NIGHT, phone_floor_sprite(), 0, 0, 1)
FLOOR_GLOW = radial(550, 1160, 620, 520, (70, 95, 160), 1.5)
SHOULDER = shoulder_layer(cv2.addWeighted(NIGHT, 1, FLOOR_GLOW, 0.75, 0))
PALE = pale_hand_sprite()
GIRL, GIRL_BLINK = girl_layer(False), girl_layer(True)
MEM = memory_room()
GH_BASE, GH_OV = ghosts_layer()
NC = names_canvas()
SCR = {"plain": lock2(None, date="giovedì 7 novembre"), "msg": lock2("Sei sveglio?", date="giovedì 7 novembre")}
FYEAR = ImageFont.truetype(R.FB, 120)
YEAR = np.array(R.text_sprite("2009", FYEAR, (200, 190, 170)))
DUST = [(rng.uniform(0, W), rng.uniform(0, 1250), rng.uniform(1.5, 4), rng.uniform(-14, 14), rng.uniform(4, 18), rng.uniform(0, 6.3)) for _ in range(70)]

def dust(fr, t, k=1.0):
    ov = np.zeros_like(fr)
    for x, y, r, vx, vy, ph in DUST:
        xx = (x + vx * t + 12 * math.sin(t * 0.7 + ph)) % W; yy = (y + vy * t) % 1250
        cv2.circle(ov, (int(xx), int(yy)), int(r), (95, 100, 110), -1, cv2.LINE_AA)
    return cv2.addWeighted(fr, 1, cv2.GaussianBlur(ov, (0, 0), 1.5), 0.55 * k, 0)

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def beam(cx, cy, r=330, amb=0.07):
    """Phone-torch light on the slats: brightness mask (H, W, 1)."""
    g = np.exp(-(((XX - cx) ** 2 + (YY - cy) ** 2) / (2 * r * r)))
    return (amb + 1.05 * g)[..., None]

def lit_names(top, cx, cy, r=330, amb=0.07, flicker=1.0):
    top = int(max(0, min(CH - H, top)))
    crop = NC[top:top + H].astype(np.float32)
    m = beam(cx, cy, r, amb) * flicker
    tint = np.array([1.05, 1.0, 0.92], np.float32)  # cold phone light
    return np.clip(crop * m * tint, 0, 255).astype(np.uint8)

# ---------- timeline from voice ----------
SC = {1: 3.8, 2: 4.0, 3: 2.2, 4: 4.2, 5: 3.6, 6: 7.6, 7: 3.4, 8: 6.4, 9: 4.0, 10: 2.4, 11: 4.0, 12: 6.6, 13: 3.6}
LEAD = {1: 0.4, 2: 0.6, 3: 0.2, 4: 0.3, 5: 0.3, 6: 0.4, 7: 0.3, 8: 0.5, 9: 0.6, 10: 0.2, 11: 0.4, 12: 0.4}
TAIL = {1: 0.4, 2: 0.6, 3: 0.5, 4: 0.5, 5: 0.6, 6: 0.6, 7: 0.7, 8: 0.5, 9: 0.6, 10: 0.6, 11: 0.7, 12: 1.6}
GAP = 0.3
placed = {}
for sc in range(1, NSC):
    t = LEAD[sc]; lst = []
    for l in LINES:
        if l["scene"] == sc:
            lst.append((t, t + l["dur"], l)); t += l["dur"] + GAP
    placed[sc] = lst
    end = lst[-1][1] if lst else 0
    SC[sc] = max(SC[sc] if not lst else 0, end + TAIL[sc])

# ---------- scenes ----------
def sc1(f, t, D):  # hand on shoulder, he turns slowly (camera swings to the dark)
    fr = SHOULDER.copy(); comp(fr, PALE, 0, 0, 1)
    p = smooth((t - 0.6) / (D - 0.6))
    fr = cv2.convertScaleAbs(fr, alpha=1 - 0.55 * p)
    return kb(fr, 1.12 + 0.25 * p, 470 + 400 * p, 920, dx=-260 * p)

def sc2(f, t, D):  # her face appears out of the dark
    a = smooth((t - 0.3) / 1.6)
    fr = cv2.convertScaleAbs(GIRL, alpha=0.15 + 0.85 * a)
    fr = dust(fr, t, 0.5)
    return kb(fr, 1.05 + 0.08 * smooth(t / D), 540, 700, dx=6 * math.sin(t * 0.9))

def sc3(f, t, D):  # «Chi sei?» quick push in, unsteady
    fr = GIRL.copy()
    sh = 5 * math.sin(t * 23) + 3 * math.sin(t * 41)
    return kb(fr, 1.3 + 0.12 * smooth(t / D), 540, 690, dx=sh, dy=0.6 * sh)

def sc4(f, t, D):  # Giulia, since 2009 (she blinks once)
    bl = 1.6 < t < 1.75
    fr = (GIRL_BLINK if bl else GIRL).copy()
    fr = dust(fr, t + 4, 0.5)
    return kb(fr, 1.2 - 0.1 * smooth(t / D), 540, 720)

def sc5(f, t, D):  # memory: the room in 2009
    fl = 0.9 + 0.1 * math.sin(t * 31) * math.sin(t * 7)
    fr = cv2.convertScaleAbs(MEM, alpha=fl)
    comp(fr, YEAR, 0, 150, ease((t - 0.3) / 0.6) * 0.85)
    return kb(fr, 1.0 + 0.08 * smooth(t / D), 700, 900)

def sc6(f, t, D):  # how it works: the 3:17 message, then back under the bed
    sw = placed[6][1][0] - 0.2
    t_n = 0.5
    scr = SCR["msg"] if t > t_n else SCR["plain"]
    ph = R.phone_closeup(t, scr, 1.0, 9 if t_n < t < t_n + 0.6 else 0)
    ph = kb(ph, 1.0 + 0.08 * smooth(t / sw), W / 2, 600)
    if t < sw: return ph
    k = smooth((t - sw) / 0.6)
    ub = kb(dust(UBUP, t), 1.12 - 0.08 * smooth((t - sw) / (D - sw)), 540, 700)
    return cv2.addWeighted(ph, 1 - k, ub, k, 0)

def sc7(f, t, D):  # the others before her: pale outlines in the dark
    a = smooth((t - 0.2) / 1.4) * (0.75 + 0.25 * math.sin(t * 5.3))
    fr = cv2.addWeighted(GH_BASE, 1, GH_OV, a, 0)
    return kb(fr, 1.0 + 0.1 * smooth(t / D), 540, 1000)

def sc8(f, t, D):  # phone light on the slats: dozens of names
    on = smooth((t - 0.15) / 0.35)
    top = 0 + 520 * smooth(t / D)
    cx = 540 + 300 * math.sin(t * 0.9); cy = 650 + 140 * math.sin(t * 0.6 + 1)
    fr = lit_names(top, cx, cy, 360, 0.06, 0.15 + 0.85 * on)
    return kb(fr, 1.0, dx=4 * math.sin(t * 2.1))

M_TOP = None
def sc9(f, t, D):  # the last name: his own, tonight's date
    t0 = MARCO_Y - 640  # Marco's slat centered around y~750 on screen
    top = t0 - 700 * (1 - smooth(t / 1.4))
    cx = 540 + 200 * (1 - smooth(t / 1.4)); cy = 760
    fr = lit_names(top, cx, cy, 380)
    hit = placed[9][0][0] + 1.4
    z = 1.0 + 0.25 * smooth((t - hit + 0.3) / 1.2)
    return kb(fr, z, 540, 760)

def sc10(f, t, D):  # «Quello... sono io.» trembling light on the name
    top = MARCO_Y - 640
    fl = 0.85 + 0.15 * math.sin(t * 37)
    fr = lit_names(top, 540 + 10 * math.sin(t * 13), 760, 380, 0.06, fl)
    sh = 6 * math.sin(t * 29)
    return kb(fr, 1.28 + 0.06 * smooth(t / D), 540, 760, dx=sh)

def sc11(f, t, D):  # the empty space below, for the next name
    t0 = MARCO_Y - 640; t1 = EMPTY_Y - 640
    top = t0 + (t1 - t0) * smooth((t - 0.2) / 1.6)
    fr = lit_names(top, 540, 760, 360)
    return kb(fr, 1.05 + 0.12 * smooth((t - 1.6) / (D - 1.6)), 540, 760)

def sc12(f, t, D):  # she whispers in his ear; the light dies
    off = placed[12][-1][1] + 0.3
    fr = GIRL.copy()
    if 1.2 < t < 1.33: fr = GIRL_BLINK.copy()
    z = 1.15 + 0.6 * smooth(t / off)
    fr = kb(fr, z, 540, 720, dx=10 * math.sin(t * 0.8))
    fr = cv2.convertScaleAbs(fr, alpha=1 - 0.9 * smooth((t - off) / 0.5))
    if t > D - 0.35: fr[:] = 0
    return fr

FE1 = ImageFont.truetype(R.FB, 92); FE2 = ImageFont.truetype(R.FS, 50)
E1 = np.array(R.text_sprite("PARTE 5 DOMANI", FE1, R.RED, maxw=1000)); E2 = np.array(R.text_sprite("Segui @storieinsonni", FE2, R.NARR))
def sc13(f, t, D):
    fr = np.zeros((H, W, 3), np.uint8)
    comp(fr, E1, 0, 780, ease((t - 0.2) / 0.6)); comp(fr, E2, 0, 930, ease((t - 0.8) / 0.5))
    return fr

FN = {i: globals()[f"sc{i}"] for i in range(1, NSC + 1)}
STARTS = {}; s = 0
for sc in range(1, NSC + 1): STARTS[sc] = s / FPS; s += int(round(SC[sc] * FPS))
TOTAL = s / FPS

GIULIA = (190, 215, 255)  # Giulia's subtitles: pale blue, between quotes
FG = ImageFont.truetype(R.FI, 64)
def subspr(text, who):
    if who == "G": return np.array(R.text_sprite("«" + text + "»", FG, GIULIA))
    return R.sub(text.replace("...", "…"), who)
subs_cache = {sc: [(t0 - 0.05, t1 + 0.15, subspr(l["text"], l["who"])) for t0, t1, l in placed.get(sc, [])] for sc in range(1, NSC + 1)}

def frame(sc, f, t):
    D = SC[sc]
    fr = FN[sc](f, t, D)
    fr = cv2.multiply(fr, R.VIG3, scale=1 / 255)
    cv2.add(fr, R.GRAIN[(int(STARTS[sc] * FPS) + f) % 6], dst=fr)
    for a, b, spr in subs_cache[sc]:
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
    def scratch(t0, L=1.2, amp=.08):
        tt = np.arange(int(L * sr)) / sr
        nz = np.random.default_rng(int(t0 * 10)).normal(0, 1, len(tt))
        nz = nz - np.convolve(nz, np.ones(8) / 8, mode="same")  # high-passed
        add(t0, amp * nz * (0.5 + 0.5 * np.sin(2 * np.pi * 3 * tt)) ** 2 * np.exp(-tt * 0.8))
    S = STARTS
    for k in range(int(SC[1] / 0.6)): beat(S[1] + k * 0.6)
    hit(S[2] + 0.5, 0.6)
    ping(S[6] + 0.5); buzz(S[6] + 0.5)
    hit(S[6] + placed[6][1][0] - 0.2, 0.45)
    hit(S[7] + 0.3, 0.4)
    scratch(S[8] + 0.6, 2.5, 0.07)
    hit(S[9] + placed[9][0][0] + 1.4, 0.85)
    for k in range(int(SC[10] / 0.45)): beat(S[10] + k * 0.45)
    scratch(S[11] + 0.4, 1.6, 0.06)
    for k in range(int((SC[12] - 1.0) / 0.5)): beat(S[12] + k * 0.5)
    hit(S[12] + SC[12] - 0.35, 0.9)
    a *= np.clip(tA / 1.0, 0, 1) * np.clip((TOTAL - tA) / 1.2, 0, 1)
    bg = a * 0.45
    vo = np.zeros(n)
    for sc, lst in placed.items():
        for t0, t1, l in lst:
            y, vsr = sf.read(l["file"], dtype="float32")
            if vsr != sr:
                idx = np.arange(0, len(y), vsr / sr); y = np.interp(idx, np.arange(len(y)), y)
            if l["who"] == "G": y = y * 0.85  # softer, whispered feel
            st = int((S[sc] + t0) * sr); e = min(n, st + len(y)); vo[st:e] += y[:e - st]
    vo = vo / max(1e-6, np.abs(vo).max()) * 0.85
    mix = bg + vo
    mix = mix / max(1, np.abs(mix).max() / 0.95)
    sf.write(f"{OUT}/audio.wav", mix.astype(np.float32), sr)

def still(sc, t, path): cv2.imwrite(path, frame(sc, int(t * FPS), t))

def final(path):
    with open(f"{OUT}/list.txt", "w") as fh:
        for sc in range(1, NSC + 1): fh.write(f"file 's{sc:02d}.mp4'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-i", f"{OUT}/audio.wav",
                    "-c:v", "libx264", "-crf", "26", "-preset", "veryfast", "-maxrate", "5M", "-bufsize", "10M", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", path], check=True)

if __name__ == "__main__":
    cmd = sys.argv[1]
    print("TOTAL", round(TOTAL, 2), {k: round(v, 2) for k, v in SC.items()})
    if cmd == "stills":
        for sc in range(1, NSC + 1):
            t = SC[sc] * 0.75
            still(sc, t, f"{OUT}/st{sc:02d}.jpg")
    elif cmd == "one":
        render(int(sys.argv[2]))
    elif cmd == "all":
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 2) as ex: list(ex.map(render, range(1, NSC + 1)))
        audio()
    elif cmd == "final":
        final(sys.argv[2])
