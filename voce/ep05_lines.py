import json, time, torch, soundfile as sf, numpy as np, sys
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
torch.set_num_threads(2)
LINES = [
    (1, "G", "C'è un solo modo. Far rispondere qualcun altro."),
    (2, "G", "Alle tre e diciassette, scrivi a un numero a caso."),
    (2, "G", "Se risponde, prende il tuo posto."),
    (3, "N", "Marco guardò il telefono. Bastava un messaggio."),
    (4, "R", "Non posso farlo a qualcun altro."),
    (5, "G", "Io l'ho fatto. Una volta sola."),
    (6, "N", "Quarantuno notti fa, il primo messaggio era suo."),
    (7, "R", "Allora finisce con me."),
    (8, "N", "Marco spense il telefono."),
    (9, "N", "Solo buio e silenzio."),
    (9, "N", "Per un attimo, sembrò la scelta giusta."),
    (10, "N", "Poi lo schermo si riaccese da solo."),
    (10, "N", "Erano le tre e diciassette."),
    (11, "N", "Stava scrivendo a un contatto salvato come Tu."),
    (12, "N", "Sei sveglio?"),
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
                   exaggeration={"N":0.5,"R":0.65,"G":0.55}[who], cfg_weight={"N":0.5,"R":0.4,"G":0.45}[who], temperature=0.7)
    a = w.squeeze(0).numpy()
    # trim silence at ends
    env = np.abs(a); thr = env.max() * 0.03
    nz = np.where(env > thr)[0]
    a = a[max(0, nz[0] - 1200): min(len(a), nz[-1] + 3600)]
    sf.write(f"l{i:02d}.wav", a, m.sr)
    info[str(i)] = {"scene": sc, "who": who, "text": txt, "dur": len(a) / m.sr, "chars": len(txt)}
    json.dump(info, open("lines.json", "w"), indent=1, ensure_ascii=False)
    print(i, round(len(a) / m.sr, 2), round(len(txt) / (len(a) / m.sr), 1), flush=True)
