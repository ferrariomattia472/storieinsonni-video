import json
info = json.load(open('/home/claude/voce_wifi/lines.json'))
FPS = 24
GAP = {2: 0.25, 4: 0.3, 8: 0.2, 14: 0.35, 20: 0.3, 24: 0.3, 27: 0.7}
t = 0.0; out = []
for i in range(len(info)):
    d = info[str(i)]['dur']; g = GAP.get(i, 0.12)
    out.append({'i': i, 'start': round(t, 3), 'dur': d, 'end': round(t + d + g, 3), 'text': info[str(i)]['text'],
                'words': info[str(i)].get('words', []), 'wav': f'/home/claude/voce_wifi/l{i:02d}.wav'})
    t += d + g
for o in out:
    o['f0'] = round(o['start'] * FPS); o['f1'] = round(o['end'] * FPS); o['N'] = o['f1'] - o['f0']
json.dump(out, open('timeline.json', 'w'), indent=1, ensure_ascii=False)
print('durata', round(t, 2), 's  frame', out[-1]['f1'])
