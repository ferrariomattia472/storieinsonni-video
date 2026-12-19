import json, time, torch, soundfile as sf, numpy as np, sys
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
torch.set_num_threads(2)
LINES = [
    (1, "N", "Marco si voltò piano, trattenendo il fiato."),
    (2, "N", "Nel buio c'era una ragazza, pallida come la luna."),
    (3, "R", "Chi sei?"),
    (4, "N", "Si chiamava Giulia. Era lì sotto dal duemilanove."),
    (5, "N", "Da quando quella camera era ancora sua."),
    (6, "G", "La cosa ruba il posto a chi risponde alle tre e diciassette."),
    (6, "G", "E chi viene sostituito finisce qui sotto."),
    (7, "G", "Prima di me, ce n'erano stati altri."),
    (8, "N", "Marco illuminò le doghe con il telefono."),
    (8, "N", "Decine di nomi incisi nel legno, con le date."),
    (9, "N", "L'ultimo nome era il suo. Con la data di stanotte."),
    (10, "R", "Quello... sono io."),
    (11, "N", "Sotto, c'era uno spazio vuoto. Per il prossimo."),
    (12, "N", "Giulia gli sussurrò all'orecchio:"),
    (12, "G", "C'è un modo per uscire. Ma non ti piacerà."),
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
