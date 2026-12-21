"""Timeline dalla voce ElevenLabs (un unico file con i tempi di ogni carattere)."""
import json
FPS = 24; LEAD = 0.06; TAIL = 0.8
d = json.load(open('/home/claude/voce_el/liam_align.json'))
al = d['alignment']; S = al['character_start_times_seconds']; E = al['character_end_times_seconds']
spans, texts, full = d['spans'], d['texts'], d['full']
sub = json.load(open('/home/claude/voce_wifi/lines.json'))
cuts = [0.0] + [max(0.0, S[a] - LEAD) for (a, b) in spans[1:]] + [E[spans[-1][1] - 1] + TAIL]
out = []
for i, ((a, b), t) in enumerate(zip(spans, texts)):
    c0, c1 = cuts[i], cuts[i + 1]
    words = []; k = a
    for w in t.split(' '):
        ws, we = k, k + len(w) - 1
        words.append((w, round(S[ws] - c0, 3), round(E[we] - c0, 3))); k += len(w) + 1
    out.append({'i': i, 'start': round(c0, 3), 'end': round(c1, 3), 'dur': round(E[b - 1] - c0, 3),
                'text': sub[str(i)]['text'], 'words': words})
for o in out:
    o['f0'] = round(o['start'] * FPS); o['f1'] = round(o['end'] * FPS); o['N'] = o['f1'] - o['f0']
json.dump({'voice': '/home/claude/voce_el/liam_full.mp3', 'shots': out}, open('timeline.json', 'w'), indent=1, ensure_ascii=False)
print('durata', round(cuts[-1], 2), 'frame', out[-1]['f1'])
