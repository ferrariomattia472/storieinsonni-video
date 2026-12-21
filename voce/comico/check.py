import json, sys
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
info = json.load(open("lines.json"))
idx = [int(a) for a in sys.argv[1:]] or range(len(info))
for i in idx:
    import soundfile as sf, librosa
    a, sr = sf.read(f"l{i:02d}.wav"); a = librosa.resample(a.astype("float32"), orig_sr=sr, target_sr=16000)
    segs, _ = m.transcribe(a, language="it", beam_size=3, word_timestamps=True)
    words = [w for s in segs for w in s.words]
    txt = "".join(w.word for w in words).strip()
    gaps = [round(words[k+1].start - words[k].end, 2) for k in range(len(words)-1)]
    mg = max(gaps) if gaps else 0
    info[str(i)]["words"] = [(w.word.strip(), round(w.start, 2), round(w.end, 2)) for w in words]
    print(f"{i:2d} {info[str(i)]['dur']:.2f}s maxgap={mg:.2f} | {info[str(i)]['tts']}  ->  {txt}", flush=True)
json.dump(info, open("lines.json", "w"), indent=1, ensure_ascii=False)
