import json, urllib.request
plan = {
 "positive_global_styles": ["modern Indian tech commercial", "cinematic electronic", "punchy drums", "subtle tabla and sitar textures", "instrumental"],
 "negative_global_styles": ["vocals", "singing", "lyrics", "lo-fi"],
 "sections": [
  {"section_name":"Night tension","positive_local_styles":["dark ambient pad","deep sub bass hits","ticking clock pulse","sparse, mysterious"],"negative_local_styles":["drums","upbeat"],"duration_ms":8200,"lines":[]},
  {"section_name":"Restless reports","positive_local_styles":["fast rhythmic electronic beat","tight hi-hats","driving staccato synth","slightly frustrated energy"],"negative_local_styles":["melodic lead"],"duration_ms":9000,"lines":[]},
  {"section_name":"AI reveal","positive_local_styles":["big electric synth swell","bright arpeggio","futuristic","confident build with tabla groove"],"negative_local_styles":["dark"],"duration_ms":14100,"lines":[]},
  {"section_name":"Morning chai","positive_local_styles":["warm, optimistic","light plucked sitar melody over soft beat","sunrise feel"],"negative_local_styles":["heavy bass"],"duration_ms":11000,"lines":[]},
  {"section_name":"Confident action","positive_local_styles":["upbeat confident groove","punchy kick","bouncy bass","modern pop electronic"],"negative_local_styles":["slow"],"duration_ms":10900,"lines":[]},
  {"section_name":"Triumph","positive_local_styles":["inspiring triumphant peak","full drums","soaring synth lead","celebratory"],"negative_local_styles":["quiet"],"duration_ms":9700,"lines":[]},
  {"section_name":"Sign-off","positive_local_styles":["clean resolving outro","memorable three-note sonic logo","final reverb tail"],"negative_local_styles":["abrupt cut"],"duration_ms":10100,"lines":[]}
 ]}
body = {"composition_plan": plan, "model_id": "music_v1"}
req = urllib.request.Request("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192", data=json.dumps(body).encode(),
    headers={"Content-Type":"application/json","xi-api-key":"x"})
try:
    r = urllib.request.urlopen(req, timeout=600); open("audio/music.mp3","wb").write(r.read()); print("ok")
except urllib.error.HTTPError as e:
    print(e.code, e.read()[:600])
