import sys, json, os, math, subprocess
sys.path.insert(0, "/home/claude/storia2")
import numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import render as R  # helpers from episode 1

W, H, FPS = R.W, R.H, R.FPS
OUT = "/home/claude/storia6/out"; os.makedirs(OUT, exist_ok=True)
VO = "/home/claude/voce5"
info = json.load(open(f"{VO}/lines.json"))
LINES = [info[str(i)] for i in range(len(info))]
for i, l in enumerate(LINES): l["file"] = f"{VO}/l{i:02d}.wav"
SUB_OVERRIDE = {"Stava scrivendo a un contatto salvato come Tu.": "Stava scrivendo a un contatto salvato come «Tu»."}
smooth, ease, kb, comp, bgr, radial = R.smooth, R.ease, R.kb, R.comp, R.bgr, R.radial
rng = np.random.default_rng(11)
NSC = 13  # scene 13 = end card

# ---------- layers reused from episodes 3-4 ----------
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

def phone_floor_sprite(lit):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(460, 1190), (640, 1190), (676, 1258), (430, 1258)], fill=(10, 10, 12, 255))
    if lit: d.polygon([(471, 1195), (630, 1195), (661, 1252), (443, 1252)], fill=(170, 200, 255, 255))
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

def girl_layer(blink=False, look_down=False):
    """Giulia's pale face in the dark under the bed, lit from below by the phone."""
    im = Image.new("RGB", (W, H), (4, 5, 8)); d = ImageDraw.Draw(im)
    for y in range(0, 420, 150):
        d.rectangle([0, y, W, y + 70], fill=(14, 16, 25)); d.rectangle([0, y + 70, W, y + 80], fill=(3, 3, 5))
    d.rectangle([0, 1250, W, H], fill=(3, 3, 5))
    hair = [(290, 1250), (320, 700), (360, 540), (440, 450), (540, 420), (640, 450), (720, 540), (760, 700), (790, 1250)]
    d.polygon(hair, fill=(15, 17, 27))
    for k in range(14):
        x0 = 330 + k * 32; d.line([(540 + (x0 - 540) * 0.3, 440), (x0, 760), (x0 - 20 + k * 3, 1250)], fill=(22, 25, 38), width=3)
    face = Image.new("L", (W, H), 0); fd = ImageDraw.Draw(face)
    fd.ellipse([425, 520, 655, 830], fill=255)
    fd.ellipse([455, 700, 625, 905], fill=255)
    face = face.filter(ImageFilter.GaussianBlur(3))
    grad = np.zeros((H, W), np.float32)
    yy = np.arange(H, dtype=np.float32)[:, None]
    grad[:] = np.clip(0.45 + 0.55 * (yy - 520) / 380, 0.35, 1.0)
    skin = np.zeros((H, W, 3), np.float32); skin[:] = (150, 158, 178)
    skin *= grad[..., None]
    base = np.array(im).astype(np.float32)
    m = np.array(face).astype(np.float32)[..., None] / 255
    out = base * (1 - m) + skin * m
    im = Image.fromarray(out.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.polygon([(410, 480), (545, 440), (480, 560), (440, 760), (405, 1060), (360, 1060)], fill=(13, 15, 24))
    d.polygon([(670, 480), (550, 450), (625, 560), (645, 780), (680, 1060), (725, 1060)], fill=(13, 15, 24))
    for ex in (492, 588): d.ellipse([ex - 44, 650, ex + 44, 722], fill=(105, 110, 128))
    for ex in (492, 588):
        if blink: d.line([(ex - 30, 682), (ex + 30, 682)], fill=(30, 32, 40), width=5)
        elif look_down:  # heavy lids, eyes turned down: guilt
            d.ellipse([ex - 32, 670, ex + 32, 704], fill=(22, 24, 32))
            d.ellipse([ex - 12, 684, ex + 12, 704], fill=(4, 4, 6))
            d.chord([ex - 36, 660, ex + 36, 700], 180, 360, fill=(96, 100, 116))
        else:
            d.ellipse([ex - 32, 664, ex + 32, 702], fill=(22, 24, 32))
            d.ellipse([ex - 13, 672, ex + 13, 696], fill=(4, 4, 6))
            d.ellipse([ex + 2, 676, ex + 8, 682], fill=(200, 210, 230))
    d.line([(515, 815), (565, 815)], fill=(70, 72, 84), width=5)
    im = im.filter(ImageFilter.GaussianBlur(1.5))
    out = bgr(im)
    return cv2.add(out, radial(540, 1150, 520, 380, (40, 55, 95), 1.6))

def lock2(notif=None, sender="Numero sconosciuto", time_txt="3:17", date="sabato 20 dicembre", glitch=0.0):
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
    if glitch > 0:  # horizontal tearing on the notification
        a = np.array(im); r2 = np.random.default_rng(int(glitch * 1000))
        for _ in range(7):
            y0 = int(r2.uniform(335, 470)); hh = int(r2.uniform(4, 16)); sx = int(r2.uniform(-40, 40) * glitch)
            a[y0:y0 + hh] = np.roll(a[y0:y0 + hh], sx, axis=1)
        im = Image.fromarray(a)
    return im

# ---------- new layers ----------
F_CH = {k: ImageFont.truetype(R.FS, k) for k in (20, 22, 26, 28, 30)}
F_CHB = ImageFont.truetype(R.FB, 28)
def chat_screen(contact=None, to_number=None, typed="", cursor=True, sent=None, delivered=False):
    """Messaging app: header, optional sent bubble, compose bar and a dim keyboard."""
    sw, sh = 520, 1080
    im = Image.new("RGB", (sw, sh), (12, 12, 16)); d = ImageDraw.Draw(im)
    d.text((34, 26), "3:17", font=F_CH[22], fill=(230, 230, 236))
    d.rounded_rectangle([sw - 78, 30, sw - 36, 48], 5, outline=(200, 200, 206), width=2); d.rectangle([sw - 74, 34, sw - 60, 44], fill=(200, 200, 206))
    if contact:
        d.text((30, 100), "<", font=F_CH[30], fill=(10, 132, 255), anchor="lm")
        d.ellipse([70, 74, 122, 126], fill=(70, 72, 84))
        d.text((96, 100), contact[0], font=F_CHB, fill=(235, 235, 240), anchor="mm")
        d.text((140, 100), contact, font=F_CHB, fill=(255, 255, 255), anchor="lm")
    else:
        d.text((sw / 2, 100), "Nuovo messaggio", font=F_CHB, fill=(255, 255, 255), anchor="mm")
    d.line([(0, 150), (sw, 150)], fill=(40, 40, 48), width=2)
    if to_number is not None:
        d.text((30, 196), "A:", font=F_CH[28], fill=(140, 140, 150), anchor="lm")
        d.text((80, 196), to_number, font=F_CH[28], fill=(10, 132, 255), anchor="lm")
        d.line([(0, 240), (sw, 240)], fill=(40, 40, 48), width=2)
    if sent:
        tw = d.textlength(sent, font=F_CH[30])
        d.rounded_rectangle([sw - 60 - tw, 560, sw - 24, 632], 32, fill=(10, 132, 255))
        d.text((sw - 42 - tw, 596), sent, font=F_CH[30], fill=(255, 255, 255), anchor="lm")
        if delivered: d.text((sw - 30, 660), "Inviato", font=F_CH[22], fill=(150, 150, 160), anchor="ra")
    d.rounded_rectangle([20, 770, 420, 846], 36, outline=(80, 80, 90), width=3)
    d.text((48, 808), typed, font=F_CH[30], fill=(240, 240, 240), anchor="lm")
    if cursor:
        cx = 50 + d.textlength(typed, font=F_CH[30]); d.line([(cx, 788), (cx, 828)], fill=(10, 132, 255), width=3)
    d.ellipse([436, 776, 500, 840], fill=(10, 132, 255) if typed else (50, 50, 58))
    d.polygon([(468, 790), (486, 812), (473, 812), (473, 828), (463, 828), (463, 812), (450, 812)], fill=(255, 255, 255))
    d.rectangle([0, 870, sw, sh], fill=(24, 24, 30))
    for row, (n, x0) in enumerate([(10, 8), (9, 30), (7, 74)]):
        for k in range(n):
            x = x0 + k * 50.4; y = 890 + row * 62
            d.rounded_rectangle([x + 3, y, x + 46, y + 50], 8, fill=(44, 44, 52))
    d.rounded_rectangle([130, 1080 - 70, 390, 1080 - 22], 8, fill=(44, 44, 52))
    return im

BLACK_SCR = Image.new("RGB", (520, 1080), (0, 0, 0))
def poweroff_screen():
    im = lock2(None, time_txt="3:24").point(lambda v: int(v * 0.35)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 120, 480, 200], 40, fill=(235, 235, 240))
    d.ellipse([48, 128, 112, 192], fill=(230, 60, 60))
    d.arc([66, 146, 94, 174], 300, 240, fill=(255, 255, 255), width=4); d.line([(80, 140), (80, 160)], fill=(255, 255, 255), width=4)
    d.text((290, 160), "scorri per spegnere", font=F_CH[26], fill=(40, 40, 48), anchor="mm")
    return im

UBUP = under_up_layer()
NIGHT = out_view_night()
NIGHT_ON = NIGHT.copy(); comp(NIGHT_ON, phone_floor_sprite(True), 0, 0, 1)
NIGHT_OFF = NIGHT.copy(); comp(NIGHT_OFF, phone_floor_sprite(False), 0, 0, 1)
FLOOR_GLOW = radial(550, 1160, 620, 520, (70, 95, 160), 1.5)
SHOULDER_ON = shoulder_layer(cv2.addWeighted(NIGHT_ON, 1, FLOOR_GLOW, 0.75, 0))
SHOULDER_OFF = shoulder_layer(NIGHT_OFF)
GIRL, GIRL_BLINK, GIRL_DOWN = girl_layer(), girl_layer(True), girl_layer(False, True)
NUMS = ["+39 3%02d %03d %04d" % (rng.integers(20, 99), rng.integers(0, 999), rng.integers(0, 9999)) for _ in range(16)]
SCR = {}
for k, n in enumerate(NUMS): SCR[f"num{k}"] = chat_screen(to_number=n, typed="")
SCR["compose"] = chat_screen(to_number=NUMS[-1], typed="Sei sveglio?")
SCR["compose_nc"] = chat_screen(to_number=NUMS[-1], typed="Sei sveglio?", cursor=False)
MSG = "Sei sveglio?"
for k in range(len(MSG) + 1): SCR[f"tu{k}"] = chat_screen(contact="Tu", typed=MSG[:k])
SCR["tu_sent"] = chat_screen(contact="Tu", typed="", sent=MSG)
SCR["tu_deliv"] = chat_screen(contact="Tu", typed="", sent=MSG, delivered=True, cursor=False)
SCR["old_nc"] = lock2("Sei sveglio?", date="giovedì 7 novembre")
SCR["old_g"] = lock2("Sei sveglio?", sender="Giulia", date="giovedì 7 novembre")
GL = {k: lock2("Sei sveglio?", sender=("Giulia" if k % 2 else "Numero sconosciuto"), date="giovedì 7 novembre", glitch=0.4 + 0.1 * k) for k in range(6)}
SCR["off"] = poweroff_screen(); SCR["black"] = BLACK_SCR
SCR["lock"] = lock2(None)
DUST = [(rng.uniform(0, W), rng.uniform(0, 1250), rng.uniform(1.5, 4), rng.uniform(-14, 14), rng.uniform(4, 18), rng.uniform(0, 6.3)) for _ in range(70)]

def dust(fr, t, k=1.0):
    ov = np.zeros_like(fr)
    for x, y, r, vx, vy, ph in DUST:
        xx = (x + vx * t + 12 * math.sin(t * 0.7 + ph)) % W; yy = (y + vy * t) % 1250
        cv2.circle(ov, (int(xx), int(yy)), int(r), (95, 100, 110), -1, cv2.LINE_AA)
    return cv2.addWeighted(fr, 1, cv2.GaussianBlur(ov, (0, 0), 1.5), 0.55 * k, 0)

def phone(t, scr, lit=1.0, shake=0.0): return R.phone_closeup(t, scr, lit, shake)
# phone_closeup puts screen pixel (sx, sy) at frame (280 + sx, 290 + sy)

# ---------- timeline from voice ----------
SC = {1: 3.6, 2: 6.0, 3: 3.8, 4: 3.0, 5: 3.2, 6: 4.6, 7: 2.6, 8: 3.4, 9: 5.2, 10: 5.4, 11: 4.0, 12: 4.4, 13: 4.2}
LEAD = {1: 0.4, 2: 0.3, 3: 0.4, 4: 0.3, 5: 0.5, 6: 0.4, 7: 0.3, 8: 0.3, 9: 0.9, 10: 0.5, 11: 0.4, 12: 1.0}
TAIL = {1: 0.4, 2: 0.5, 3: 0.4, 4: 0.6, 5: 0.6, 6: 1.1, 7: 0.5, 8: 1.0, 9: 0.7, 10: 0.4, 11: 0.7, 12: 2.6}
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
def sc1(f, t, D):  # Giulia: there is only one way
    fr = GIRL_BLINK.copy() if 2.0 < t < 2.14 else GIRL.copy()
    fr = dust(fr, t, 0.5)
    return kb(fr, 1.25 + 0.12 * smooth(t / D), 540, 700, dx=5 * math.sin(t * 0.9))

def sc2(f, t, D):  # a random number: the digits roll, then stop
    stop = placed[2][1][0] - 0.1
    if t < stop:
        k = min(len(NUMS) - 2, int(t / 0.14) % (len(NUMS) - 1)); scr = SCR[f"num{k}"]
    else: scr = SCR["compose"]
    fr = phone(t, scr, 1.0)
    return kb(fr, 1.0 + 0.1 * smooth(t / D), W / 2, 560, dy=-250)  # lift the phone: keep subtitles off the keyboard

def sc3(f, t, D):  # Marco, lit by the screen, staring at it
    k = 0.85 + 0.15 * math.sin(t * 2.4)
    fr = cv2.addWeighted(SHOULDER_ON, 1, FLOOR_GLOW, 0.3 * k, 0)
    fr = dust(fr, t, 0.6)
    return kb(fr, 1.1 + 0.12 * smooth(t / D), 470, 960)

def sc4(f, t, D):  # «Non posso farlo...» thumb over the send button, trembling
    sh = 4 * math.sin(t * 27) + 2 * math.sin(t * 43)
    scr = SCR["compose"] if (t * 2) % 1 < 0.5 else SCR["compose_nc"]
    fr = phone(t, scr, 1.0)
    return kb(fr, 1.55 + 0.1 * smooth(t / D), 760, 1100, dx=sh, dy=-300 + 0.5 * sh)

def sc5(f, t, D):  # «Io l'ho fatto.» she lowers her eyes
    fr = (GIRL_DOWN if t > 1.0 else (GIRL_BLINK if 0.85 < t <= 1.0 else GIRL)).copy()
    fr = dust(fr, t + 3, 0.5)
    return kb(fr, 1.15 + 0.15 * smooth(t / D), 540, 720)

def sc6(f, t, D):  # 41 nights ago: the sender changes to "Giulia"
    rev = placed[6][0][0] + 1.6
    if t < rev - 0.45: scr = SCR["old_nc"]
    elif t < rev: scr = GL[int((t - rev + 0.45) / 0.075) % 6]
    else: scr = SCR["old_g"]
    fr = phone(t, scr, 1.0, 8 if rev - 0.45 < t < rev + 0.2 else 0)
    g = cv2.cvtColor(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    fr = cv2.add(cv2.addWeighted(fr, 0.45, g, 0.7, 0), np.full_like(fr, (14, 10, 6)))  # faded memory
    z = 1.0 + 0.25 * smooth((t - rev + 0.2) / 1.4)
    return kb(fr, z, 470, 680)

def sc7(f, t, D):  # «Allora finisce con me.»
    fr = cv2.addWeighted(SHOULDER_ON, 1, FLOOR_GLOW, 0.3, 0)
    return kb(fr, 1.25 + 0.1 * smooth(t / D), 470, 960)

def sc8(f, t, D):  # he switches the phone off
    t_off = placed[8][0][1] - 0.2
    if t < t_off: fr = phone(t, SCR["off"], 0.6)
    else:
        k = smooth((t - t_off) / 0.25)
        fr = phone(t, SCR["black"], 0.6 * (1 - k))
        fr = cv2.convertScaleAbs(fr, alpha=1 - 0.6 * k)
    return kb(fr, 1.05 + 0.05 * smooth(t / D), W / 2, 600)

def sc9(f, t, D):  # darkness, silence, almost peace
    fr = cv2.convertScaleAbs(SHOULDER_OFF, alpha=0.55)
    fr = cv2.addWeighted(fr, 1, cv2.convertScaleAbs(UBUP, alpha=0.25), 0.8, 0)
    fr = dust(fr, t, 0.35)
    return kb(fr, 1.05 + 0.08 * smooth(t / D), 470, 900)

def sc10(f, t, D):  # the screen turns back on by itself: 3:17
    t_on = placed[10][0][1] - 0.5
    t_cu = placed[10][1][0] - 0.25
    if t < t_cu:
        if t < t_on: fr = NIGHT_OFF.copy()
        else: fr = cv2.addWeighted(NIGHT_ON, 1, FLOOR_GLOW, 0.75 * smooth((t - t_on) / 0.2), 0)
        sh = 6 * math.sin(t * 95) if t_on < t < t_on + 0.6 else 0
        return kb(fr, 1.0 + 0.2 * smooth(t / t_cu), 550, 1220, dx=sh)
    fr = phone(t, SCR["lock"], 1.0)
    return kb(fr, 1.0 + 0.12 * smooth((t - t_cu) / (D - t_cu)), W / 2, 500)

def sc11(f, t, D):  # typing on its own, to a contact called "Tu"
    t0 = 0.6; step = 0.16
    k = max(0, min(len(MSG), int((t - t0) / step) + 1)) if t > t0 else 0
    fr = phone(t, SCR[f"tu{k}"], 1.0)
    return kb(fr, 1.05 + 0.12 * smooth(t / D), W / 2, 700, dy=-250)

T_SENT = 0.35
def sc12(f, t, D):  # sent. "Sei sveglio?" ... Inviato.
    deliv = placed[12][0][1] + 0.3
    scr = SCR["tu12"] if t < T_SENT else (SCR["tu_sent"] if t < deliv else SCR["tu_deliv"])
    fr = phone(t, scr, 1.0)
    z = 1.05 + 0.45 * smooth((t - T_SENT) / (D - T_SENT))
    fr = kb(fr, z, 640, 900, dy=-250)
    if t > D - 0.3: fr[:] = 0
    return fr

FE1 = ImageFont.truetype(R.FB, 150); FE2 = ImageFont.truetype(R.FS, 54); FE3 = ImageFont.truetype(R.FS, 50)
E1 = np.array(R.text_sprite("FINE", FE1, R.RED, maxw=1000))
E2 = np.array(R.text_sprite("Non rispondere alle 3:17.", FE2, R.NARR))
E3 = np.array(R.text_sprite("@storieinsonni", FE3, (170, 175, 190)))
def sc13(f, t, D):
    fr = np.zeros((H, W, 3), np.uint8)
    comp(fr, E1, 0, 700, ease((t - 0.2) / 0.8))
    comp(fr, E2, 0, 920, ease((t - 1.0) / 0.6)); comp(fr, E3, 0, 1010, ease((t - 1.5) / 0.6))
    return fr

FN = {i: globals()[f"sc{i}"] for i in range(1, NSC + 1)}
STARTS = {}; s = 0
for sc in range(1, NSC + 1): STARTS[sc] = s / FPS; s += int(round(SC[sc] * FPS))
TOTAL = s / FPS

GIULIA = (190, 215, 255)  # Giulia's subtitles: pale blue, between quotes
FG = ImageFont.truetype(R.FI, 64)
def subspr(text, who):
    text = SUB_OVERRIDE.get(text, text)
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
    S = STARTS
    # near-silence during scene 9 ("Buio. Silenzio.")
    s9a, s9b = int(S[9] * sr), int((S[9] + SC[9]) * sr)
    env = np.ones(n); env[s9a:s9b] = 0.35
    env = np.convolve(env, np.ones(int(0.4 * sr)) / int(0.4 * sr), mode="same"); a *= env
    def add(t0, sig):
        st = int(t0 * sr); e = min(n, st + len(sig))
        if st < n: a[st:e] += sig[:e - st]
    def tone(L, fq, amp, dec): tt = np.arange(int(L * sr)) / sr; return amp * np.sin(2 * np.pi * fq * tt) * np.exp(-tt * dec)
    def ping(t0): add(t0, tone(.35, 1320, .2, 14)); add(t0 + .17, tone(.35, 1760, .2, 14))
    def buzz(t0):
        tt = np.arange(int(.6 * sr)) / sr; add(t0, 0.18 * np.sign(np.sin(2 * np.pi * 150 * tt)) * (np.sin(2 * np.pi * 12 * tt) > 0) * np.exp(-tt * 1.5))
    def hit(t0, amp=.55): tt = np.arange(int(1.8 * sr)) / sr; add(t0, amp * np.sin(2 * np.pi * (50 - 12 * tt) * tt) * np.exp(-tt * 2.2))
    def beat(t0, amp=.35): add(t0, tone(.25, 45, amp, 18)); add(t0 + .22, tone(.25, 45, amp, 18))
    def tick(t0): add(t0, np.random.default_rng(int(t0 * 100)).normal(0, 1, int(0.012 * sr)) * 0.05 * np.exp(-np.arange(int(0.012 * sr)) / 120))
    def whoosh(t0):
        tt = np.arange(int(.35 * sr)) / sr; add(t0, 0.16 * np.sin(2 * np.pi * (500 + 1800 * tt) * tt) * np.exp(-tt * 9))
    for k in range(int(SC[2] / 0.14) - 8): tick(S[2] + k * 0.14)  # rolling digits
    for k in range(int(SC[4] / 0.55)): beat(S[4] + k * 0.55)
    hit(S[6] + placed[6][0][0] + 1.6, 0.7)
    ping(S[6] + 0.3)
    hit(S[8] + placed[8][0][1] - 0.2, 0.35)
    t = S[9]; gap = 0.8  # heartbeat slowing down
    while t < S[9] + SC[9] - 0.4: beat(t, 0.25); t += gap; gap *= 1.15
    t_on = S[10] + placed[10][0][1] - 0.5
    buzz(t_on); hit(t_on, 0.8)
    for k in range(len(MSG)): tick(S[11] + 0.6 + k * 0.16)
    for k in range(int(SC[11] / 0.5)): beat(S[11] + k * 0.5, 0.3)
    whoosh(S[12] + T_SENT)
    ping(S[12] + placed[12][0][1] + 0.3)
    hit(S[12] + SC[12] - 0.3, 0.95)
    a *= np.clip(tA / 1.0, 0, 1) * np.clip((TOTAL - tA) / 1.2, 0, 1)
    bg = a * 0.45
    vo = np.zeros(n)
    for sc, lst in placed.items():
        for t0, t1, l in lst:
            y, vsr = sf.read(l["file"], dtype="float32")
            if vsr != sr:
                idx = np.arange(0, len(y), vsr / sr); y = np.interp(idx, np.arange(len(y)), y)
            if l["who"] == "G": y = y * 0.85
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
        ts = [float(x) for x in sys.argv[2:]] or [0.75]
        for sc in range(1, NSC + 1):
            for j, fr in enumerate(ts): still(sc, SC[sc] * fr, f"{OUT}/st{sc:02d}_{j}.jpg")
    elif cmd == "one":
        render(int(sys.argv[2]))
    elif cmd == "all":
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 2) as ex: list(ex.map(render, range(1, NSC + 1)))
        audio()
    elif cmd == "final":
        final(sys.argv[2])
