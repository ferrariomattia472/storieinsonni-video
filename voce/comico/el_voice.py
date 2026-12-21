import requests, base64, json, sys
sys.path.insert(0, '/home/claude/wifi')
info = json.load(open('/home/claude/voce_wifi/lines.json'))
texts = [info[str(i)]['text'].replace('«', '').replace('»', '') for i in range(len(info))]
full = ''; spans = []
for t in texts:
    if full: full += ' '
    spans.append((len(full), len(full) + len(t))); full += t
H = {"xi-api-key": "proxy-injected", "Content-Type": "application/json"}
r = requests.post("https://api.elevenlabs.io/v1/text-to-speech/TX3LPaxmHKxFdv7VOQHJ/with-timestamps?output_format=mp3_44100_128", headers=H,
    json={"text": full, "model_id": "eleven_multilingual_v2", "language_code": "it",
          "voice_settings": {"stability": 0.3, "similarity_boost": 0.8, "style": 0.6, "use_speaker_boost": True, "speed": 1.12}})
r.raise_for_status(); d = r.json()
open('liam_full.mp3', 'wb').write(base64.b64decode(d['audio_base64']))
al = d['alignment']
assert ''.join(al['characters']) == full, "testo allineato diverso"
json.dump({'full': full, 'spans': spans, 'texts': texts, 'alignment': al}, open('liam_align.json', 'w'), ensure_ascii=False)
print('ok', round(al['character_end_times_seconds'][-1], 2), 's', len(full), 'caratteri')
