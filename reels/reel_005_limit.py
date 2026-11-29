#!/usr/bin/env python3
"""Reel 005 'Salary limit nahi hai' - 16:9, white/black/red, person cut-out, music with the drop on the logo.

Audio design follows the reference: soft music bed under a clear voice, a few cinematic hits / camera
flashes on the cuts, the music break under the last line and the drop exactly on the black AJEX card.
Usage: python3 reel_005_limit.py scripts/005-limit-16x9.json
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
    T_card0 = trig(0, "salary") - 0.15
    T_move = T_card0 - 0.3
    T_zoom_in, T_zoom_out = L[4]["start"] - 0.15, L[6]["start"] - 0.1
    T_press = trig(7, "shuru")
    CX = 990

    sfx_events = [
        (0.0, "flash", 0.7),
        (T_card0, "click", 0.45),
        (trig(0, "nahi"), "impact", 0.55),
        (L[1]["start"] - 0.1, "click", 0.4),
        (trig(1, "soch"), "click", 0.4),
        (L[2]["start"] - 0.1, "click", 0.4),
        (trig(2, "crores"), "ting", 0.4),
        (trig(3, "zero"), "impact", 0.6),
        (T_zoom_in, "flash", 0.55),
        (trig(5, "nahi"), "click", 0.5),
        (T_zoom_out, "impact", 0.4),
        (trig(6, "possible"), "ting", 0.45),
        (T_press, "click", 0.6),
        (logo_in, "impact", 0.6),
    ]

    # ---------------- cards
    def card_salary(t):
        w, h = 840, 470
        img, P = card_base(w, h)
        put_text(img, P + 56, P + 52, "SALARY SLIP", font("Bold", 32), GRAY, tracking=5)
        ts = trig(0, "salary")
        k = ease_out((t - T_card0) / max(0.5, ts + 0.5 - T_card0))
        amt = int(round(45000 * k / 100.0) * 100)
        put_text(img, P + 56, P + 112, f"₹{amt:,}", font("ExtraBold", 110), INK)
        d = ImageDraw.Draw(img)
        x0, x1, yb = P + 56, P + w - 56, P + 352
        lim_x = x0 + (x1 - x0) * 0.55
        tn = trig(0, "nahi")
        kb = ease_out((t - tn) / 0.6)
        fill = 0.55 * ease_out((t - T_card0) / 0.9) + 0.45 * kb
        d.rounded_rectangle([x0, yb - 12, x1, yb + 12], 12, fill=TRACK + (255,))
        d.rounded_rectangle([x0, yb - 12, x0 + max(24, (x1 - x0) * fill), yb + 12], 12, fill=RED + (255,))
        # the "limit" ceiling marker, broken at "nahi"
        ka = 1 - ease_out((t - tn) / 0.35)
        if ka > 0.01:
            mark = Image.new("RGBA", img.size, (0, 0, 0, 0))
            md = ImageDraw.Draw(mark)
            md.rounded_rectangle([lim_x - 4, yb - 40, lim_x + 4, yb + 40], 4, fill=INK + (255,))
            fl = font("ExtraBold", 30)
            md.text((lim_x, yb + 62), "LIMIT", font=fl, fill=INK + (255,), anchor="mm")
            img.alpha_composite(with_alpha(mark, ka))
        ks = ease_out((t - tn) / 0.3)
        if ks > 0:
            fl = font("ExtraBold", 30)
            put_text(img, lim_x - fl.getlength("LIMIT") / 2, yb + 48, "LIMIT", fl, MUTED, a=ks)
            tw = fl.getlength("LIMIT")
            d.rounded_rectangle([lim_x - tw / 2 - 6, yb + 59, lim_x - tw / 2 + (tw + 12) * ks, yb + 66], 3,
                                fill=RED + (255,))
        return img, P

    def card_soch(t):
        w, h = 840, 470
        img, P = card_base(w, h)
        put_text(img, P + 56, P + 52, "LIMIT =", font("Bold", 32), GRAY, tracking=5)
        f = font("ExtraBold", 110)
        k1 = ease_out((t - (L[1]["start"] + 0.2)) / 0.3)
        if k1 > 0:
            put_text(img, P + 56, P + 115, "TUMHARI", f, INK, a=k1, dx=(1 - k1) * 30)
        ts = trig(1, "soch")
        k2 = ease_out((t - ts) / 0.3)
        if k2 > 0:
            tw, th = put_text(img, P + 56, P + 270, "SOCH", f, RED, a=k2, dx=(1 - k2) * 30)
            tk = trig(1, "khud")
            kd = clamp01((t - tk) / max(0.6, L[1]["end"] - tk))
            if kd > 0:
                dashed_rect(ImageDraw.Draw(img), (P + 34, P + 248, P + 56 + tw + 30, P + 270 + th + 26), kd, RED)
        return img, P

    def card_zero(t):
        w, h = 840, 470
        img, P = card_base(w, h)
        fl = font("Bold", 32)
        f = font("ExtraBold", 104)
        k1 = ease_out((t - trig(2, "aaj")) / 0.3)
        if k1 > 0:
            put_text(img, P + 56, P + 52, "AAJ", fl, GRAY, a=k1, tracking=5)
            put_text(img, P + 56, P + 100, "CRORES", f, INK, a=k1, dx=(1 - k1) * 30)
        ImageDraw.Draw(img).line([(P + 56, P + 250), (P + w - 56, P + 250)], fill=TRACK + (255,), width=2)
        k2 = ease_out((t - trig(3, "kabhi")) / 0.3)
        if k2 > 0:
            put_text(img, P + 56, P + 278, "KABHI", fl, GRAY, a=k2, tracking=5)
        tz = trig(3, "zero")
        k3 = (t - tz) / 0.3
        if k3 > 0:
            sp = Image.new("RGBA", (int(f.getlength("ZERO")) + 20, 140), (0, 0, 0, 0))
            ImageDraw.Draw(sp).text((10, 70), "ZERO", font=f, fill=RED + (255,), anchor="lm")
            stamp(img, sp, P + 56 + sp.width / 2 - 10, P + 380, ease_out(k3), 1 + 0.35 * (1 - ease_out(k3)))
        return img, P

    def card_fark(t):
        w, h = 660, 380
        img, P = card_base(w, h)
        put_text(img, P + 52, P + 50, "FARK SIRF ITNA", font("Bold", 30), GRAY, tracking=5)
        f = font("ExtraBold", 108)
        k = ease_out((t - trig(5, "rukna")) / 0.3)
        if k > 0:
            tw, th = put_text(img, P + 52, P + 120, "RUKNA", f, INK, a=k, dx=(1 - k) * 30)
            tn = trig(5, "nahi")
            ks = ease_out((t - tn) / 0.3)
            if ks > 0:
                ym = P + 120 + th / 2
                ImageDraw.Draw(img).rounded_rectangle([P + 44, ym - 7, P + 52 + (tw + 16) * ks, ym + 7], 7,
                                                      fill=RED + (255,))
                stamp(img, x_big, P + w - 96, ym, ks, 0.6 + 0.4 * ease_back((t - tn) / 0.4))
            kc = ease_out((t - trig(5, "chuna")) / 0.3)
            if kc > 0:
                put_text(img, P + 52, P + 268, "NAHI CHUNA", font("ExtraBold", 54), RED, a=kc, dx=(1 - kc) * 30)
        return img, P

    def card_possible(t):
        w, h = 840, 470
        img, P = card_base(w, h)
        put_text(img, P + 56, P + 52, "SAB KUCH", font("Bold", 32), GRAY, tracking=5)
        tp = trig(6, "possible")
        k = ease_out((t - tp) / 0.3)
        if k > 0:
            put_text(img, P + 56, P + 108, "POSSIBLE", font("ExtraBold", 118), RED, a=k, dx=(1 - k) * 30)
        ta = trig(7, "agar") - 0.1
        kb = ease_out((t - ta) / 0.3)
        if kb > 0:
            fb = font("ExtraBold", 48)
            label = "SHURU KARO  ▶"
            bw, bh = int(fb.getlength(label)) + 110, 112
            press = math.exp(-max(0, t - T_press) * 9) if t >= T_press else 0
            btn = Image.new("RGBA", (bw + 160, bh + 160), (0, 0, 0, 0))
            bd = ImageDraw.Draw(btn)
            if t >= T_press:  # ripple
                rp = ease_out((t - T_press) / 0.6)
                rr = 40 + 160 * rp
                ring = Image.new("RGBA", btn.size, (0, 0, 0, 0))
                ImageDraw.Draw(ring).ellipse([btn.width / 2 - rr, btn.height / 2 - rr * 0.6,
                                              btn.width / 2 + rr, btn.height / 2 + rr * 0.6],
                                             outline=RED + (255,), width=6)
                btn.alpha_composite(with_alpha(ring, 0.6 * (1 - rp)))
            col = RED if t >= T_press else INK
            bd.rounded_rectangle([80, 80, 80 + bw, 80 + bh], bh // 2, fill=col + (255,))
            bd.text((80 + bw / 2, 80 + bh / 2), label, font=fb, fill=WHITE + (255,), anchor="mm")
            cx, cy = P + 56 + bw / 2, P + 330
            stamp(img, btn, cx, cy, kb, (0.9 + 0.1 * ease_back((t - ta) / 0.4)) * (1 - 0.06 * press))
            # cursor glides in and taps the button
            kc = ease_in_out((t - (T_press - 0.45)) / 0.4)
            if t > ta:
                sx, sy = P + w - 40, P + h + 40
                tx, ty = cx + bw * 0.2, cy + 10
                img.alpha_composite(cur, (int(sx + (tx - sx) * kc), int(sy + (ty - sy) * kc)))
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

        place_card(frame, *card_salary(t), CX, 260, t, T_card0, L[1]["start"] - 0.15)
        if L[1]["start"] - 0.2 <= t <= L[2]["start"] + 0.25:
            place_card(frame, *card_soch(t), CX, 260, t, L[1]["start"] - 0.1, L[2]["start"] - 0.15)
        if L[2]["start"] - 0.2 <= t <= T_zoom_in + 0.35:
            place_card(frame, *card_zero(t), CX, 260, t, L[2]["start"] - 0.1, T_zoom_in)
        if T_zoom_out - 0.05 <= t:
            place_card(frame, *card_possible(t), CX, 260, t, T_zoom_out + 0.05, logo_in - 0.3)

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
        if L[4]["start"] - 0.1 <= t <= T_zoom_out + 0.3:
            place_card(frame, *card_fark(t), 1160, 180, t, L[4]["start"] + 0.05, T_zoom_out - 0.1)

        # cinematic hits: tiny shake on "nahi" (hook) and "zero"
        for th_ in (trig(0, "nahi"), trig(3, "zero")):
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
        if t > dur - 0.4:
            frame = Image.blend(frame, Image.new("RGBA", (W, H), (0, 0, 0, 255)), clamp01((t - (dur - 0.4)) / 0.4))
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
        music *= np.clip(tt / 0.6, 0, 1) * np.clip((dur - tt) / 1.2, 0, 1)
        # level is set from the part under the voice; the drop keeps its natural lift (no extra boost)
        bed = music[:int((logo_in - 0.1) * ASR)]
        music *= 10 ** ((-16 - lufs(bed)) / 20)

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

    mix = mv * voice + mm * music + ms * sfx
    mix *= 10 ** ((spec.get("loudness", -13) - lufs(mix)) / 20)
    print(f"mix peak before limiter: {np.max(np.abs(mix)):.2f}")
    raw = os.path.join(bdir, "mix.f32")
    mix.astype(np.float32).tofile(raw)
    final = os.path.join(bdir, f"{spec['id']}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-f", "f32le", "-ar", str(ASR), "-ac", "1",
                    "-i", raw, "-filter_complex",
                    "[1:a]alimiter=limit=0.89:attack=5:release=200:level=disabled[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-ar", "48000", "-shortest", "-movflags", "+faststart", final], check=True)
    os.remove(raw)
    os.remove(out)
    print("done ->", final)


if __name__ == "__main__":
    main(sys.argv[1])
