import json, base64, sys, urllib.request, os
voice, model = sys.argv[1], sys.argv[2]
ids = sys.argv[3:] or None
segs = json.load(open('src/vo.json'))
for s in segs:
    if ids and s['id'] not in ids: continue
    body = {"text": s['text'], "model_id": model, "language_code": "hi",
            "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True, "speed": 1.15}}
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_192",
        data=json.dumps(body).encode(), headers={"Content-Type":"application/json","xi-api-key":"x"})
    try:
        d = json.load(urllib.request.urlopen(req))
    except urllib.error.HTTPError as e:
        print(s['id'], e.code, e.read()[:400]); continue
    open(f"audio/v2/{s['id']}.mp3","wb").write(base64.b64decode(d['audio_base64']))
    json.dump(d.get('alignment'), open(f"audio/v2/{s['id']}.align.json","w"), ensure_ascii=False)
    print(s['id'], 'ok')
