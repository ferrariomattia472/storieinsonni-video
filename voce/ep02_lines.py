import json, time, torch, soundfile as sf, numpy as np, sys
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
torch.set_num_threads(2)
LINES = [
    (1, "N", "Sotto il letto, due occhi lo fissavano nel buio."),
    (2, "N", "Marco non riusciva a muoversi. Neanche a respirare."),
    (3, "N", "Il telefono vibrò di nuovo."),
    (4, "N", "Le dita gli tremavano."),
    (4, "R", "Cosa vuoi da me?"),
    (5, "N", "La risposta arrivò subito."),
    (6, "N", "Marco saltò giù dal letto e accese la luce."),
    (7, "N", "Sotto il letto non c'era nessuno."),
    (7, "N", "Tirò un sospiro di sollievo."),
    (8, "N", "Poi si voltò verso il letto."),
    (8, "N", "Sotto le coperte, qualcuno stava dormendo."),
    (9, "R", "Ma... quello sono io."),
    (10, "N", "Il telefono si illuminò un'ultima volta."),
    (11, "N", "Poi la luce si spense."),
]
only = [int(a) for a in sys.argv[1:]] if len(sys.argv) > 1 else range(len(LINES))
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
info = {}
try: info = json.load(open("lines.json"))
except Exception: pass
for i in only:
    sc, who, txt = LINES[i]
    torch.manual_seed(7 + i)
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
