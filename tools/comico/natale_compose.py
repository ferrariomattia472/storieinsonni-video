"""Montaggio: fotogrammi 3D + sottotitoli + onomatopee + voce + musica + effetti."""
import json, os, sys, math, subprocess, re
import numpy as np, soundfile as sf, librosa
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS = 24; W, H = 1080, 1920; SR = 44100
BASE = "/home/claude/natale"
_tj = json.load(open(f"{BASE}/timeline.json"))
VOICE = _tj.get("voice") if isinstance(_tj, dict) else None
tl = _tj["shots"] if isinstance(_tj, dict) else _tj
TL = {o["i"]: o for o in tl}
TOTAL = tl[-1]["f1"]
FONT = f"{BASE}/fonts/LuckiestGuy-Regular.ttf"
OUT = sys.argv[1] if len(sys.argv) > 1 else f"{BASE}/natale.mp4"
ONLY = None  # per anteprime: lista di righe
if len(sys.argv) > 2: ONLY = [int(x) for x in sys.argv[2].split(",")]

# ------------------------------------------------------------- onomatopee: (riga, da secondo, testo, colore)
YEL, RED, CYA, WHT, GRN = "#ffd400", "#ff3b3b", "#3fe0ff", "#ffffff", "#5cff7a"
def wt(i, prefix, k=0):  # secondo (relativo allo shot) in cui inizia una parola
    ws = [w for w in TL[i]["words"] if w[0].lower().startswith(prefix.lower())]
    return ws[min(k, len(ws) - 1)][1]
ONO = [
    (0, 0.0, "PRANZO DI NATALE", RED), (0, "BEEP", "PORCO DIO!!", RED), (1, wt(1, "mangia"), "MANGIA!", RED),
    (2, wt(2, "cintura"), "SBANG!", YEL), (2, wt(2, "secondo"), "IL SECONDO!", YEL), (3, wt(3, "vede"), "BECCATO!", RED),
    (4, 0.0, "DOPPIA PORZIONE", YEL), (4, wt(4, "Cazzo"), "NOOO!", RED),
    (20, 0.0, "PORCO DIO!!", RED), (20, wt(20, "NON"), "NON CE L'HO!", RED), (7, wt(7, "finestra"), "CRASH!", CYA), (7, wt(7, "nevica"), "BRRR...", WHT), (8, wt(8, "slitta"), "HOP!", YEL),
    (9, wt(9, "decolla"), "WHOOSH!", CYA), (9, wt(9, "fissa"), "...", WHT), (10, wt(10, "biscotto"), "BISCOTTO?", YEL),
    (10, wt(10, "vaffanculo"), "SBAM!", RED), (11, wt(11, "Precipitate"), "AAAAAH!", RED), (12, 0.0, "BOOM!", YEL),
    (12, wt(12, "Silenzio"), "SILENZIO...", WHT), (13, 0.0, "HEY HO!", GRN), (14, wt(14, "lasagne"), "LASAGNE!", YEL),
    (15, 0.0, "DIN DIN DIN", YEL), (16, wt(16, "tetto"), "CRASH!", RED), (16, wt(16, "tavola"), "SBAM!", YEL),
    (17, 0.2, "...", WHT), (18, wt(18, "Mangia"), "MANGIA!", RED), (19, 0.0, "26 DICEMBRE", RED),
]
def _beep_t():  # inizio della parola censurata nella prima battuta
    for w, a, b in TL[0]["words"]:
        if w.startswith("Porco"): p0 = a
        if w.startswith("Dio"): return p0, b
    return None
BEEP = _beep_t()
ONO = [(i, (BEEP[0] if t0 == "BEEP" else t0), txt, c) for (i, t0, txt, c) in ONO if t0 != "BEEP" or BEEP]
def ev(i, frac):  # frazione dello shot -> secondi relativi
    return TL[i]["N"] * frac / FPS
ANCH = {}  # render già alla durata giusta: nessuna rimappatura
EVT = {}

# ------------------------------------------------------------- sottotitoli a blocchi
def chunks(line):
    words = line["text"].replace("«", "").replace("»", "").split()
    ww = line["words"]
    if len(ww) == len(words):
        times = [w[1] for w in ww]
    else:  # distribuzione proporzionale ai caratteri
        tot = sum(len(w) + 1 for w in words); acc = 0; times = []
        for w in words:
            times.append(line["dur"] * acc / tot); acc += len(w) + 1
    out = []; cur = []; ct = None
    for w, t in zip(words, times):
        if not cur: ct = t
        cur.append(w)
        n = len(" ".join(cur))
        if (len(cur) >= 2 and n >= 8) or n >= 12 or len(cur) >= 3 or w.endswith((".", ",", "?", "!", ":")):
            out.append((ct, " ".join(cur))); cur = []
    if cur: out.append((ct, " ".join(cur)))
    return out

_fcache = {}
def font(sz):
    if sz not in _fcache: _fcache[sz] = ImageFont.truetype(FONT, sz)
    return _fcache[sz]

def draw_text(img, txt, cx, cy, size, fill, stroke=9, scale=1.0, rot=0.0, maxw=980):
    sz = int(size * scale)
    f = font(sz)
    while f.getlength(txt) > maxw and sz > 30:
        sz -= 4; f = font(sz)
    tw = int(f.getlength(txt)) + 60; th = sz + 60
    layer = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    d.text((tw / 2 + 5, th / 2 + 7), txt, font=f, fill=(0, 0, 0, 150), anchor="mm", stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
    d.text((tw / 2, th / 2), txt, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill="#141414")
    if rot: layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))

def pop(age_f):  # scala "pop-in"
    if age_f < 0: return 0.75
    k = min(1.0, age_f / 4)
    return 1.0 + 0.35 * math.sin(k * math.pi) * (1 - k) + (0.0 if k >= 1 else -0.25 * (1 - k))

# ------------------------------------------------------------- audio
rng = np.random.default_rng(1)
def tone(f, d, kind="sine", amp=1.0):
    t = np.arange(int(d * SR)) / SR
    ph = 2 * np.pi * np.cumsum(np.broadcast_to(f, t.shape)) / SR if np.ndim(f) else 2 * np.pi * f * t
    if kind == "sine": s = np.sin(ph)
    elif kind == "square": s = np.sign(np.sin(ph)) * 0.5
    elif kind == "saw": s = 2 * ((ph / (2 * np.pi)) % 1) - 1
    else: s = np.sin(ph)
    return s * amp
def env(n, a=0.005, r=None, shape=3.0):
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4))
    if r: e *= np.exp(-t / r)
    return e
def noise(d): return rng.standard_normal(int(d * SR))
def bp(x, lo, hi):
    import scipy.signal as ss
    b, a = ss.butter(2, [lo / (SR / 2), hi / (SR / 2)], "band"); return ss.lfilter(b, a, x)
def lp(x, hi):
    import scipy.signal as ss
    b, a = ss.butter(2, hi / (SR / 2)); return ss.lfilter(b, a, x)

def sfx(name):
    if name == "click":
        x = bp(noise(0.03), 2000, 8000) * env(int(0.03 * SR), 0.001, 0.006); return x * 0.8
    if name == "thud":
        n = int(0.35 * SR); f = np.linspace(110, 40, n)
        return (tone(f, 0.35) * env(n, 0.002, 0.08) + lp(noise(0.35), 600) * env(n, 0.001, 0.03) * 0.6) * 1.0
    if name == "whoosh":
        d = 0.5; n = int(d * SR); e = np.sin(np.linspace(0, np.pi, n)) ** 2
        return bp(noise(d), 500, 3500) * e * 0.5
    if name == "slide_up":
        d = 0.7; n = int(d * SR); return tone(np.linspace(500, 2200, n), d) * env(n, 0.02, 0.5) * 0.35
    if name == "fall":
        d = 1.6; n = int(d * SR); return tone(np.geomspace(2200, 350, n), d) * np.minimum(1, np.linspace(0, 6, n)) * 0.3
    if name == "ring":
        out = []
        for k in range(2):
            n = int(0.35 * SR); out += [(tone(440, 0.35) + tone(480, 0.35)) * 0.25 * env(n, 0.01), np.zeros(int(0.15 * SR))]
        return np.concatenate(out)
    if name == "doorbell":
        a = sum(tone(659 * h, 0.7) / h for h in (1, 2, 3)) * env(int(0.7 * SR), 0.003, 0.25)
        b = sum(tone(523 * h, 0.9) / h for h in (1, 2, 3)) * env(int(0.9 * SR), 0.003, 0.35)
        return np.concatenate([a[:int(0.35 * SR)], b]) * 0.35
    if name == "zap":
        d = 0.8; n = int(d * SR); f = 120 + 60 * np.sign(np.sin(np.arange(n) / SR * 2 * np.pi * 30))
        return tone(f, d, "square") * env(n, 0.01, 0.4) * 0.35
    if name == "boom":
        d = 1.6; n = int(d * SR)
        return (lp(noise(d), 400) * env(n, 0.002, 0.45) * 1.4 + tone(np.linspace(80, 30, n), d) * env(n, 0.002, 0.3)) * 0.9
    if name == "ding":
        return sum(tone(1318 * h, 0.5) / h ** 1.5 for h in (1, 2, 3)) * env(int(0.5 * SR), 0.002, 0.15) * 0.3
    if name == "register":
        a = bp(noise(0.08), 1500, 6000) * env(int(0.08 * SR), 0.001, 0.02) * 0.7
        b = sum(tone(2637 * h, 0.8) / h for h in (1, 2)) * env(int(0.8 * SR), 0.002, 0.25) * 0.3
        return np.concatenate([a, np.zeros(int(0.05 * SR)), b])
    if name == "coins":
        d = 1.5; x = np.zeros(int(d * SR))
        for k in range(16):
            s = int(rng.uniform(0, d - 0.2) * SR); f = rng.uniform(3000, 6000)
            x[s:s + int(0.15 * SR)] += tone(f, 0.15) * env(int(0.15 * SR), 0.001, 0.03) * 0.15
        return x
    if name == "busy":
        out = []
        for k in range(3): out += [tone(425, 0.18) * 0.25, np.zeros(int(0.18 * SR))]
        return np.concatenate(out)
    if name == "fanfare":
        out = []
        for f, d in ((392, 0.16), (392, 0.16), (523, 0.6)):
            n = int(d * SR); x = sum(tone(f * h, d, "saw") / h for h in (1, 2)) * env(n, 0.01) * np.linspace(1, 0.7, n)
            out += [lp(x, 3000) * 0.25, np.zeros(int(0.04 * SR))]
        return np.concatenate(out)
    if name == "error":
        return np.concatenate([tone(440, 0.18, "square") * 0.2, np.zeros(int(0.05 * SR)), tone(330, 0.35, "square") * 0.2])
    if name == "choir":
        d = 1.6; n = int(d * SR); t = np.arange(n) / SR; vib = 1 + 0.004 * np.sin(2 * np.pi * 5 * t)
        x = sum(tone(f * vib, d) for f in (523, 659, 784, 1046)) * np.sin(np.linspace(0, np.pi, n)) ** 0.7
        return x * 0.12
    if name == "cheer":
        d = 2.0; n = int(d * SR); return bp(noise(d), 300, 3000) * np.sin(np.linspace(0, np.pi, n)) * 0.25
    if name == "murmur":
        d = 2.0; n = int(d * SR); return bp(noise(d), 200, 900) * np.sin(np.linspace(0, np.pi, n)) ** 0.5 * 0.25
    if name == "creak":
        d = 0.6; n = int(d * SR); return tone(np.linspace(300, 700, n) + 40 * np.sin(np.arange(n) / SR * 2 * np.pi * 40), d, "saw") * env(n, 0.02, 0.4) * 0.08
    if name == "swish":
        return bp(noise(0.25), 1500, 6000) * np.sin(np.linspace(0, np.pi, int(0.25 * SR))) * 0.3
    if name == "horn":
        d = 0.9; n = int(d * SR); x = sum(tone(110 * h, d, "saw") / h for h in (1, 2, 3)) * env(n, 0.03) * np.linspace(1, 0.6, n)
        return lp(x, 1200) * 0.3
    if name == "scratch":
        d = 0.45; n = int(d * SR); return bp(noise(d), 800, 3000) * np.abs(np.sin(np.linspace(0, 3 * np.pi, n))) * 0.5
    if name == "lowbat":
        out = []
        for f in (880, 660):
            n = int(0.16 * SR); out += [tone(f, 0.16, "square") * env(n, 0.003) * 0.22, np.zeros(int(0.08 * SR))]
        return np.concatenate(out)
    if name == "fire":
        d = 1.6; n = int(d * SR); x = lp(noise(d), 1500) * 0.35 * np.minimum(1, np.linspace(0, 5, n)) * np.linspace(1, 0.4, n)
        for k in range(25):
            st = int(rng.uniform(0, d - 0.05) * SR); x[st:st + 200] += bp(noise(200 / SR), 2000, 6000) * 0.6
        return x
    if name == "rain":
        d = 2.2; n = int(d * SR); return bp(noise(d), 1500, 8000) * np.sin(np.linspace(0, np.pi, n)) ** 0.3 * 0.18
    if name.startswith("drill"):
        d = float(name[5:] or 1.5); n = int(d * SR); t = np.arange(n) / SR
        f = 180 + 25 * np.sin(2 * np.pi * 3 * t)
        x = tone(f, d, "saw") * 0.35 + tone(f * 2.01, d, "square") * 0.15 + bp(noise(d), 1500, 5000) * 0.12
        x *= (0.75 + 0.25 * np.sign(np.sin(2 * np.pi * 9 * t)))
        e = np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.08); return lp(x, 4500) * e * 0.6
    if name.startswith("jack"):
        d = float(name[4:] or 1.5); n = int(d * SR); x = np.zeros(n)
        for k in range(int(d * 18)):
            st = int(k / 18 * SR); seg = lp(noise(0.03), 1500) * env(int(0.03 * SR), 0.001, 0.01)
            x[st:st + len(seg)] += seg[:n - st]
        return x * 0.9
    if name == "knock":
        n = int(0.12 * SR); return (lp(noise(0.12), 900) * env(n, 0.001, 0.02) + tone(160, 0.12) * env(n, 0.001, 0.03)) * 0.9
    if name == "splash":
        d = 0.9; n = int(d * SR); return bp(noise(d), 300, 6000) * env(n, 0.005, 0.25) * 0.6
    if name == "wave":
        d = 2.2; n = int(d * SR); return lp(noise(d), 500) * np.sin(np.linspace(0, np.pi, n)) * 0.9
    if name == "coo":
        d = 0.5; n = int(d * SR); f = 380 + 60 * np.sin(np.linspace(0, 3 * np.pi, n))
        return tone(f, d) * np.sin(np.linspace(0, np.pi, n)) ** 2 * 0.3
    if name == "chug":
        d = 2.0; n = int(d * SR); x = np.zeros(n)
        for k in range(int(d * 5)):
            st = int(k / 5 * SR); seg = bp(noise(0.12), 200, 1500) * env(int(0.12 * SR), 0.005, 0.04)
            x[st:st + len(seg)] += seg[:n - st]
        return x * 0.9
    if name == "crack":
        d = 0.5; n = int(d * SR); x = np.zeros(n)
        for k in range(6):
            st = int(rng.uniform(0, 0.35) * SR); seg = bp(noise(0.02), 1500, 7000) * env(int(0.02 * SR), 0.0005, 0.005)
            x[st:st + len(seg)] += seg
        return x * 1.2
    if name == "jingle":
        d = 1.6; n = int(d * SR); x = np.zeros(n)
        for k in range(int(d * 8)):
            st = int((k / 8 + rng.uniform(0, 0.02)) * SR)
            for f in (2600, 3400, 4700):
                m = int(0.12 * SR); seg = tone(f * rng.uniform(0.97, 1.03), 0.12) * env(m, 0.001, 0.03) * 0.12
                x[st:st + m] += seg[:n - st]
            seg = bp(noise(0.05), 5000, 11000) * env(int(0.05 * SR), 0.001, 0.015) * 0.3; x[st:st + len(seg)] += seg[:n - st]
        return x * np.minimum(1, np.linspace(3, 0, n))
    raise ValueError(name)

SFX = [  # (riga, secondo relativo, nome)
    (0, 0.0, "thud"), (0, 0.100, "click"), (0, 0.475, "click"), (0, 0.850, "click"), (0, 1.225, "click"), (0, 1.600, "click"), (0, 1.975, "click"), (0, 2.350, "click"), (0, 2.725, "click"), (0, 3.100, "click"), (0, BEEP[0] if BEEP else 4.0, "boom"),
    (1, wt(1, "mangia"), "swish"), (2, wt(2, "cintura"), "zap"), (2, wt(2, "cintura") + 0.1, "swish"),
    (2, wt(2, "secondo") - 0.4, "fanfare"), (3, wt(3, "vaso") - 0.3, "swish"), (3, wt(3, "vaso") + 0.25, "thud"),
    (3, wt(3, "vede"), "error"), (4, 0.1, "whoosh"), (4, wt(4, "Cazzo") - 0.2, "boom"), (4, wt(4, "Cazzo") - 0.15, "crack"),
    (5, wt(5, "laurei"), "ding"), (20, 0.0, "boom"), (20, wt(20, "NON") - 0.1, "thud"), (20, wt(20, "NON") - 0.05, "crack"), (6, wt(6, "ragazza"), "ding"), (7, 0.0, "whoosh"), (7, wt(7, "finestra"), "crack"),
    (7, wt(7, "finestra") + 0.7, "thud"), (8, 0.0, "jingle"), (8, wt(8, "slitta") - 0.2, "whoosh"), (8, wt(8, "slitta") + 0.4, "thud"),
    (9, wt(9, "decolla"), "jingle"), (9, wt(9, "decolla"), "whoosh"), (9, wt(9, "fissa"), "scratch"),
    (10, wt(10, "biscotto"), "ding"), (10, wt(10, "vaffanculo"), "thud"), (10, wt(10, "vaffanculo") + 0.05, "whoosh"),
    (11, wt(11, "spaventano"), "error"), (11, wt(11, "Precipitate"), "fall"), (11, wt(11, "Precipitate") + 0.3, "whoosh"),
    (12, 0.0, "boom"), (12, 0.05, "thud"), (13, 0.0, "jingle"), (14, wt(14, "nonna"), "ding"), (14, wt(14, "lasagne"), "fanfare"),
    (14, wt(14, "Porca"), "boom"), (15, 0.0, "jingle"), (15, 0.0, "whoosh"), (15, 1.4, "jingle"),
    (16, wt(16, "tetto"), "crack"), (16, wt(16, "tetto"), "fall"), (16, wt(16, "Atterri") + 0.15, "boom"), (16, wt(16, "tavola"), "crack"),
    (18, wt(18, "Mangia"), "swish"), (18, wt(18, "fredda"), "thud"), (19, 0.0, "ding"), (19, 0.100, "click"), (19, 0.475, "click"), (19, 0.850, "click"), (19, 1.225, "click"), (19, 1.600, "click"), (19, 1.975, "click"), (19, 2.350, "click"), (19, 2.725, "click"), (19, 3.100, "click"), (19, 3.475, "click"), (19, 3.850, "click"), (19, 4.225, "click"),
]

_JB = [(76, 2), (76, 2), (76, 4), (76, 2), (76, 2), (76, 4), (76, 2), (79, 2), (72, 3), (74, 1), (76, 8),
       (77, 2), (77, 2), (77, 3), (77, 1), (77, 2), (76, 2), (76, 2), (76, 1), (76, 1), (76, 2), (74, 2), (74, 2), (76, 2), (74, 4), (79, 4)]
MEL = []
for _m, _l in _JB: MEL += [_m] + [0] * (_l - 1)

def music(dur):
    bpm = 120; beat = 60 / bpm; n = int(dur * SR); x = np.zeros(n + SR)
    prog = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])]
    mel_r = np.random.default_rng(4); scale = [72, 74, 76, 79, 81, 84]
    motif = [mel_r.choice(scale) if mel_r.random() > 0.25 else 0 for _ in range(16)]
    def note(m): return 440 * 2 ** ((m - 69) / 12)
    def pluck(f, d, a):
        k = int(d * SR); t = np.arange(k) / SR
        return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t / (d * 0.35)) * a
    b = 0; t = 0.0
    while t < dur:
        bass, ch = prog[(b // 4) % 4]; s = int(t * SR)
        # basso saltellante
        f = note(bass if b % 2 == 0 else bass + 12)
        seg = pluck(f, beat * 0.9, 0.5); x[s:s + len(seg)] += seg
        # accordo in levare
        so = int((t + beat / 2) * SR)
        for m in ch:
            seg = pluck(note(m), beat * 0.4, 0.12); x[so:so + len(seg)] += seg
        # melodia: ritornello di Jingle Bells (2 mezzi battiti per battito)
        for h in range(2):
            m = MEL[(b * 2 + h) % len(MEL)]
            if m:
                sm = int((t + h * beat / 2) * SR); seg = pluck(note(m), beat * 0.45, 0.17); x[sm:sm + len(seg)] += seg
                seg = pluck(note(m + 12), beat * 0.3, 0.04); x[sm:sm + len(seg)] += seg
        # charleston
        for h in range(2):
            sh = int((t + h * beat / 2) * SR); seg = bp(noise(0.04), 6000, 12000) * env(int(0.04 * SR), 0.001, 0.01) * 0.15
            x[sh:sh + len(seg)] += seg
        # cassa
        if b % 2 == 0:
            seg = tone(np.linspace(120, 45, int(0.15 * SR)), 0.15) * env(int(0.15 * SR), 0.001, 0.05) * 0.6; x[s:s + len(seg)] += seg
        b += 1; t += beat
    return x[:n]

STEMS = {}
def build_audio(path, t0=0.0, t1=None):
    dur = TOTAL / FPS
    mix = np.zeros(int(dur * SR) + SR)
    voice = np.zeros_like(mix)
    if VOICE:
        a, _ = librosa.load(VOICE, sr=SR, mono=True); voice[:len(a)] += a[:len(voice)]
    else:
        for o in tl:
            a, sr = sf.read(o["wav"]); a = a.astype(np.float32)
            if a.ndim > 1: a = a.mean(1)
            a = librosa.resample(a, orig_sr=sr, target_sr=SR)
            s = int(o["start"] * SR); voice[s:s + len(a)] += a
    voice /= np.abs(voice).max() + 1e-9
    for (bi, bt) in ((0, BEEP), (20, (TL[20]["words"][0][1], TL[20]["words"][1][2]))):  # le bestemmie: più forti del resto
        if not bt: continue
        b0 = int((TL[bi]["start"] + bt[0] - 0.03) * SR); b1 = int((TL[bi]["start"] + bt[1] + 0.12) * SR)
        g = np.ones(b1 - b0) * 1.8; r = int(0.02 * SR); g[:r] = np.linspace(1, 1.8, r); g[-r:] = np.linspace(1.8, 1, r)
        voice[b0:b1] = np.tanh(voice[b0:b1] * g * 1.5) / np.tanh(1.5)
    fx = np.zeros_like(mix)
    for (i, t, name) in SFX:
        s = int((TL[i]["start"] + t) * SR); x = sfx(name); fx[s:s + len(x)] += x[:len(fx) - s]
    m = music(dur); mus = np.zeros_like(mix); mus[:len(m)] = m
    mus /= np.abs(mus).max() + 1e-9
    # "silenzio totale": la musica si ferma alla baita e riparte col picchio
    for (i, wpre, j) in ((12, "Silenzio", 13), (17, "Tutti", 18)):
        a0 = int((TL[i]["start"] + wt(i, wpre)) * SR); a1 = int(TL[j]["start"] * SR)
        mus[a0:a1] *= np.exp(-np.arange(a1 - a0) / (0.08 * SR))
    # ducking leggero sotto la voce
    envv = np.convolve(np.abs(voice), np.ones(2205) / 2205, mode="same")
    duck = 1 - 0.45 * np.clip(envv / (envv.max() * 0.25 + 1e-9), 0, 1)
    wm = np.zeros(len(voice)); wg = np.ones(len(voice))  # voce sempre davanti: parole livellate, sottofondo giù parola per parola
    ref = np.median([np.sqrt((voice[int((q['start']+x)*SR):int((q['start']+y)*SR)]**2).mean()) for q in tl for _, x, y in q['words']])
    for q in tl:
        for _, x, y in q['words']:
            a0, b0_ = int((q['start']+x)*SR), int((q['start']+y)*SR)
            wm[max(0, a0-2000):b0_+2000] = 1; wg[a0:b0_] = np.clip(ref/(np.sqrt((voice[a0:b0_]**2).mean())+1e-9), 1, 2.6)
    ker = np.ones(1764)/1764; wm = np.convolve(wm, ker, 'same'); wg = np.convolve(wg, ker, 'same')
    vv = np.tanh(voice * wg * 1.6) / np.tanh(1.6); pres = np.maximum(wm, np.clip(envv / (envv.max() * 0.12 + 1e-9), 0, 1)); mix = vv * 1.0 + mus * 0.13 * (1 - 0.6 * pres) + fx * 0.6 * (1 - 0.8 * pres); STEMS.update(v=vv, b=mix - vv)
    mix = mix[:int(dur * SR)]
    try:
        import pyloudnorm as pyln
        meter = pyln.Meter(SR); l = meter.integrated_loudness(mix); mix = pyln.normalize.loudness(mix, l, -14.0)
    except Exception as e:
        print("loudnorm:", e)
    mix = np.tanh(mix * 1.1) / np.tanh(1.1) * 0.97  # limitatore morbido
    s0 = int(t0 * SR); s1 = int(t1 * SR) if t1 else len(mix)
    sf.write(path, mix[s0:s1], SR)

# ------------------------------------------------------------- video
_NOLD = {}
def frame_for(o, k):
    i = o["i"]; d = f"{BASE}/frames/L{i:02d}"
    if i not in _NOLD: _NOLD[i] = len([f for f in os.listdir(d) if f.endswith(".png")]) if os.path.isdir(d) else 1
    n_old, N = _NOLD[i], o["N"]
    u = k / max(1, N - 1)
    if i in ANCH:  # rimappatura a tratti: l'evento del render cade sulla parola giusta
        fa = ANCH[i][0]; ua = min(0.95, max(0.05, EVT[i] * FPS / max(1, N - 1)))
        fo = fa * u / ua if u < ua else fa + (1 - fa) * (u - ua) / (1 - ua)
    else:
        fo = u
    p = f"{d}/f{int(round(fo * (n_old - 1))) + 1:04d}.png"
    if not os.path.exists(p):
        alt = f"{BASE}/stills/L{o['i']:02d}_024.png"
        p = alt if os.path.exists(alt) else None
    if p is None: return Image.new("RGB", (W, H), "#333")
    return Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)

def overlay(img, o, k):
    t = k / FPS
    img = img.convert("RGBA")
    # onomatopea
    _on = [(EVT.get(i, 0.0) if t0 is None else t0, txt, col) for (i, t0, txt, col) in ONO if i == o["i"]]
    _on = [x for x in _on if t >= x[0]][-1:]  # una sola onomatopea alla volta: l'ultima partita
    for (t0, txt, col) in _on:
        i = o["i"]
        if True:
            age = (t - t0) * FPS
            sc = pop(age); rot = 3 * math.sin(age / 3) * max(0, 1 - age / 30) + (-2 if i % 2 else 2)
            draw_text(img, txt, W / 2, 205, 150, col, stroke=11, scale=sc, rot=rot)
    # sottotitoli
    cs = chunks(o)
    cur = None
    for j, (ct, txt) in enumerate(cs):
        if t >= ct - 0.04: cur = (j, ct, txt)
    if cur and t <= o["dur"] + 0.1:
        j, ct, txt = cur
        age = (t - ct) * FPS
        draw_text(img, txt.upper(), W / 2, H * 0.70, 112, YEL, stroke=11, scale=pop(age))
    return img.convert("RGB")

def main():
    rows = [o for o in tl if (ONLY is None or o["i"] in ONLY)]
    a_path = OUT.replace(".mp4", ".wav")
    if ONLY is None:
        build_audio(a_path)
    else:
        build_audio(a_path, rows[0]["start"], rows[-1]["end"])
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", a_path, "-c:v", "libx264", "-crf", "23", "-preset", "veryfast", "-maxrate", "3M", "-bufsize", "6M",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for o in rows:
        for k in range(o["N"]):
            img = overlay(frame_for(o, k), o, k)
            p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait()
    print("ok", OUT)

if __name__ == "__main__":
    main()
