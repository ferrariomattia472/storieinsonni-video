import json, time, torch, soundfile as sf, numpy as np, sys
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
torch.set_num_threads(2)
LINES = [
    (1, "N", "Marco aprì gli occhi. Intorno a lui, solo buio."),
    (1, "N", "Sopra la sua faccia c'era la rete del materasso."),
    (2, "R", "Sono... sotto il letto?"),
    (3, "N", "Al mattino, l'altro Marco si alzò."),
    (4, "N", "Si guardò allo specchio e sorrise."),
    (4, "N", "Un sorriso un po' troppo largo."),
    (5, "N", "Poi salutò la mamma e andò a scuola."),
    (5, "N", "Nessuno si accorse di niente."),
    (6, "N", "Marco provò a strisciare fuori."),
    (6, "N", "Ma al bordo del letto c'era come un vetro."),
    (7, "R", "Fatemi uscire!"),
    (8, "N", "Alle tre e diciassette, il telefono si illuminò."),
    (9, "N", "Un messaggio dal suo stesso numero."),
    (10, "N", "Poi, nel buio, una mano gli toccò la spalla."),
    (11, "N", "Qualcun altro era lì sotto da molto più tempo."),
]
only = [int(a) for a in sys.argv[1:]] if len(sys.argv) > 1 else range(len(LINES))
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
info = {}
try: info = json.load(open("lines.json"))
except Exception: pass
for i in only:
    sc, who, txt = LINES[i]
    import os; torch.manual_seed(int(os.environ.get('SEED','7')) + i)
    w = m.generate(txt, language_id="it", audio_prompt_path="ref.wav",
                   exaggeration=0.5 if who == "N" else 0.65, cfg_weight=0.5 if who == "N" else 0.4, temperature=0.7)
    a = w.squeeze(0).numpy()
    # trim silence at ends
    env = np.abs(a); thr = env.max() * 0.03
    nz = np.where(env > thr)[0]
    a = a[max(0, nz[0] - 1200): min(len(a), nz[-1] + 3600)]
    sf.write(f"l{i:02d}.wav", a, m.sr)
    info[str(i)] = {"scene": sc, "who": who, "text": txt, "dur": len(a) / m.sr, "chars": len(txt)}
    json.dump(info, open("lines.json", "w"), indent=1, ensure_ascii=False)
    print(i, round(len(a) / m.sr, 2), round(len(txt) / (len(a) / m.sr), 1), flush=True)
