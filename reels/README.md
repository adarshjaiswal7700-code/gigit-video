# Reels pipeline (Adarsh voice, dark money-motivation theme)

Script → ElevenLabs voice (Adarsh – Hindi & English, professional clone) → word-timed
captions → dark 1080×1920 reel.

## Make a reel

1. Copy `scripts/001-paisa-control.json` to `scripts/NNN-<name>.json` and edit:
   - `tts`: what the voice says (Hindi in Devanagari, English words in English letters, which gives the best pronunciation)
   - `cap`: the on-screen Hinglish caption. **It must have the same number of words as `tts`.**
   - `hl`: caption words shown in gold
   - `pause`: optional silence after the line, in seconds (default 0.35)
   - optional: `handle` (e.g. `"@yourhandle"`), `tag`, `music_volume`
2. Generate the voice:
   ```bash
   python3 make_voice.py scripts/NNN-<name>.json
   ```
3. Optional: put a background track at `build/<id>/music.mp3` (ElevenLabs `/v1/music`).
4. Render:
   ```bash
   python3 make_video.py scripts/NNN-<name>.json
   ```
   Output: `build/<id>/<id>.mp4`

The ElevenLabs key is injected by the cloud environment's proxy, so no key is needed in code.
`build/` is not committed.

## 16:9 explainer style (white background, person cut-out, cards)

`make_explainer.py` makes a landscape 1920×1080 video: white background with a slow marquee,
the person cut-out (`assets/person-cutout.png`) rising in from the bottom, animated cards on the
right, CAPS captions (max 2 words, black + red) and the logo at the end.
It reuses the voice/music/word timings of another build (`audio_from` in the spec):

```bash
python3 make_explainer.py scripts/003-discipline-16x9.json
```

The cards are written for the discipline script; a new script needs new card scenes.

## Spec-driven reels (reel_auto.py), reels 010+

`reel_auto.py` renders the 008/009 look (white theme, person cut-out, cards, warm voice, music bed,
full music on the black AJEX card) from the spec alone, so a new reel needs no new Python.
The spec has 6 `lines` and 5 `cards`: line 0 is a `versus` card, lines 1-2 take any card type
(`versus`, `meter`, `dots`, `chart`, `checklist`), line 3 is the face close-up with a struck word
and a red pill, lines 4-5 share the final curve card with chips. Field reference: top of `reel_auto.py`;
examples: `scripts/010-*.json` to `scripts/015-*.json`.

```bash
python3 make_voice.py scripts/0NN-<name>.json
python3 reel_auto.py scripts/0NN-<name>.json
```

Debug single frames: `ONLY_T=3.2,7.5 python3 reel_auto.py scripts/0NN-<name>.json` writes PNGs to `build/<id>/`.
Tip: write "loss" as लॉस in `tts` (the voice clips the English word mid-sentence).

### Premium mode (reels 016+)

Add `"premium": true` (and optionally `"badge"`, `"end_line"`) to a spec for: 60 fps, karaoke captions
(the spoken word lights up), a series badge top-left, a red progress bar, a slow push-in, film grain and
vignette, a "follow" line under the end logo, and the music bed ducking under the voice.

### Voice check

Every render now ends with `check_voice.py`: the finished video is transcribed (ElevenLabs speech-to-text)
and compared with the script, every spoken word must be audible in both channels, and the audio must be
stereo. The render exits with code 2 if the check fails. Run it alone with
`python3 check_voice.py scripts/0NN-<name>.json`. Set `SKIP_VOICE_CHECK=1` to skip it.
Audio is written as stereo because some phones and apps play a mono AAC track badly.
