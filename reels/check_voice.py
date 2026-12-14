#!/usr/bin/env python3
"""Check that the finished reel really carries the whole voiceover: transcribe its audio with
ElevenLabs speech-to-text and compare with the script, and make sure every second of speech is audible.

Usage: python3 check_voice.py scripts/0NN-<name>.json [video.mp4]
"""
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))


def _norm(s):
    s = s.lower().replace("ॉ", "ो").replace("़", "")
    return re.sub(r"[^\w\s]", " ", s).split()


def check(spec, video, min_ratio=0.86):
    want = " ".join(re.sub(r"\[\w+\]", "", l["tts"]) for l in spec["lines"])
    with tempfile.TemporaryDirectory() as td:
        mp3 = os.path.join(td, "a.mp3")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vn", "-ac", "1", "-ar", "16000", mp3], check=True)
        r = subprocess.run(["curl", "-s", "https://api.elevenlabs.io/v1/speech-to-text", "-H", "xi-api-key: proxy",
                            "-F", "model_id=scribe_v1", "-F", f"file=@{mp3}"], capture_output=True, text=True)
    text = json.loads(r.stdout).get("text", "")
    text_wo_tags = re.sub(r"\[[^\]]*\]", "", text)
    ratio = difflib.SequenceMatcher(None, _norm(want), _norm(text_wo_tags)).ratio()
    # every spoken word span must be audible in both channels of the final file
    words = json.load(open(os.path.join(ROOT, "build", spec["audio_from"], "words.json")))["words"]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-f", "f32le", "-ar", "16000", "pipe:1"],
                         capture_output=True, check=True).stdout
    ch = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels",
                             "-of", "csv=p=0", video], capture_output=True, text=True).stdout.strip() or 1)
    y = np.frombuffer(raw, np.float32).reshape(-1, ch)
    quiet = []
    for w in words:
        seg = y[int(w["start"] * 16000):int(w["end"] * 16000)]
        if len(seg) and np.min(20 * np.log10(np.sqrt((seg ** 2).mean(axis=0)) + 1e-9)) < -40:
            quiet.append(w["word"])
    if quiet:
        text += f"  [quiet words: {quiet}]"
    return ratio >= min_ratio and not quiet and ch == 2, ratio, text


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    video = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "build", spec["id"], f"{spec['id']}.mp4")
    ok, ratio, text = check(spec, video)
    print(f"{'OK' if ok else 'FAILED'} ({ratio:.2f}) {text}")
    sys.exit(0 if ok else 1)
