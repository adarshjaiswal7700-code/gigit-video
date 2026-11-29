#!/usr/bin/env python3
"""Reel 006 'Kahani khatam nahi hui' - 16:9, white/black/red, person cut-out, music with the drop on the logo.

Audio design follows the reference: soft music bed under a clear voice, a few cinematic hits / camera
flashes on the cuts, the music break under the last line and the drop exactly on the black AJEX card.
Usage: python3 reel_006_kahani.py scripts/006-kahani-16x9.json
"""
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

from make_explainer import (FPS, GRAY, H, INK, LIGHT, MUTED, PUNCT, RED, ROOT, W, WHITE, caption_sprite,
                            card_base, chunk_words, circle_sprite, clamp01, ease_back, ease_in, ease_in_out,
                            ease_out, font, make_bg, marquee_strip, place_card, put_text, stamp, with_alpha)

TRACK = (238, 239, 242)
ASR = 48000


def lufs(x):
    """Integrated loudness (EBU R128) of a mono float array."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(ASR), "-ac", "1", "-i", "pipe:0",
                        "-af", "ebur128", "-f", "null", "-"], input=x.astype(np.float32).tobytes(),
                       capture_output=True)
    txt = r.stderr.decode()
    return float(txt[txt.rindex("I:"):].split()[1])


def load_audio(path, offset=0.0, duration=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{offset:.3f}", "-i", path]
    if duration:
        cmd += ["-t", f"{duration:.3f}"]
    cmd += ["-f", "f32le", "-ac", "1", "-ar", str(ASR), "pipe:1"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).copy()


def dashed_rect(d, box, k, color, width=5, dash=22, gap=14):
    """Draw a dashed rectangle progressively (k = 0..1 of the perimeter)."""
    x0, y0, x1, y1 = box
    edges = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    total = 2 * (x1 - x0) + 2 * (y1 - y0)
    left = total * clamp01(k)
    for (ax, ay), (bx, by) in edges:
        ln = math.dist((ax, ay), (bx, by))
        s = 0.0
        while s < ln and left > 0:
            e = min(ln, s + dash, s + left)
            f0, f1 = s / ln, e / ln
            d.line([(ax + (bx - ax) * f0, ay + (by - ay) * f0), (ax + (bx - ax) * f1, ay + (by - ay) * f1)],
                   fill=color + (255,), width=width)
            left -= (e - s) + gap
            s += dash + gap
        if left <= 0:
            break


def main(spec_path):
    spec = json.load(open(spec_path))
    adir = os.path.join(ROOT, "build", spec["audio_from"])
    bdir = os.path.join(ROOT, "build", spec["id"])
    os.makedirs(bdir, exist_ok=True)
    words = json.load(open(os.path.join(adir, "words.json")))["words"]
    nlines = max(w["line"] for w in words) + 1
    L = []
    for i in range(nlines):
        ws = [w for w in words if w["line"] == i]
        L.append({"start": ws[0]["start"], "end": ws[-1]["end"], "words": ws})
    for i in range(nlines):
        L[i]["next"] = L[i + 1]["start"] if i + 1 < nlines else L[i]["end"] + 0.35

    def trig(i, name, n=1):
        k = 0
        for w in L[i]["words"]:
            if w["word"].strip(PUNCT).lower() == name.lower():
                k += 1
                if k == n:
                    return w["start"]
        raise KeyError(f"{name}#{n} not in line {i}")

    logo_in = words[-1]["end"] + 0.35
    dur = logo_in + 3.2
    nframes = int(math.ceil(dur * FPS))

    # ---------------- assets
    bg = make_bg()
    person = Image.open(os.path.join(ROOT, spec["person"])).convert("RGBA")
    ph = 1000
    person = person.resize((round(person.width * ph / person.height), ph), Image.LANCZOS)
    pw = person.width
    face = (0.47, 0.11)
    logo = Image.open(os.path.join(ROOT, spec["logo"])).convert("RGBA")
    logo = logo.resize((640, round(logo.height * 640 / logo.width)), Image.LANCZOS)
    mq_top = [marquee_strip(s, 210, (234, 235, 239)) for s in spec["marquee"]]
    mq_bottom, mq_bottom_w = marquee_strip(spec.get("brand", "AJEX"), 210, (246, 196, 198), outline=True)
    chk_big = circle_sprite(44, fill=RED, mark="check")
    x_big = circle_sprite(44, outline=LIGHT, width=4, mark="x", mark_color=MUTED)

    # cursor arrow for the button press
    cur = Image.new("RGBA", (60, 80), (0, 0, 0, 0))
    ImageDraw.Draw(cur).polygon([(4, 4), (4, 62), (19, 48), (30, 74), (40, 69), (29, 44), (50, 44)],
                                fill=INK + (255,), outline=WHITE + (255,))

    chunks = chunk_words(words)
    cap_spans = []
    for ci, ch in enumerate(chunks):
        s = ch[0]["start"] - 0.05
        e = chunks[ci + 1][0]["start"] - 0.05 if ci + 1 < len(chunks) else ch[-1]["end"] + 0.3
        cap_spans.append((s, min(e, ch[-1]["end"] + 0.6, logo_in - 0.15), caption_sprite(ch)))

    # ---------------- timings
    T_card0 = trig(0, "galat") - 0.2
    T_move = T_card0 - 0.3
    T_zoom_in, T_zoom_out = L[3]["start"] - 0.15, L[4]["start"] - 0.1
    T_steps = L[5]["start"] - 0.1
    CX = 990
    x_red = circle_sprite(34, fill=RED, mark="x", mark_color=WHITE)

    fsn = font("ExtraBold", 84)
    snw = int(fsn.getlength("NAHI")) + 64
    nahi_stamp = Image.new("RGBA", (snw + 20, 140), (0, 0, 0, 0))
    nd = ImageDraw.Draw(nahi_stamp)
    nd.rounded_rectangle([10, 10, snw + 10, 130], 18, outline=RED + (255,), width=8)
    nd.text((10 + snw / 2, 70), "NAHI", font=fsn, fill=RED + (255,), anchor="mm")
    nahi_stamp = nahi_stamp.rotate(8, resample=Image.BICUBIC, expand=True)

    sfx_events = [
        (0.0, "flash", 0.7),
        (T_card0, "click", 0.45),
        (trig(0, "liye"), "click", 0.45),
        (trig(1, "paisa") - 0.05, "click", 0.4), (trig(1, "khoya"), "click", 0.45),
        (trig(2, "aaj") - 0.05, "click", 0.4), (trig(2, "kuch"), "impact", 0.6),
        (T_zoom_in, "flash", 0.55),
        (trig(3, "nahi"), "impact", 0.45),
        (T_zoom_out + 0.05, "click", 0.4),
        (trig(4, "nahi"), "impact", 0.45), (trig(4, "hui"), "ting", 0.4),
        (trig(5, "seekho") + 0.1, "click", 0.5), (trig(6, "sudhaaro") + 0.1, "click", 0.5),
        (trig(7, "nahi"), "click", 0.35), (trig(7, "parinaam"), "ting", 0.5),
    ]
    SHAKES = (trig(2, "kuch"), trig(4, "nahi"))

    # ---------------- cards
    def card_hosakta(t):
        w, h = 840, 470
        img, P = card_base(w, h)
        put_text(img, P + 56, P + 52, "HO SAKTA HAI", font("Bold", 32), GRAY, tracking=5)
        f = font("ExtraBold", 64)
        d = ImageDraw.Draw(img)
        rows = [("GALAT FAISLE", trig(0, "galat") - 0.05, trig(0, "liye")),
                ("PAISA KHOYA", trig(1, "paisa") - 0.05, trig(1, "khoya")),
                ("KUCH BHI NAHI", trig(2, "aaj") - 0.05, trig(2, "kuch"))]
        for j, (label, ta, tx) in enumerate(rows):
            y = P + 112 + j * 114
            k = ease_out((t - ta) / 0.3)
            if k <= 0:
                continue
            _, th = put_text(img, P + 56, y, label, f, INK, a=k, dx=(1 - k) * 30)
            kx = (t - tx) / 0.35
            if kx > 0:
                stamp(img, x_red, P + w - 90, y + th / 2, ease_out(kx), 0.4 + 0.6 * ease_back(kx))
            if j < 2:
                d.line([(P + 56, y + 96), (P + w - 56, y + 96)], fill=TRACK + (255,), width=2)
        return img, P

    def card_haar(t):
        w, h = 700, 380
        img, P = card_base(w, h)
        put_text(img, P + 52, P + 50, "JAB TAK", font("Bold", 30), GRAY, tracking=5)
        k = ease_out((t - trig(3, "haar")) / 0.3)
        if k > 0:
            put_text(img, P + 52, P + 104, "HAAR", font("ExtraBold", 132), INK, a=k, dx=(1 - k) * 30)
        km = ease_out((t - trig(3, "maankar")) / 0.3)
        if km > 0:
            put_text(img, P + 56, P + 268, "MAANKAR BAITH", font("ExtraBold", 40), MUTED, a=km)
        kn = (t - trig(3, "nahi")) / 0.25
        if kn > 0:
            stamp(img, nahi_stamp, P + w - 150, P + 292, ease_out(kn), 1 + 0.6 * (1 - ease_out(kn)))
        return img, P

    def card_kahani(t):
        w, h = 840, 470
        img, P = card_base(w, h)
        put_text(img, P + 56, P + 52, "TUMHARI KAHANI", font("Bold", 32), GRAY, tracking=5)
        d = ImageDraw.Draw(img)
        kk = ease_out((t - trig(4, "khatam")) / 0.3)
        if kk > 0:
            tw, th = put_text(img, P + 56, P + 106, "KHATAM", font("ExtraBold", 112), INK, a=kk, dx=(1 - kk) * 30)
            tn = trig(4, "nahi")
            ks = ease_out((t - tn) / 0.3)
            if ks > 0:
                ym = P + 106 + th / 2
                d.rounded_rectangle([P + 48, ym - 7, P + 56 + (tw + 16) * ks, ym + 7], 7, fill=RED + (255,))
        kh = ease_out((t - trig(4, "hui")) / 0.3)
        if kh > 0:
            put_text(img, P + 56, P + 252, "NAHI HUI HAI", font("ExtraBold", 64), RED, a=kh, dx=(1 - kh) * 30)
        # story timeline: chapters keep coming
        x0, x1, yl = P + 70, P + w - 70, P + 400
        d.line([(x0, yl), (x1, yl)], fill=TRACK + (255,), width=6)
        kp = clamp01((t - (T_zoom_out + 0.1)) / max(0.8, L[4]["end"] - T_zoom_out))
        d.line([(x0, yl), (x0 + (x1 - x0) * 0.6 * kp, yl)], fill=RED + (255,), width=6)
        for i in range(5):
            cx = x0 + (x1 - x0) * i / 4
            on = (i / 4) <= 0.6 * kp + 1e-6
            if on:
                d.ellipse([cx - 13, yl - 13, cx + 13, yl + 13], fill=RED + (255,))
            else:
                d.ellipse([cx - 13, yl - 13, cx + 13, yl + 13], fill=WHITE + (255,), outline=LIGHT + (255,), width=4)
        return img, P

    def card_isbaar(t):
        w, h = 840, 470
        img, P = card_base(w, h)
        put_text(img, P + 56, P + 52, "IS BAAR", font("Bold", 32), RED, tracking=5)
        fn = font("Bold", 34)
        f = font("ExtraBold", 60)
        d = ImageDraw.Draw(img)
        rows = [("01", trig(5, "seekho") - 0.1), ("02", trig(6, "sudhaaro") - 0.1), ("03", trig(7, "shor") - 0.1)]
        for j, (num, ta) in enumerate(rows):
            y = P + 118 + j * 114
            k = ease_out((t - ta) / 0.3)
            if k <= 0:
                continue
            put_text(img, P + 56, y + 14, num, fn, RED, a=k)
            if j < 2:
                label = ["SEEKHO", "SUDHAARO"][j]
                _, th = put_text(img, P + 140, y, label, f, INK, a=k, dx=(1 - k) * 30)
                kc = (t - (ta + 0.2)) / 0.35
                if kc > 0:
                    stamp(img, chk_big, P + w - 90, y + th / 2, ease_out(kc), 0.5 + 0.5 * ease_back(kc))
                d.line([(P + 56, y + 96), (P + w - 56, y + 96)], fill=TRACK + (255,), width=2)
            else:
                sw_, th = put_text(img, P + 140, y, "SHOR", f, MUTED, a=k, dx=(1 - k) * 30)
                tn = trig(7, "nahi")
                ks = ease_out((t - tn) / 0.3)
                if ks > 0:
                    ym = y + th / 2
                    d.rounded_rectangle([P + 134, ym - 6, P + 140 + (sw_ + 12) * ks, ym + 6], 6, fill=RED + (255,))
                tp = trig(7, "parinaam")
                kp = ease_out((t - tp) / 0.3)
                if kp > 0:
                    put_text(img, P + 140 + sw_ + 34, y, "PARINAAM", f, RED, a=kp, dx=(1 - kp) * 30)
                    kc = (t - (tp + 0.25)) / 0.35
                    if kc > 0:
                        stamp(img, chk_big, P + w - 90, y + th / 2, ease_out(kc), 0.5 + 0.5 * ease_back(kc))
        return img, P

    # ---------------- render
    out = os.path.join(bdir, f"{spec['id']}-video.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                            "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    bounds = [L[i]["next"] - 0.1 for i in range(nlines - 1)] + [logo_in - 0.2]
    for fi in range(nframes):
        t = fi / FPS
        ox = 200 + 60 * math.sin(t * 0.35)
        oy = 200 + 40 * math.cos(t * 0.27)
        frame = bg.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))

        sec = sum(1 for b in bounds if t >= b)
        prev_b = max([b for b in bounds if b <= t], default=-10)
        kx = ease_out((t - prev_b) / 0.4)
        for idx, a in ((sec, kx), (sec - 1, 1 - kx)):
            if idx < 0 or a <= 0.01:
                continue
            strip, uw = mq_top[min(idx, len(mq_top) - 1)]
            off = (t * 70) % uw
            frame.alpha_composite(with_alpha(strip.crop((int(off), 0, int(off) + W, strip.height)), a), (0, 40))
        off = mq_bottom_w - (t * 55) % mq_bottom_w
        frame.alpha_composite(mq_bottom.crop((int(off), 0, int(off) + W, mq_bottom.height)), (0, H - 330))

        k_move = ease_in_out((t - T_move) / 0.6)
        pcx = 960 + (560 - 960) * k_move
        exit_ = ease_in((t - (logo_in - 0.35)) / 0.5) * 1000
        idle = 5 * math.sin(2 * math.pi * t / 3.4)
        ptop = 112 + exit_ + idle
        settle = 1.06 - 0.06 * ease_out(t / 0.5)
        if ptop < H:
            sp = person if settle < 1.002 else person.resize((int(pw * settle), int(ph * settle)), Image.BICUBIC)
            frame.alpha_composite(sp, (int(pcx - sp.width / 2), int(ptop + ph - sp.height)))

        place_card(frame, *card_hosakta(t), CX, 260, t, T_card0, T_zoom_in)
        if T_zoom_out - 0.05 <= t <= L[5]["start"] + 0.2:
            place_card(frame, *card_kahani(t), CX, 260, t, T_zoom_out + 0.05, L[5]["start"] - 0.15)
        if T_steps - 0.05 <= t:
            place_card(frame, *card_isbaar(t), CX, 260, t, T_steps, logo_in - 0.3)

        z = 1 + 0.5 * (ease_in_out((t - T_zoom_in) / 0.5) - ease_in_out((t - T_zoom_out) / 0.45))
        if z > 1.001:
            fx, fy = pcx - pw / 2 + face[0] * pw, ptop + face[1] * ph + 60
            m = (z - 1) / 0.5
            cx = W / 2 + (fx - W / 2) * m
            cy = H / 2 + (fy - H / 2) * m
            cw, ch = W / z, H / z
            x0 = min(max(cx - cw / 2, 0), W - cw)
            y0 = min(max(cy - ch / 2, 0), H - ch)
            frame = frame.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BICUBIC)
        if L[3]["start"] - 0.1 <= t <= T_zoom_out + 0.3:
            place_card(frame, *card_haar(t), 1130, 180, t, L[3]["start"] + 0.05, T_zoom_out - 0.1)

        # cinematic hits: tiny shake on the impacts
        for th_ in SHAKES:
            db = t - th_
            if 0 <= db < 0.35:
                amp = 10 * math.exp(-db * 10)
                shaken = Image.new("RGBA", (W, H), WHITE + (255,))
                shaken.alpha_composite(frame, (int(amp * math.sin(db * 95)), int(amp * math.cos(db * 77))))
                frame = shaken

        if t >= logo_in - 0.15:
            kb = ease_out((t - (logo_in - 0.15)) / 0.2)
            frame = Image.blend(frame, Image.new("RGBA", (W, H), (0, 0, 0, 255)), kb)
            k = (t - logo_in) / 0.5
            if k > 0:
                stamp(frame, logo, W / 2, H / 2, ease_out(k), 1.08 - 0.08 * ease_out(k))

        for s, e, sp in cap_spans:
            if s <= t < e:
                k = (t - s) / 0.12
                a = ease_out(k) * (1 - ease_out((t - (e - 0.06)) / 0.06))
                stamp(frame, sp, W / 2, H - 100, a, 0.94 + 0.06 * ease_back(k))

        # camera flashes: opening and the zoom-in
        for tf, length in ((0.0, 0.4), (T_zoom_in, 0.25)):
            if tf <= t < tf + length:
                frame = Image.blend(frame, Image.new("RGBA", (W, H), WHITE + (255,)),
                                    (1 - ease_out((t - tf) / length)) * (1.0 if tf == 0 else 0.75))
        ef = spec.get("end_fade", 0.3)
        if t > dur - ef:
            frame = Image.blend(frame, Image.new("RGBA", (W, H), (0, 0, 0, 255)), clamp01((t - (dur - ef)) / ef))
        enc.stdin.write(frame.convert("RGB").tobytes())
        if fi % 120 == 0:
            print(f"frame {fi}/{nframes}", flush=True)
    enc.stdin.close()
    enc.wait()

    # ---------------- audio
    n = int(dur * ASR)
    # voice: cleaned up for clarity (rumble cut, less mud, more presence, gentle de-ess + compression)
    vtmp = os.path.join(bdir, "voice_eq.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(adir, "voice.wav"), "-af",
                    "highpass=f=80,equalizer=f=250:t=q:w=1.0:g=-2.5,equalizer=f=3200:t=q:w=1.2:g=3,"
                    "treble=g=2:f=9000,deesser=i=0.3,"
                    "acompressor=threshold=-22dB:ratio=3:attack=5:release=90:makeup=2",
                    "-ar", str(ASR), "-ac", "1", vtmp], check=True)
    voice = np.zeros(n, np.float32)
    v = load_audio(vtmp)[:n]
    voice[:len(v)] = v
    os.remove(vtmp)

    # stems are loudness-matched first, then mixed at fixed ratios (default voice 70 / music 30 / sfx 40)
    mv, mm, ms = spec.get("mix_voice", 0.7), spec.get("mix_music", 0.3), spec.get("mix_sfx", 0.4)
    tt = np.arange(n) / ASR
    voice *= 10 ** ((-16 - lufs(voice)) / 20)

    music = np.zeros(n, np.float32)
    if spec.get("music"):
        mstart = spec["music_drop"] - logo_in
        mu = load_audio(os.path.join(ROOT, spec["music"]), offset=mstart, duration=dur)[:n]
        music[:len(mu)] = mu
        music *= np.clip(tt / 0.6, 0, 1)
    i_drop = int(logo_in * ASR)
    bed = music.copy()
    if spec.get("music"):
        bed *= 10 ** ((-16 - lufs(bed[:i_drop - int(0.1 * ASR)])) / 20)

    sfx = np.zeros(n, np.float32)
    cache = {}
    for at, name, g in sfx_events:
        if name not in cache:
            s = load_audio(os.path.join(ROOT, "assets", "sfx", f"{name}.mp3"))
            cache[name] = s / (np.max(np.abs(s)) or 1.0)
        s = cache[name] * g
        i = max(0, int(at * ASR))
        k = min(len(s), n - i)
        sfx[i:i + k] += s[:k]
    if np.max(np.abs(sfx)) > 0:
        sfx *= np.max(np.abs(voice)) / np.max(np.abs(sfx))

    # before the logo: voice-forward mix with a quiet music bed (mix_music), loudness set on this part only
    pre = mv * voice + mm * bed + ms * sfx
    pre *= 10 ** ((spec.get("loudness", -13) - lufs(pre[:i_drop])) / 20)
    # on the black AJEX card: the track at its own full level (100%), short fade at the very end
    xf = np.clip((tt - (logo_in - 0.03)) / 0.06, 0, 1)
    full = music * (spec.get("music_post", 1.0) * 0.87 / max(1.0, float(np.max(np.abs(music[i_drop:])) or 1.0)))
    mix = pre * (1 - xf) + full * xf
    mix *= np.clip((dur - tt) / spec.get("end_fade", 0.3), 0, 1)
    print(f"pre-drop peak {np.max(np.abs(mix[:i_drop])):.2f}, drop peak {np.max(np.abs(mix[i_drop:])):.2f}")
    raw = os.path.join(bdir, "mix.f32")
    mix.astype(np.float32).tofile(raw)
    final = os.path.join(bdir, f"{spec['id']}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-f", "f32le", "-ar", str(ASR), "-ac", "1",
                    "-i", raw, "-filter_complex",
                    "[1:a]alimiter=limit=0.87:attack=1:release=50:level=disabled[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-ar", "48000", "-shortest", "-movflags", "+faststart", final], check=True)
    os.remove(raw)
    os.remove(out)
    print("done ->", final)


if __name__ == "__main__":
    main(sys.argv[1])
