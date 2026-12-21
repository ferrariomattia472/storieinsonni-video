import json, time, torch, soundfile as sf, numpy as np, sys, os
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
torch.set_num_threads(3)
# (scena, sottotitolo, testo per la voce)
LINES = [
    (1, "Il Wi-Fi non va.", "Il uai fai non va."),
    (2, "Spegni e riaccendi il router.", "Spegni e riaccendi il ruter."),
    (3, "Niente.", "Niente."),
    (4, "Lo prendi a calci.", "Lo prendi a calci."),
    (5, "Niente. Porco dio!", "Niente. Porco dio!"),
    (6, "Chiami il tecnico.", "Chiami il tecnico."),
    (7, "Arriva dopo tre settimane.", "Arriva dopo tre settimane."),
    (8, "Guarda il router e ti chiede:", "Guarda il ruter e ti chiede:"),
    (9, "«Ha provato a spegnere e riaccendere?»", "Ha provato a spegnere e riaccendere?"),
    (10, "Prendi a calci anche lui.", "Prendi a calci anche lui."),
    (11, "Arrivano gli scienziati.", "Arrivano gli scienziati."),
    (12, "Il segnale si è perso nello spazio.", "Il segnale si è perso nello spazio."),
    (13, "Mandano un satellite a riprenderlo.", "Mandano un satellite a riprenderlo."),
    (14, "Il satellite ti cade sul condominio.", "Il satellite ti cade sul condominio."),
    (15, "Cazzo.", "Cazzo."),
    (16, "Però adesso hai cinque tacche.", "Però adesso hai cinque tacche."),
    (17, "Tutto il quartiere viene a scroccare.", "Tutto il quartiere viene a scroccare."),
    (18, "Password: un euro al minuto.", "Password: un euro al minuto."),
    (19, "Diventi l'uomo più ricco d'Italia.", "Diventi l'uomo più ricco d'Italia."),
    (20, "Ti chiama il presidente: «Mi dai la password?»", "Ti chiama il presidente. Mi dai la password?"),
    (21, "Gli rispondi: «Spegni e riaccendi.»", "Gli rispondi: spegni e riaccendi."),
    (22, "Ti dichiarano guerra.", "Ti dichiarano guerra."),
    (23, "Ma i carri armati vanno col Wi-Fi.", "Ma i carri armati vanno col uai fai."),
    (24, "E il Wi-Fi ce l'hai solo tu.", "E il uai fai, ce l'hai solo tu."),
    (25, "Vinci la guerra. Diventi re.", "Vinci la guerra. Diventi re."),
    (26, "Trent'anni dopo, sul trono,", "Trent'anni dopo, sul trono,"),
    (27, "prendi il telefono.", "prendi il telefono."),
    (28, "Il Wi-Fi non va.", "Il uai fai non va."),
]
only = [int(a) for a in sys.argv[1:]] if len(sys.argv) > 1 else range(len(LINES))
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
info = {}
try: info = json.load(open("lines.json"))
except Exception: pass
for i in only:
    sc, sub, txt = LINES[i]
    torch.manual_seed(int(os.environ.get('SEED', '7')) + i)
    w = m.generate(txt, language_id="it", audio_prompt_path="ref.wav",
                   exaggeration=float(os.environ.get('EXA', '0.7')), cfg_weight=0.35, temperature=0.75)
    a = w.squeeze(0).numpy()
    env = np.abs(a); thr = env.max() * 0.03
    nz = np.where(env > thr)[0]
    a = a[max(0, nz[0] - 800): min(len(a), nz[-1] + 2400)]
    sf.write(f"l{i:02d}.wav", a, m.sr)
    info[str(i)] = {"scene": sc, "text": sub, "tts": txt, "dur": len(a) / m.sr, "chars": len(sub)}
    json.dump(info, open("lines.json", "w"), indent=1, ensure_ascii=False)
    print(i, round(len(a) / m.sr, 2), round(len(sub) / (len(a) / m.sr), 1), txt, flush=True)
