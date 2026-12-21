"""Timeline dalla voce ElevenLabs (un unico file con i tempi di ogni carattere)."""
import json
FPS = 24; LEAD = 0.06; TAIL = 0.8
d = json.load(open('/home/claude/voce_el/liam_align.json'))
al = d['alignment']; S = list(al['character_start_times_seconds']); E = list(al['character_end_times_seconds'])
# accorcia le pause tra le battute oltre MAXGAP: taglia l'audio e sposta i tempi
import librosa, soundfile as sf, numpy as np
MAXGAP = 0.4; SRV = 44100
aud, _ = librosa.load('/home/claude/voce_el/liam_full.mp3', sr=SRV, mono=True)
cuts_audio = []
for (a0, b0), (a1, b1) in zip(d['spans'][:-1], d['spans'][1:]):
    g0, g1 = E[b0 - 1], S[a1]
    if g1 - g0 > MAXGAP:
        rm = (g1 - g0) - MAXGAP; mid = (g0 + g1) / 2
        cuts_audio.append((mid - rm / 2, mid + rm / 2))
def shift(t):
    return t - sum(min(max(0, t - c0), c1 - c0) for c0, c1 in cuts_audio)
keep = np.ones(len(aud), bool)
for c0, c1 in cuts_audio: keep[int(c0 * SRV):int(c1 * SRV)] = False
sf.write('/home/claude/voce_el/liam_tight.wav', aud[keep], SRV)
S = [shift(x) for x in S]; E = [shift(x) for x in E]
spans, texts, full = d['spans'], d['texts'], d['full']
script = json.load(open('/home/claude/wifi/script.json'))
cuts = [0.0] + [max(0.0, S[a] - LEAD) for (a, b) in spans[1:]] + [E[spans[-1][1] - 1] + TAIL]
out = []
for i, ((a, b), t) in enumerate(zip(spans, texts)):
    c0, c1 = cuts[i], cuts[i + 1]
    words = []; k = a
    for w in t.split(' '):
        ws, we = k, k + len(w) - 1
        words.append((w, round(S[ws] - c0, 3), round(E[we] - c0, 3))); k += len(w) + 1
    out.append({'i': script[i]['id'], 'start': round(c0, 3), 'end': round(c1, 3), 'dur': round(E[b - 1] - c0, 3),
                'text': script[i]['text'], 'words': words})
for o in out:
    o['f0'] = round(o['start'] * FPS); o['f1'] = round(o['end'] * FPS); o['N'] = o['f1'] - o['f0']
json.dump({'voice': '/home/claude/voce_el/liam_tight.wav', 'shots': out}, open('timeline.json', 'w'), indent=1, ensure_ascii=False)
print('durata', round(cuts[-1], 2), 'frame', out[-1]['f1'])
