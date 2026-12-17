import sys, json, os, math, wave, subprocess
sys.path.insert(0, "/home/claude/storia2")
import numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import render as R  # helpers from episode 1

W, H, FPS = R.W, R.H, R.FPS
OUT = "/home/claude/storia3/out"; os.makedirs(OUT, exist_ok=True)
VO = "/home/claude/voce2"
info = json.load(open(f"{VO}/lines.json"))
LINES = [info[str(i)] for i in range(len(info))]
for i, l in enumerate(LINES): l["file"] = f"{VO}/l{i:02d}.wav"
smooth, ease, kb, comp, bgr = R.smooth, R.ease, R.kb, R.comp, R.bgr

# ---------- layers ----------
def room_variant(boy=True):
    im = R.room_layer()
    if not boy:
        d = ImageDraw.Draw(im)
        d.rectangle([110, 880, 790, 1120], fill=(5, 6, 10))   # wipe
        d.ellipse([120, 930, 330, 1020], fill=(22, 25, 38))  # pillow
        d.rectangle([330, 985, 760, 1040], fill=(22, 25, 40))  # flat blanket
    return bgr(im)

def brighten(img, a=3.0, b=28):
    out = cv2.convertScaleAbs(img, alpha=a, beta=b)
    tint = np.full_like(out, (10, 25, 40))  # warm (BGR)
    return cv2.add(out, tint)

ROOM_DARK_EMPTY = room_variant(False)
ROOM_BRIGHT_EMPTY = brighten(ROOM_DARK_EMPTY)
ROOM_DARK_BOY = room_variant(True)
ROOM_BRIGHT_BOY = brighten(ROOM_DARK_BOY)
UB_BRIGHT = brighten(R.UB, 3.6, 30)
CLOCK_GLOW = R.CLOCK_GLOW

def chat_screen(typing="", sent=False):
    sw, sh = 520, 1080
    im = Image.new("RGB", (sw, sh), (12, 12, 16)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(R.FS, 26)
    d.text((sw / 2, 70), "Numero sconosciuto", font=ImageFont.truetype(R.FB, 26), fill=(255, 255, 255), anchor="mm")
    y = 140
    for who, m in [("o", "Guarda la foto."), ("o", "Non lì. Sotto."), ("o", "Non urlare.")]:
        wv = d.textlength(m, font=f) + 40
        d.rounded_rectangle([24, y, 24 + wv, y + 58], 26, fill=(48, 48, 56)); d.text((44, y + 12), m, font=f, fill=(235, 235, 240)); y += 80
    if sent:
        m = "Cosa vuoi da me?"; wv = d.textlength(m, font=f) + 40
        d.rounded_rectangle([sw - 24 - wv, y + 10, sw - 24, y + 68], 26, fill=(10, 132, 255)); d.text((sw - 24 - wv + 20, y + 22), m, font=f, fill=(255, 255, 255))
    d.rounded_rectangle([20, sh - 110, sw - 20, sh - 40], 34, outline=(80, 80, 90), width=3)
    d.text((44, sh - 92), typing, font=ImageFont.truetype(R.FS, 30), fill=(240, 240, 240))
    return im

SCR = {
    "plain": R.lock_screen(None, time_txt="3:19"),
    "n1": R.lock_screen("Non urlare.", time_txt="3:19"),
    "n2": R.lock_screen("Il mio posto.", time_txt="3:20"),
    "plain2": R.lock_screen(None, time_txt="3:22"),
    "n3": R.lock_screen("Adesso il posto sotto è tuo.", time_txt="3:22"),
}

# ---------- timeline from voice ----------
# scene: id -> dict(min, extra before first line, notif time, etc.)
SC = {1: 5.0, 2: 4.6, 3: 4.2, 4: 5.4, 5: 4.2, 6: 4.8, 7: 5.0, 8: 6.2, 9: 4.4, 10: 4.6, 11: 3.8, 12: 3.6}
LEAD = {1: 0.6, 2: 0.3, 3: 0.2, 4: 0.3, 5: 0.3, 6: 0.3, 7: 0.3, 8: 0.3, 9: 0.7, 10: 1.2, 11: 0.3}
GAP = 0.3
placed = {}  # scene -> list of (t0, t1, line)
for sc in range(1, 12):
    t = LEAD[sc]; lst = []
    for l in LINES:
        if l["scene"] == sc:
            if sc == 4 and l["who"] == "R": t += 0.4
            lst.append((t, t + l["dur"], l)); t += l["dur"] + GAP
    placed[sc] = lst
    end = lst[-1][1] if lst else 0
    tail = {3: 2.0, 6: 1.6, 8: 1.0, 9: 0.9, 11: 1.6}.get(sc, 0.6)
    SC[sc] = max(SC[sc], end + tail)

# ---------- scene draw functions ----------
def sc1(f, t, D):
    fr = R.UB.copy()
    blink = 0 if (1.8 < t < 1.92 or 3.9 < t < 4.0) else 1
    comp(fr, R.EYES, 0, 0, blink)
    return kb(fr, 1.15 + 0.15 * smooth(t / D), 535, 970)

def sc2(f, t, D):
    k = 0.75 + 0.2 * math.sin(t * 1.6)
    fr = cv2.addWeighted(R.BOYL, 1, R.FACE_GLOW, 0.5 * k, 0)
    return kb(fr, 1.15 + 0.12 * smooth(t / D), 470, 760)

def notif_scene(t, D, key, t_n, z0=1.0, zc=600):
    scr = SCR[key] if t > t_n else SCR["plain" if key != "n3" else "plain2"]
    fr = R.phone_closeup(t, scr, 1.0, 9 if t_n < t < t_n + 0.6 else 0)
    return kb(fr, z0 + 0.1 * smooth((t - t_n) / max(0.1, D - t_n)), W / 2, zc)

T_N1 = None
def sc3(f, t, D):
    return notif_scene(t, D, "n1", placed[3][0][1] + 0.1)

TYP = {}
def sc4(f, t, D):
    r0, r1, _ = placed[4][1]
    txt = "Cosa vuoi da me?"
    n = int(max(0, min(len(txt), (t - (r0 - 0.2)) / 0.07)))
    sent = t > r1 + 0.15
    key = (n, sent)
    if key not in TYP: TYP[key] = chat_screen("" if sent else txt[:n], sent)
    fr = R.phone_closeup(t, TYP[key], 0.9)
    return kb(fr, 1.04 + 0.05 * smooth(t / D), W / 2, 800)

def sc5(f, t, D):
    return notif_scene(t, D, "n2", placed[5][0][1] - 0.4)

def sc6(f, t, D):
    t_on = placed[6][0][1] + 0.2
    if t < t_on:
        fr = cv2.addWeighted(ROOM_DARK_EMPTY, 1, CLOCK_GLOW, 0.35, 0)
    else:
        fr = ROOM_BRIGHT_EMPTY.copy()
        if t < t_on + 0.12: fr = cv2.addWeighted(fr, 0.4, np.full_like(fr, 255), 0.6, 0)
    return kb(fr, 1.0 + 0.06 * smooth(t / D), 540, 1000)

def sc7(f, t, D):
    return kb(UB_BRIGHT, 1.1 + 0.1 * smooth(t / D), 540, 970, dy=-60 * (1 - smooth(t / 2)))

def sc8(f, t, D):
    pan = 1 - smooth(t / 2.2)
    return kb(ROOM_BRIGHT_BOY, 1.05 + 0.35 * smooth(t / D), 360, 980, dx=260 * pan)

def sc9(f, t, D):
    fr = ROOM_BRIGHT_BOY
    return kb(fr, 2.2 + 0.8 * smooth(t / D), 222, 950)

def sc10(f, t, D):
    return notif_scene(t, D, "n3", 0.5)

def sc11(f, t, D):
    t_off = placed[11][0][1] + 0.1
    if t >= t_off: return np.zeros((H, W, 3), np.uint8)
    on = 0.2 if (f % 11 in (3, 4) or (t > t_off - 0.8 and f % 5 < 2)) else 1.0
    return kb(cv2.convertScaleAbs(ROOM_BRIGHT_BOY, alpha=on), 1.0)

FE1 = ImageFont.truetype(R.FB, 92); FE2 = ImageFont.truetype(R.FS, 50)
E1 = np.array(R.text_sprite("PARTE 3 DOMANI", FE1, R.RED, maxw=1000)); E2 = np.array(R.text_sprite("Segui @storieinsonni", FE2, R.NARR))
def sc12(f, t, D):
    fr = np.zeros((H, W, 3), np.uint8)
    comp(fr, E1, 0, 780, ease((t - 0.2) / 0.6)); comp(fr, E2, 0, 930, ease((t - 0.8) / 0.5))
    return fr

FN = {1: sc1, 2: sc2, 3: sc3, 4: sc4, 5: sc5, 6: sc6, 7: sc7, 8: sc8, 9: sc9, 10: sc10, 11: sc11, 12: sc12}
STARTS = {}; s = 0
for sc in range(1, 13): STARTS[sc] = s / FPS; s += int(round(SC[sc] * FPS))
TOTAL = s / FPS

def subs_for(sc):
    out = []
    for t0, t1, l in placed.get(sc, []):
        out.append((t0 - 0.05, t1 + 0.15, R.sub(l["text"].replace("...", "…"), l["who"])))
    return out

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

subs_for_cache = {sc: subs_for(sc) for sc in range(1, 13)}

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
    a += np.convolve(np.random.default_rng(3).normal(0, 1, n), np.ones(220) / 220, mode="same") * 0.22
    def add(t0, sig):
        st = int(t0 * sr); e = min(n, st + len(sig))
        if st < n: a[st:e] += sig[:e - st]
    def tone(L, fq, amp, dec): tt = np.arange(int(L * sr)) / sr; return amp * np.sin(2 * np.pi * fq * tt) * np.exp(-tt * dec)
    def ping(t0): add(t0, tone(.35, 1320, .2, 14)); add(t0 + .17, tone(.35, 1760, .2, 14))
    def buzz(t0):
        tt = np.arange(int(.6 * sr)) / sr; add(t0, 0.18 * np.sign(np.sin(2 * np.pi * 150 * tt)) * (np.sin(2 * np.pi * 12 * tt) > 0) * np.exp(-tt * 1.5))
    def hit(t0, amp=.55): tt = np.arange(int(1.8 * sr)) / sr; add(t0, amp * np.sin(2 * np.pi * (50 - 12 * tt) * tt) * np.exp(-tt * 2.2))
    def beat(t0): add(t0, tone(.25, 45, .35, 18)); add(t0 + .22, tone(.25, 45, .35, 18))
    S = STARTS
    hit(S[1] + 0.2, 0.6)
    for k in range(int(SC[2] / 0.5)): beat(S[2] + k * 0.5)
    t = S[3] + placed[3][0][1] + 0.1; ping(t); buzz(t)
    r0 = placed[4][1][0]
    for k in range(14): add(S[4] + r0 - 0.2 + k * 0.08, 0.05 * np.random.default_rng(k).normal(0, 1, int(.03 * sr)))
    add(S[4] + placed[4][1][1] + 0.15, tone(.3, 900, .12, 10))
    t = S[5] + placed[5][0][1] - 0.4; ping(t); buzz(t)
    t = S[6] + placed[6][0][1] + 0.2; add(t, 0.4 * np.random.default_rng(9).normal(0, 1, int(.02 * sr)))
    hit(S[8] + placed[8][1][0] + 0.8, 0.7)
    hit(S[9] + 0.3, 0.5)
    t = S[10] + 0.5; ping(t); buzz(t)
    t_off = S[11] + placed[11][0][1] + 0.1
    for k in range(10): add(S[11] + k * 0.25, 0.04 * np.random.default_rng(20 + k).normal(0, 1, int(.05 * sr)))
    hit(t_off, 0.9)
    a *= np.clip(tA / 1.0, 0, 1) * np.clip((TOTAL - tA) / 1.2, 0, 1)
    bg = a * 0.45
    # voice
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
            t = SC[sc] * (0.85 if sc not in (6, 11) else 0.95)
            if sc == 11: t = placed[11][0][0] + 0.5
            still(sc, t, f"{OUT}/st{sc:02d}.jpg")
    elif cmd == "one":
        render(int(sys.argv[2]))
    elif cmd == "all":
        for sc in range(1, 13): render(sc)
        audio()
