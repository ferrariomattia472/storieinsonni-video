import numpy as np, cv2, subprocess, os, wave, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
OUT = "/home/claude/storia2/out"
os.makedirs(OUT, exist_ok=True)
FB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
FS = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
FI = "/usr/share/fonts/opentype/inter/Inter-SemiBoldItalic.otf"
if not os.path.exists(FI): FI = FS
RED = (235, 52, 64)
NARR = (245, 245, 245)
BOY = (255, 210, 90)
rng = np.random.default_rng(1)

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def smooth(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def bgr(im): return cv2.cvtColor(np.array(im.convert("RGB")), cv2.COLOR_RGB2BGR)

def radial(cx, cy, rx, ry, color, power=2.0):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    g = np.clip(1 - d, 0, 1) ** power
    out = np.zeros((H, W, 3), np.float32)
    for i, c in enumerate(color[::-1]): out[..., i] = g * c
    return np.clip(out, 0, 255).astype(np.uint8)

GRAIN = []
for _ in range(6):
    g = rng.integers(0, 16, (H // 2, W // 2), dtype=np.uint8)
    GRAIN.append(cv2.cvtColor(cv2.resize(g, (W, H), interpolation=cv2.INTER_NEAREST), cv2.COLOR_GRAY2BGR))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1.25 - np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2), 0.25, 1)
VIG = (VIG * 255).astype(np.uint8)
VIG3 = cv2.merge([VIG, VIG, VIG])

def kb(img, z, cx=W / 2, cy=H / 2, dx=0, dy=0):
    M = np.float32([[z, 0, cx - z * cx + dx], [0, z, cy - z * cy + dy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

# ---------- drawn layers ----------
def room_layer(phone_lit=False, w=W, h=H):
    im = Image.new("RGB", (w, h), (12, 14, 24))
    d = ImageDraw.Draw(im)
    s = w / W
    # wall / floor
    d.rectangle([0, int(1250 * s), w, h], fill=(8, 9, 15))
    # window with moonlight
    wx0, wy0, wx1, wy1 = int(560 * s), int(330 * s), int(900 * s), int(760 * s)
    d.rectangle([wx0, wy0, wx1, wy1], fill=(40, 52, 82))
    d.rectangle([wx0, wy0, wx1, wy1], outline=(6, 7, 12), width=int(18 * s))
    d.line([(wx0 + wx1) // 2, wy0, (wx0 + wx1) // 2, wy1], fill=(6, 7, 12), width=int(14 * s))
    d.line([wx0, (wy0 + wy1) // 2, wx1, (wy0 + wy1) // 2], fill=(6, 7, 12), width=int(14 * s))
    d.ellipse([int(780 * s), int(390 * s), int(850 * s), int(460 * s)], fill=(150, 165, 200))
    # moonlight patch on floor
    d.polygon([(int(520 * s), int(1250 * s)), (int(900 * s), int(1250 * s)), (int(1060 * s), int(1600 * s)), (int(560 * s), int(1600 * s))], fill=(18, 22, 36))
    # bed
    d.rectangle([int(60 * s), int(1000 * s), int(760 * s), int(1330 * s)], fill=(5, 6, 10))
    d.rectangle([int(40 * s), int(860 * s), int(110 * s), int(1330 * s)], fill=(4, 5, 8))  # headboard
    # boy lying: pillow + head + blanket
    d.ellipse([int(120 * s), int(930 * s), int(330 * s), int(1020 * s)], fill=(22, 25, 38))
    d.ellipse([int(170 * s), int(895 * s), int(275 * s), int(1000 * s)], fill=(3, 3, 6))
    d.chord([int(230 * s), int(900 * s), int(780 * s), int(1110 * s)], 180, 360, fill=(28, 32, 50))
    d.rectangle([int(230 * s), int(1000 * s), int(760 * s), int(1040 * s)], fill=(28, 32, 50))
    # nightstand
    d.rectangle([int(800 * s), int(1060 * s), int(1010 * s), int(1330 * s)], fill=(6, 7, 11))
    # clock
    f = ImageFont.truetype(FB, int(40 * s))
    d.rectangle([int(830 * s), int(1000 * s), int(960 * s), int(1060 * s)], fill=(3, 3, 5))
    d.text((int(895 * s), int(1030 * s)), "03:17", font=f, fill=(200, 30, 40), anchor="mm")
    # phone on nightstand
    d.rectangle([int(965 * s), int(1048 * s), int(1000 * s), int(1060 * s)], fill=(160, 200, 255) if phone_lit else (20, 20, 26))
    return im

def door_layer():
    im = Image.new("RGB", (W, H), (10, 11, 18))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 1450, W, H], fill=(6, 7, 11))
    # door frame
    d.rectangle([250, 420, 830, 1460], fill=(4, 4, 7))
    d.rectangle([280, 450, 800, 1460], fill=(16, 18, 28))  # door
    # gap of light on right side (ajar)
    d.polygon([(735, 450), (800, 450), (800, 1460), (735, 1460)], fill=(70, 72, 80))
    d.polygon([(745, 450), (790, 450), (790, 1460), (745, 1460)], fill=(120, 118, 112))
    # handle
    d.ellipse([320, 930, 350, 960], fill=(40, 42, 55))
    # light spill on floor
    d.polygon([(735, 1460), (800, 1460), (980, H), (760, H)], fill=(40, 40, 46))
    return im

def corridor_layer():
    im = Image.new("RGB", (W, H), (6, 7, 11))
    d = ImageDraw.Draw(im)
    cx, cy = 540, 860
    fw, fh = 150, 260
    far = [cx - fw, cy - fh, cx + fw, cy + fh]
    d.polygon([(0, 0), (W, 0), (far[2], far[1]), (far[0], far[1])], fill=(14, 15, 22))  # ceiling
    d.polygon([(0, H), (W, H), (far[2], far[3]), (far[0], far[3])], fill=(20, 20, 26))  # floor
    d.polygon([(0, 0), (far[0], far[1]), (far[0], far[3]), (0, H)], fill=(18, 19, 28))  # left wall
    d.polygon([(W, 0), (far[2], far[1]), (far[2], far[3]), (W, H)], fill=(16, 17, 25))  # right wall
    d.rectangle(far, fill=(1, 1, 2))
    # doors along walls
    for t in [0.35, 0.65]:
        x0 = int(0 + (far[0] - 0) * t); x1 = int(x0 + 90 * (1 - t) + 20)
        y0 = int(0 + (far[1]) * t + 250 * (1 - t)); y1 = int(H + (far[3] - H) * t)
        d.polygon([(x0, y0), (x1, y0 + 20 * (1 - t)), (x1, y1 - 30 * (1 - t)), (x0, y1)], fill=(9, 10, 15))
        X0 = W - x0; X1 = W - x1
        d.polygon([(X0, y0), (X1, y0 + 20 * (1 - t)), (X1, y1 - 30 * (1 - t)), (X0, y1)], fill=(8, 9, 14))
    # ceiling lamp
    d.ellipse([cx - 60, 300, cx + 60, 330], fill=(60, 60, 58))
    return im

def under_bed_layer():
    im = Image.new("RGB", (W, H), (8, 9, 14))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 1250, W, H], fill=(14, 15, 22))  # floor
    d.rectangle([0, 0, W, 700], fill=(5, 6, 10))  # bed side
    d.rectangle([0, 680, W, 720], fill=(3, 3, 6))
    d.rectangle([0, 720, W, 1250], fill=(1, 1, 2))  # darkness under
    d.rectangle([60, 700, 110, 1260], fill=(4, 4, 7)); d.rectangle([970, 700, 1020, 1260], fill=(4, 4, 7))
    return im

def phone_sprite(scale=1.0, screen=None):
    pw, ph = int(560 * scale), int(1120 * scale)
    im = Image.new("RGBA", (pw + 200, ph + 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([100, 100, 100 + pw, 100 + ph], int(70 * scale), fill=(10, 10, 12, 255))
    if screen is not None:
        sc = screen.resize((pw - int(40 * scale), ph - int(40 * scale)))
        mask = Image.new("L", sc.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, sc.size[0] - 1, sc.size[1] - 1], int(52 * scale), fill=255)
        im.paste(sc, (100 + int(20 * scale), 100 + int(20 * scale)), mask)
    return im

def lock_screen(notif=None, time_txt="3:17", typing=None, photo=None):
    sw, sh = 520, 1080
    im = Image.new("RGB", (sw, sh), (18, 24, 44))
    g = radial  # unused
    d = ImageDraw.Draw(im)
    for y in range(sh):
        c = int(18 + 30 * (y / sh))
        d.line([0, y, sw, y], fill=(c // 2, c // 2 + 4, c + 20))
    d.text((sw / 2, 90), "giovedì 18 dicembre", font=ImageFont.truetype(FS, 24), fill=(220, 225, 240), anchor="mm")
    d.text((sw / 2, 190), time_txt, font=ImageFont.truetype(FB, 120), fill=(240, 242, 250), anchor="mm")
    if notif:
        d.rounded_rectangle([24, 330, sw - 24, 480], 30, fill=(60, 64, 78))
        d.rounded_rectangle([44, 352, 92, 400], 12, fill=(52, 199, 89))
        d.text((108, 352), "Numero sconosciuto", font=ImageFont.truetype(FB, 26), fill=(255, 255, 255))
        d.text((sw - 44, 354), "ora", font=ImageFont.truetype(FS, 20), fill=(190, 190, 200), anchor="ra")
        d.text((108, 400), notif, font=ImageFont.truetype(FS, 30), fill=(235, 235, 240))
    if typing is not None:
        d.rectangle([0, 0, sw, sh], fill=(12, 12, 16))
        d.text((sw / 2, 70), "Numero sconosciuto", font=ImageFont.truetype(FB, 26), fill=(255, 255, 255), anchor="mm")
        for i, m in enumerate(["Sei sveglio?"] * 4):
            y = 140 + i * 80
            d.rounded_rectangle([24, y, 250, y + 58], 26, fill=(48, 48, 56))
            d.text((44, y + 12), m, font=ImageFont.truetype(FS, 26), fill=(235, 235, 240))
        d.text((24, 470), "··· 41 messaggi ···", font=ImageFont.truetype(FS, 20), fill=(120, 120, 130))
        if typing.get("sent"):
            d.rounded_rectangle([sw - 200, 540, sw - 24, 600], 26, fill=(10, 132, 255))
            d.text((sw - 180, 552), "Chi sei?", font=ImageFont.truetype(FS, 28), fill=(255, 255, 255))
        d.rounded_rectangle([20, sh - 110, sw - 20, sh - 40], 34, outline=(80, 80, 90), width=3)
        d.text((44, sh - 92), typing.get("text", ""), font=ImageFont.truetype(FS, 30), fill=(240, 240, 240))
    if photo is not None:
        d.rectangle([0, 0, sw, sh], fill=(0, 0, 0))
        d.text((sw / 2, 60), "Numero sconosciuto", font=ImageFont.truetype(FB, 24), fill=(255, 255, 255), anchor="mm")
        im.paste(photo.resize((sw - 40, int((sw - 40) * 1.4))), (20, 140))
        d.rounded_rectangle([20, 920, 280, 985], 28, fill=(48, 48, 56))
        d.text((40, 935), "Guarda la foto.", font=ImageFont.truetype(FS, 26), fill=(235, 235, 240))
    return im

def boy_sitting_layer():
    im = Image.new("RGB", (W, H), (10, 12, 20))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 1300, W, H], fill=(5, 6, 10))
    d.rectangle([700, 300, 1000, 700], fill=(32, 42, 66))  # window
    d.rectangle([700, 300, 1000, 700], outline=(5, 5, 9), width=16)
    # body silhouette, three-quarter view
    d.ellipse([330, 560, 600, 870], fill=(4, 4, 7))  # head
    d.polygon([(250, 1500), (300, 980), (400, 880), (560, 880), (700, 1000), (780, 1500)], fill=(4, 4, 7))  # torso
    d.rectangle([430, 840, 520, 910], fill=(4, 4, 7))  # neck
    # blanket front
    d.chord([80, 1250, 1000, 1700], 180, 360, fill=(13, 15, 24))
    d.rectangle([80, 1470, 1000, H], fill=(13, 15, 24))
    # arms to phone
    d.polygon([(330, 1150), (560, 1170), (600, 1210), (340, 1240)], fill=(5, 5, 8))
    d.rounded_rectangle([540, 1080, 640, 1250], 14, fill=(170, 205, 255))  # phone screen (lit)
    d.polygon([(700, 1100), (630, 1180), (600, 1230), (720, 1260)], fill=(5, 5, 8))
    # face rim light
    rim = Image.new("L", (W, H), 0)
    ImageDraw.Draw(rim).ellipse([340, 570, 610, 880], fill=120)
    ImageDraw.Draw(rim).ellipse([300, 540, 560, 850], fill=0)
    rim = rim.filter(ImageFilter.GaussianBlur(18))
    face = Image.new("RGB", (W, H), (140, 175, 230))
    im = Image.composite(face, im, rim)
    return im

def text_sprite(text, font, color, maxw=920, shadow=True, italic=False):
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    words = text.split(); lines = []; cur = ""
    for w in words:
        t = (cur + " " + w).strip()
        if tmp.textlength(t, font=font) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur)
    lh = int(font.size * 1.28)
    hh = lh * len(lines) + 60
    im = Image.new("RGBA", (W, hh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        d.text((W / 2, 30 + i * lh + lh / 2), l, font=font, fill=color + (255,), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0, 255))
    return im

def comp(base, spr, x, y, alpha):
    if alpha <= 0: return
    a = spr if isinstance(spr, np.ndarray) else np.array(spr)
    sh, sw = a.shape[:2]; x, y = int(x), int(y)
    x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + sw, W), min(y + sh, H)
    if x1 <= x0 or y1 <= y0: return
    s = a[y0 - y:y1 - y, x0 - x:x1 - x]
    al = (s[..., 3:4].astype(np.uint16) * int(alpha * 255)) // 255
    roi = base[y0:y1, x0:x1]
    roi[:] = ((s[..., 2::-1].astype(np.uint16) * al + roi.astype(np.uint16) * (255 - al)) // 255).astype(np.uint8)

# ---------- subtitles ----------
FN = ImageFont.truetype(FB, 64)
FBOY = ImageFont.truetype(FI, 66)
def sub(text, who):
    if who == "R": return np.array(text_sprite("«" + text + "»", FBOY, BOY))
    return np.array(text_sprite(text, FN, NARR))

# ---------- scenes ----------
# each: (duration, subtitles [(t0,t1,text,who)], draw(frame_index, t) -> BGR)
SCENES = []
SUBY = 1330

def scene(d, subs):
    def deco(fn): SCENES.append((d, subs, fn)); return fn
    return deco

ROOM = bgr(room_layer())
ROOM_LIT = bgr(room_layer(True))
PHONE_GLOW = radial(980, 1040, 420, 380, (120, 160, 255), 1.6)
CEIL_GLOW = radial(900, 300, 700, 500, (40, 55, 90), 1.5)
CLOCK_GLOW = radial(895, 1030, 160, 90, (200, 20, 30), 1.5)

@scene(6.0, [(0.4, 5.8, "Ogni notte, alle 3:17, il telefono di Marco si illuminava.", "N")])
def s1(f, t):
    lit = 1.2 < t < 3.6 or t > 4.6
    base = ROOM_LIT if lit else ROOM
    fr = base.copy()
    if lit:
        k = 0.85 + 0.15 * math.sin(t * 30)
        fr = cv2.addWeighted(fr, 1, PHONE_GLOW, 0.55 * k, 0)
        fr = cv2.addWeighted(fr, 1, CEIL_GLOW, 0.5 * k, 0)
    fr = cv2.addWeighted(fr, 1, CLOCK_GLOW, 0.35, 0)
    return kb(fr, 1.0 + 0.12 * smooth(t / 6), 760, 1050)

NOTIF1 = None
def phone_closeup(t, screen_img, lit=1.0, shake=0.0):
    fr = np.full((H, W, 3), (8, 6, 6), np.uint8)
    fr = cv2.addWeighted(fr, 1, radial(W / 2, H * 0.47, 700, 900, (60, 80, 140), 1.3) if False else GLOW_CU, lit, 0)
    sp = PHONE_CACHE.get(id(screen_img))
    if sp is None:
        sp = np.array(phone_sprite(1.0, screen_img)); PHONE_CACHE[id(screen_img)] = sp
    sx = int(shake * math.sin(t * 95))
    comp(fr, sp, (W - sp.shape[1]) / 2 + sx, 170, 1.0)
    # hand silhouette at bottom
    comp(fr, HAND, 0, 0, 1.0)
    return fr

PHONE_CACHE = {}
GLOW_CU = radial(W / 2, H * 0.45, 700, 950, (50, 70, 130), 1.3)
hand = Image.new("RGBA", (W, H), (0, 0, 0, 0))
hd = ImageDraw.Draw(hand)
hd.polygon([(0, H), (0, 1480), (200, 1240), (290, 1180), (330, 1330), (360, H)], fill=(3, 3, 5, 255))
for fy in (860, 970, 1080): hd.rounded_rectangle([225, fy, 300, fy + 80], 34, fill=(3, 3, 5, 255))
hd.polygon([(W, H), (W, 1430), (880, 1230), (800, 1330), (760, H)], fill=(3, 3, 5, 255))
hd.ellipse([735, 1150, 870, 1250], fill=(3, 3, 5, 255))
HAND = np.array(hand)

SCR_NOTIF1 = lock_screen("Sei sveglio?")
SCR_PLAIN = lock_screen(None)

@scene(5.0, [(0.2, 2.6, "Sempre lo stesso numero sconosciuto.", "N"), (2.6, 4.9, "Sempre lo stesso messaggio.", "N")])
def s2(f, t):
    scr = SCR_NOTIF1 if t > 0.6 else SCR_PLAIN
    fr = phone_closeup(t, scr, 1.0, 7 if 0.6 < t < 1.2 else 0)
    return kb(fr, 1.0 + 0.08 * smooth(t / 5), W / 2, 700)

BOYL = bgr(boy_sitting_layer())
FACE_GLOW = radial(560, 1000, 380, 420, (90, 130, 220), 1.4)

@scene(5.0, [(0.2, 2.4, "Sei sveglio?", "N"), (2.4, 4.9, "Ma chi scrive a quest'ora?", "R")])
def s3(f, t):
    k = 0.75 + 0.25 * math.sin(t * 2.2) + 0.05 * rng.random()
    fr = cv2.addWeighted(BOYL, 1, FACE_GLOW, 0.5 * k, 0)
    return kb(fr, 1.05 + 0.1 * smooth(t / 5), 480, 800)

FCOUNT = ImageFont.truetype(FB, 120)
COUNT_SPR = {}
@scene(6.5, [(0.3, 3.4, "Marco non rispose. Né quella notte…", "N"), (3.4, 6.4, "…né le quaranta successive.", "N")])
def s4(f, t):
    n = min(41, 1 + int(40 * smooth((t - 0.3) / 5.2)))
    lit = (f // 3) % 2 == 0 and t < 5.6
    fr = (ROOM_LIT if lit else ROOM).copy()
    if lit:
        fr = cv2.addWeighted(fr, 1, PHONE_GLOW, 0.5, 0)
        fr = cv2.addWeighted(fr, 1, CEIL_GLOW, 0.4, 0)
    fr = kb(fr, 1.0)
    if n not in COUNT_SPR:
        COUNT_SPR[n] = np.array(text_sprite(f"NOTTE {n}", FCOUNT, RED))
    comp(fr, COUNT_SPR[n], 0, 330, 1.0)
    return fr

@scene(6.5, [(0.2, 2.8, "La quarantaduesima notte, non ce la fece più.", "N"), (3.4, 6.4, "Chi sei?", "R")])
def s5(f, t):
    txt = "Chi sei?"
    nch = int(max(0, min(len(txt), (t - 2.6) / 0.18)))
    sent = t > 5.0
    key = ("typ", nch, sent)
    if key not in TYP: TYP[key] = lock_screen(typing={"text": "" if sent else txt[:nch], "sent": sent})
    fr = phone_closeup(t, TYP[key], 0.9)
    return kb(fr, 1.04 + 0.05 * smooth(t / 6.5), W / 2, 800)
TYP = {}

SCR_NOTIF2 = lock_screen("Guarda la foto.")
@scene(3.5, [(0.3, 3.4, "La risposta arrivò subito.", "N")])
def s6(f, t):
    scr = SCR_NOTIF2 if t > 0.5 else SCR_PLAIN
    fr = phone_closeup(t, scr, 1.0, 9 if 0.5 < t < 1.1 else 0)
    return kb(fr, 1.0 + 0.06 * smooth(t / 3.5), W / 2, 600)

# photo: bedroom seen from doorway
ph = room_layer(False, 540, 960).resize((540, 760))
pd = ImageDraw.Draw(ph)
pd.rectangle([0, 0, 70, 760], fill=(2, 2, 3)); pd.rectangle([470, 0, 540, 760], fill=(2, 2, 3)); pd.rectangle([0, 0, 540, 40], fill=(2, 2, 3))
ph = ph.filter(ImageFilter.GaussianBlur(1.2))
SCR_PHOTO = lock_screen(photo=ph)
@scene(6.5, [(0.2, 2.6, "Era una foto della sua camera.", "N"), (2.6, 4.6, "Scattata dal corridoio.", "N"), (4.6, 6.4, "Mentre lui dormiva.", "N")])
def s7(f, t):
    fr = phone_closeup(t, SCR_PHOTO, 0.9)
    return kb(fr, 1.0 + 0.22 * smooth(t / 6.5), W / 2, 640)

DOOR = bgr(door_layer())
DOOR_GLOW = radial(770, 950, 300, 700, (60, 58, 50), 1.5)
@scene(5.0, [(0.3, 2.6, "La porta… è aperta.", "R"), (2.6, 4.9, "Come adesso.", "R")])
def s8(f, t):
    fl = 0.6 + 0.4 * (1 if (f % 23) > 2 else 0.2)
    fr = cv2.addWeighted(DOOR, 1, DOOR_GLOW, 0.6 * fl, 0)
    return kb(fr, 1.0 + 0.18 * smooth(t / 5), 770, 950)

COR = bgr(corridor_layer())
LAMP = radial(540, 320, 600, 500, (90, 90, 80), 1.6)
@scene(5.5, [(0.3, 2.8, "Marco si girò lentamente.", "N"), (2.8, 5.4, "Il corridoio era vuoto.", "N")])
def s9(f, t):
    on = 0.15 if (17 < f % 47 < 21 or 30 < f % 61 < 33) else 1.0
    fr = cv2.addWeighted(COR, on * 0.9 + 0.1, LAMP, 0.7 * on, 0)
    pan = -260 * (1 - smooth(t / 1.4))
    return kb(fr, 1.0 + 0.25 * smooth(t / 5.5), 540, 860, dx=pan)

SCR_NOTIF3 = lock_screen("Non lì. Sotto.", time_txt="3:18")
@scene(4.0, [(0.2, 1.4, "Poi il telefono vibrò di nuovo.", "N")])
def s10(f, t):
    scr = SCR_NOTIF3 if t > 1.4 else SCR_PLAIN
    fr = phone_closeup(t, scr, 1.0, 10 if 1.4 < t < 2.1 else 0)
    return kb(fr, 1.0 + 0.12 * smooth((t - 1.4) / 2.6), W / 2, 560)

UB = bgr(under_bed_layer())
eyes = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ed = ImageDraw.Draw(eyes)
for ex in (470, 600):
    ed.ellipse([ex - 22, 960, ex + 22, 982], fill=(225, 225, 205, 255))
eyes = Image.alpha_composite(eyes.filter(ImageFilter.GaussianBlur(10)), eyes)
EYES = np.array(eyes)
@scene(5.5, [(0.4, 2.6, "Sotto…?", "R")])
def s11(f, t):
    fr = UB.copy()
    a = smooth((t - 2.8) / 0.6)
    blink = 0 if 4.3 < t < 4.42 else 1
    comp(fr, EYES, 0, 0, a * blink)
    if t > 5.3: fr[:] = 0
    return kb(fr, 1.0 + 0.2 * smooth(t / 5.5), 540, 970, dy=-120 * (1 - smooth(t / 2.5)))

FE1 = ImageFont.truetype(FB, 108); FE2 = ImageFont.truetype(FS, 54)
E1 = np.array(text_sprite("PARTE 2 DOMANI", FE1, RED)); E2 = np.array(text_sprite("Segui @storieinsonni", FE2, NARR))
@scene(3.5, [])
def s12(f, t):
    fr = np.zeros((H, W, 3), np.uint8)
    comp(fr, E1, 0, 800, ease(t / 0.5))
    comp(fr, E2, 0, 980, ease((t - 0.5) / 0.5))
    return fr

# ---------- render ----------
def render_scene(i, start_frame):
    d, subs, fn = SCENES[i]
    N = int(round(d * FPS))
    spr = [(a, b, sub(tx, who)) for a, b, tx, who in subs]
    tmp = f"{OUT}/s{i:02d}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-f", "mp4", tmp], stdin=subprocess.PIPE)
    for f in range(N):
        t = f / FPS
        fr = fn(f, t)
        fr = cv2.multiply(fr, VIG3, scale=1 / 255)
        cv2.add(fr, GRAIN[(start_frame + f) % 6], dst=fr)
        for a, b, s in spr:
            al = min(ease((t - a) / 0.2), 1 - ease((t - (b - 0.15)) / 0.15))
            comp(fr, s, 0, SUBY, al)
        # scene cross-dip: fade from black at start, to black at end (short)
        k = min(1, t / 0.18, (d - t) / 0.18)
        if k < 1: fr = (fr.astype(np.uint16) * int(max(k, 0) * 255) // 255).astype(np.uint8)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait(); assert p.returncode == 0
    os.rename(tmp, f"{OUT}/s{i:02d}.mp4")

def still(i, t, path):
    d, subs, fn = SCENES[i]
    f = int(t * FPS)
    fr = fn(f, t)
    fr = cv2.multiply(fr, VIG3, scale=1 / 255)
    for a, b, tx, who in subs:
        if a <= t <= b: comp(fr, sub(tx, who), 0, SUBY, 1)
    cv2.imwrite(path, fr)

def audio(starts, total):
    sr = 44100; n = int(total * sr); tA = np.arange(n) / sr
    a = 0.09 * np.sin(2 * np.pi * 55 * tA) + 0.05 * np.sin(2 * np.pi * 82.4 * tA + .3) + 0.025 * np.sin(2 * np.pi * 116.5 * tA)
    a *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.1 * tA)
    a += np.convolve(np.random.default_rng(2).normal(0, 1, n), np.ones(220) / 220, mode="same") * 0.22
    def add(t0, sig):
        st = int(t0 * sr); e = min(n, st + len(sig)); a[st:e] += sig[:e - st]
    def ping(t0):
        for j, (off, fq) in enumerate([(0, 1320), (0.17, 1760)]):
            L = int(.35 * sr); tt = np.arange(L) / sr; add(t0 + off, 0.2 * np.sin(2 * np.pi * fq * tt) * np.exp(-tt * 14))
    def buzz(t0, dur=0.6):
        L = int(dur * sr); tt = np.arange(L) / sr; add(t0, 0.18 * np.sign(np.sin(2 * np.pi * 150 * tt)) * (np.sin(2 * np.pi * 12 * tt) > 0) * np.exp(-tt * 1.5))
    def hit(t0, amp=0.55):
        L = int(1.8 * sr); tt = np.arange(L) / sr; add(t0, amp * np.sin(2 * np.pi * (50 - 12 * tt) * tt) * np.exp(-tt * 2.2))
    def beat(t0):
        for off in (0, 0.22):
            L = int(.25 * sr); tt = np.arange(L) / sr; add(t0 + off, 0.35 * np.sin(2 * np.pi * 45 * tt) * np.exp(-tt * 18))
    S = starts
    ping(S[0] + 1.2); buzz(S[0] + 1.2)
    ping(S[1] + 0.6); buzz(S[1] + 0.6)
    for k in range(20): L = int(.05 * sr); tt = np.arange(L) / sr; add(S[3] + 0.3 + k * 0.27, 0.05 * np.sin(2 * np.pi * 1500 * tt) * np.exp(-tt * 60))
    for k in range(8): L = int(.04 * sr); tt = np.arange(L) / sr; add(S[4] + 2.6 + k * 0.18, 0.06 * np.random.default_rng(k).normal(0, 1, L) * np.exp(-tt * 80))
    L = int(.3 * sr); tt = np.arange(L) / sr; add(S[4] + 5.0, 0.15 * np.sin(2 * np.pi * (600 + 1600 * tt) * tt) * np.exp(-tt * 10))
    ping(S[5] + 0.5); buzz(S[5] + 0.5)
    hit(S[6] + 0.2); hit(S[7] + 0.2, 0.4)
    for k in range(10): beat(S[8] + k * 0.55)
    ping(S[9] + 1.4); buzz(S[9] + 1.4)
    hit(S[10] + 2.8, 0.8)
    L = int(1.2 * sr); tt = np.arange(L) / sr; add(S[10] + 2.8, 0.12 * np.sin(2 * np.pi * (2200 - 900 * tt) * tt) * np.exp(-tt * 2))
    a *= np.clip(tA / 1.5, 0, 1) * np.clip((total - tA) / 1.2, 0, 1)
    a = np.clip(a / max(1, np.abs(a).max() / 0.9), -1, 1)
    with wave.open(f"{OUT}/audio.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    starts = []; s = 0
    for d, _, _ in SCENES: starts.append(s / FPS); s += int(round(d * FPS))
    total = s / FPS
    if sys.argv[1] == "stills":
        pts = [(0, 3.0), (1, 2.0), (2, 3.0), (3, 3.0), (4, 4.0), (6, 5.0), (7, 3.0), (8, 4.0), (10, 4.0)]
        for i, t in pts: still(i, t, f"{OUT}/st{i:02d}.jpg")
    elif sys.argv[1] == "all":
        sf = 0
        for i, (d, _, _) in enumerate(SCENES):
            render_scene(i, sf); sf += int(round(d * FPS))
        audio(starts, total)
        print("total", total)
