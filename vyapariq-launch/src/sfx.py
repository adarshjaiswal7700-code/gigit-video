import json, urllib.request, concurrent.futures as cf
S = {
 "bassdrop": ("Deep cinematic bass drop impact, sub boom, trailer hit", 2.0),
 "shutter": ("Single crisp DSLR camera shutter click", 0.6),
 "whoosh": ("Fast airy swipe whoosh transition", 0.8),
 "trash": ("Papers crumpling and flying into a trash bin, quick digital swoosh", 1.2),
 "lock": ("Crisp futuristic metallic lock click snap, magnetic connect", 0.8),
 "swell": ("Rising electric synth swell, energy charging up, sci-fi power on", 2.5),
 "chime": ("Gentle bright morning notification chime, two soft bell notes", 1.2),
 "pop": ("Short soft UI bubble pop notification", 0.5),
 "ding": ("Satisfying success ding, payment received confirmation sound", 1.0),
 "beep": ("Short digital microphone activation beep", 0.5),
 "tick": ("Quick soft digital counter ticking sound", 1.0),
 "logo": ("Clean modern tech brand sonic logo, three ascending shimmering notes with reverb tail", 3.0),
}
def gen(k):
    t, d = S[k]
    body = {"text": t, "duration_seconds": d, "prompt_influence": 0.6}
    req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192", data=json.dumps(body).encode(),
        headers={"Content-Type":"application/json","xi-api-key":"x"})
    try:
        open(f"audio/sfx/{k}.mp3","wb").write(urllib.request.urlopen(req, timeout=300).read()); return k+" ok"
    except urllib.error.HTTPError as e: return f"{k} {e.code} {e.read()[:200]}"
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(gen, S): print(r)
