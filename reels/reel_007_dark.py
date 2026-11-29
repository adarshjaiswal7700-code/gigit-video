#!/usr/bin/env python3
"""Reel 007 'Motivation vs Discipline' - 16:9 BLACK theme (black bg, white + red text), person cut-out,
quiet music bed until the logo, full-level music on the AJEX card, 0.3 s end fade.

Usage: python3 reel_007_dark.py scripts/007-discipline-dark-16x9.json
"""
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from make_explainer import (FPS, H, PUNCT, RED, ROOT, W, chunk_words, circle_sprite, clamp01, ease_back,
                            ease_in, ease_in_out, ease_out, font, marquee_strip, place_card, put_text, stamp,
                            with_alpha)
from reel_005_limit import ASR, load_audio, lufs

BG = (9, 9, 11)
TXT = (244, 244, 246)
LABEL = (135, 138, 148)
MUTED = (92, 94, 102)
TRACK = (40, 40, 46)
EDGE = (52, 52, 58)
CARD = (19, 19, 22)


# ------------------------------------------------------------------ dark building blocks
_card_cache = {}


def card_base(w, h, r=30):
    if (w, h) not in _card_cache:
        P = 70
        size = (w + 2 * P, h + 2 * P)
        sh = Image.new("L", size, 0)
        ImageDraw.Draw(sh).rounded_rectangle([P, P + 18, P + w, P + h + 18], r, fill=150)
        img = Image.new("RGBA", size, (0, 0, 0, 0))
        img.putalpha(sh.filter(ImageFilter.GaussianBlur(26)))
        ImageDraw.Draw(img).rounded_rectangle([P, P, P + w, P + h], r, fill=CARD + (255,), outline=EDGE + (255,),
                                              width=2)
        _card_cache[(w, h)] = (img, P)
    img, P = _card_cache[(w, h)]
    return img.copy(), P


def caption_sprite(chunk):
    f = font("ExtraBold", 54)
    parts = [(w["word"].strip(PUNCT).upper(), RED if w["hl"] else TXT) for w in chunk]
    space = f.getlength(" ")
    tw = sum(f.getlength(p) for p, _ in parts) + space * (len(parts) - 1)
    asc, desc = f.getmetrics()
    px, py, P = 36, 20, 50
    pw, ph = int(tw + 2 * px), int(asc + desc + 2 * py - 10)
    img = Image.new("RGBA", (pw + 2 * P, ph + 2 * P), (0, 0, 0, 0))
    sh = Image.new("L", img.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle([P, P + 10, P + pw, P + ph + 10], 24, fill=170)
    img.putalpha(sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([P, P, P + pw, P + ph], 24, fill=(16, 16, 19, 255), outline=EDGE + (255,), width=2)
    x = P + px
    for p, c in parts:
        d.text((x, P + py - 5), p, font=f, fill=c + (255,))
        x += f.getlength(p) + space
    return img


def make_bg():
    big = np.zeros((H + 400, W + 400, 3), np.float32) + np.array(BG, np.float32)
    y, x = np.mgrid[0:H + 400, 0:W + 400].astype(np.float32)
    for (bx, by, rad, col, a) in [(380, 360, 650, RED, 0.07), (2050, 1250, 700, (40, 42, 52), 0.25),
                                  (1750, 300, 520, RED, 0.03)]:
        g = np.exp(-(((x - bx) ** 2 + (y - by) ** 2) / (2 * (rad * 0.55) ** 2)))[..., None]
        big = big * (1 - g * a) + np.array(col, np.float32) * g * a
    return Image.fromarray(big.clip(0, 255).astype(np.uint8)).convert("RGBA")


def red_glow(w, h):
    """Soft red light behind the person for depth on black."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    g = np.exp(-(((x - w / 2) / (w * 0.32)) ** 2 + ((y - h * 0.42) / (h * 0.36)) ** 2))
    img = Image.new("RGBA", (w, h), RED + (0,))
    img.putalpha(Image.fromarray((g * 34).astype(np.uint8)))
    return img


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
    glow = red_glow(1300, 1150)
    face = (0.47, 0.11)
    logo = Image.open(os.path.join(ROOT, spec["logo"])).convert("RGBA")
    logo = logo.resize((640, round(logo.height * 640 / logo.width)), Image.LANCZOS)
    mq_top = [marquee_strip(s, 210, (30, 30, 35)) for s in spec["marquee"]]
    mq_bottom, mq_bottom_w = marquee_strip(spec.get("brand", "AJEX"), 210, (92, 22, 26), outline=True)
    chk_big = circle_sprite(44, fill=RED, mark="check")
    x_big = circle_sprite(44, outline=(70, 72, 80), width=4, mark="x", mark_color=(120, 122, 130))
    day_on = circle_sprite(40, fill=RED, mark="check")
    day_off = circle_sprite(40, outline=(62, 62, 70), width=5)

    chunks = chunk_words(words)
    cap_spans = []
    for ci, ch in enumerate(chunks):
        s = ch[0]["start"] - 0.05
        e = chunks[ci + 1][0]["start"] - 0.05 if ci + 1 < len(chunks) else ch[-1]["end"] + 0.3
        cap_spans.append((s, min(e, ch[-1]["end"] + 0.6, logo_in - 0.15), caption_sprite(ch)))

    # ---------------- timings
    T_card0 = trig(0, "motivation") - 0.05
    T_move = T_card0 - 0.3
    T_zoom_in, T_zoom_out = L[2]["start"] - 0.15, L[4]["start"] - 0.1
    T_dream = T_zoom_out + 0.05
    T_streak = L[6]["start"] - 0.1
    t_hd = trig(7, "har")
    streak_on = [t_hd + i * max(0.12, (L[7]["end"] - t_hd - 0.1) / 6) for i in range(7)]
    CX = 990

    sfx_events = [
        (0.0, "flash", 0.7),
        (T_card0, "click", 0.45),
        (trig(0, "shuruaat"), "click", 0.45),
        (trig(1, "discipline"), "click", 0.45),
        (trig(1, "manzil"), "ting", 0.45),
        (T_zoom_in, "flash", 0.5),
        (trig(2, "nahi"), "impact", 0.45),
        (trig(3, "seekho"), "click", 0.5),
        (T_dream, "click", 0.4),
        (trig(5, "hain"), "impact", 0.5),
        (T_streak, "click", 0.4),
        *[(x, "tick", 0.45) for x in streak_on],
        (streak_on[-1] + 0.1, "ting", 0.4),
    ]
    SHAKES = (trig(2, "nahi"), trig(5, "hain"))

    # ---------------- cards
    def card_vs(t):
        w, h = 840, 470
        img, P = card_base(w, h)
        d = ImageDraw.Draw(img)
        fl = font("Bold", 30)
        f = font("ExtraBold", 54)
        fe = font("ExtraBold", 40)
        rows = [("MOTIVATION", T_card0, trig(0, "shuruaat"), 0.2, "SHURUAAT", MUTED),
                ("DISCIPLINE", trig(1, "discipline") - 0.05, trig(1, "manzil"), 1.0, "MANZIL", RED)]
        for j, (name, ta, te, target, end_label, col) in enumerate(rows):
            y = P + 50 + j * 210
            k = ease_out((t - ta) / 0.3)
            if k <= 0:
                continue
            put_text(img, P + 56, y, name, f, TXT if j else LABEL, a=k, dx=(1 - k) * 30)
            x0, x1, yb = P + 56, P + w - 56, y + 112
            bar = Image.new("RGBA", img.size, (0, 0, 0, 0))
            bd = ImageDraw.Draw(bar)
            bd.rounded_rectangle([x0, yb - 11, x1, yb + 11], 11, fill=TRACK + (255,))
            p = target * ease_in_out((t - ta - 0.1) / max(0.5, te + 0.3 - ta))
            if p > 0:
                bd.rounded_rectangle([x0, yb - 11, x0 + max(22, (x1 - x0) * p), yb + 11], 11,
                                     fill=(RED if j else (110, 112, 120)) + (255,))
            img.alpha_composite(with_alpha(bar, k))
            ke = ease_out((t - te) / 0.3)
            if ke > 0:
                ex = x0 + (x1 - x0) * target
                lw = fe.getlength(end_label)
                lx = min(max(ex - lw / 2, x0), x1 - lw - (80 if j else 0))
                put_text(img, lx, yb + 30, end_label, fe, col if j else (150, 152, 160), a=ke)
                if j:
                    stamp(img, chk_big, x1 - 30, yb, ke, 0.5 + 0.5 * ease_back((t - te) / 0.4))
        return img, P

    def card_mann(t):
        w, h = 680, 380
        img, P = card_base(w, h)
        put_text(img, P + 52, P + 50, "JIS DIN MANN", font("Bold", 30), LABEL, tracking=5)
        tn = trig(2, "nahi")
        v = 100 - 100 * ease_in_out((t - (L[2]["start"] + 0.2)) / max(0.4, tn + 0.3 - L[2]["start"] - 0.2))
        put_text(img, P + 52, P + 96, f"{int(round(v))}%", font("ExtraBold", 100), TXT if v > 30 else RED)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([P + 52, P + 222, P + w - 52, P + 242], 10, fill=TRACK + (255,))
        if v > 0.5:
            d.rounded_rectangle([P + 52, P + 222, P + 52 + max(20, (w - 104) * v / 100), P + 242], 10,
                                fill=RED + (255,))
        ku = ease_out((t - trig(3, "usi")) / 0.3)
        if ku > 0:
            tw, th = put_text(img, P + 52, P + 280, "USI DIN", font("ExtraBold", 54), RED, a=ku, dx=(1 - ku) * 30)
            kk = ease_out((t - trig(3, "kaam")) / 0.3)
            if kk > 0:
                put_text(img, P + 52 + tw + 22, P + 280, "KAAM", font("ExtraBold", 54), TXT, a=kk,
                         dx=(1 - kk) * 30)
            ts = trig(3, "seekho")
            kc = (t - ts) / 0.35
            if kc > 0:
                stamp(img, chk_big, P + w - 96, P + 280 + th / 2, ease_out(kc), 0.5 + 0.5 * ease_back(kc))
        return img, P

    def card_dream(t):
        w, h = 840, 470
        img, P = card_base(w, h)
        put_text(img, P + 56, P + 52, "SUCCESS NAHI MILTI", font("Bold", 32), LABEL, tracking=5)
        ks = ease_out((t - trig(5, "sirf")) / 0.3)
        d = ImageDraw.Draw(img)
        if ks > 0:
            put_text(img, P + 56, P + 120, "SIRF", font("ExtraBold", 60), MUTED, a=ks, dx=(1 - ks) * 30)
        kp = ease_out((t - trig(5, "sapne")) / 0.3)
        if kp > 0:
            tw, th = put_text(img, P + 56, P + 200, "SAPNE", font("ExtraBold", 132), TXT, a=kp, dx=(1 - kp) * 30)
            # little dream dots floating up
            for i in range(3):
                r = 9 + i * 6
                cx = P + 56 + tw + 40 + i * 34
                cy = P + 230 - i * 40 + 6 * math.sin(t * 3 + i)
                d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=MUTED + (255,), width=4)
            th_ = trig(5, "hain")
            kx = ease_out((t - th_) / 0.3)
            if kx > 0:
                ym = P + 200 + th / 2
                d.rounded_rectangle([P + 48, ym - 8, P + 56 + (tw + 16) * kx, ym + 8], 8, fill=RED + (255,))
                stamp(img, x_big, P + w - 90, ym, kx, 0.6 + 0.4 * ease_back((t - th_) / 0.4))
        return img, P

    def card_streak(t):
        w, h = 840, 470
        img, P = card_base(w, h)
        put_text(img, P + 56, P + 52, "SUCCESS MILTI HAI", font("Bold", 32), RED, tracking=5)
        x0, step, cy = P + 56 + 44, (w - 112 - 88) / 6, P + 175
        fl = font("SemiBold", 26)
        for i, dn in enumerate("MTWTFSS"):
            cx = x0 + i * step
            stamp(img, day_off, cx, cy)
            if t >= streak_on[i]:
                k = (t - streak_on[i]) / 0.3
                stamp(img, day_on, cx, cy, ease_out(k), 0.4 + 0.6 * ease_back(k))
            put_text(img, cx - fl.getlength(dn) / 2, cy + 60, dn, fl, MUTED)
        ImageDraw.Draw(img).line([(P + 56, P + 300), (P + w - 56, P + 300)], fill=TRACK + (255,), width=2)
        n = sum(1 for x in streak_on if t >= x)
        f = font("ExtraBold", 66)
        if n:
            tw, _ = put_text(img, P + 56, P + 336, "HAR DIN", f, RED)
            kv = ease_out((t - trig(7, "vaade")) / 0.3)
            if kv > 0:
                put_text(img, P + 56 + tw + 26, P + 336, "VAADE", f, TXT, a=kv, dx=(1 - kv) * 30)
            put_text(img, P + w - 56 - font("ExtraBold", 44).getlength(f"{n}/7"), P + 350, f"{n}/7",
                     font("ExtraBold", 44), LABEL)
        return img, P

    # ---------------- render
    out = os.path.join(bdir, f"{spec['id']}-video.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                            "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    bounds = [L[i]["next"] - 0.1 for i in range(nlines - 1)] + [logo_in - 0.2]
    black = Image.new("RGBA", (W, H), BG + (255,))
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
            frame.alpha_composite(glow, (int(pcx - glow.width / 2), int(ptop - 120)))
            sp = person if settle < 1.002 else person.resize((int(pw * settle), int(ph * settle)), Image.BICUBIC)
            frame.alpha_composite(sp, (int(pcx - sp.width / 2), int(ptop + ph - sp.height)))

        place_card(frame, *card_vs(t), CX, 260, t, T_card0, T_zoom_in)
        if T_dream - 0.05 <= t <= L[6]["start"] + 0.2:
            place_card(frame, *card_dream(t), CX, 260, t, T_dream, L[6]["start"] - 0.15)
        if T_streak - 0.05 <= t:
            place_card(frame, *card_streak(t), CX, 260, t, T_streak, logo_in - 0.3)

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
        if L[2]["start"] - 0.1 <= t <= T_zoom_out + 0.3:
            place_card(frame, *card_mann(t), 1140, 180, t, L[2]["start"] + 0.05, T_zoom_out - 0.1)

        for th_ in SHAKES:
            db = t - th_
            if 0 <= db < 0.35:
                amp = 10 * math.exp(-db * 10)
                shaken = black.copy()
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

        for tf, length, amt in ((0.0, 0.4, 1.0), (T_zoom_in, 0.25, 0.6)):
            if tf <= t < tf + length:
                frame = Image.blend(frame, Image.new("RGBA", (W, H), (255, 255, 255, 255)),
                                    (1 - ease_out((t - tf) / length)) * amt)
        ef = spec.get("end_fade", 0.3)
        if t > dur - ef:
            frame = Image.blend(frame, Image.new("RGBA", (W, H), (0, 0, 0, 255)), clamp01((t - (dur - ef)) / ef))
        enc.stdin.write(frame.convert("RGB").tobytes())
        if fi % 120 == 0:
            print(f"frame {fi}/{nframes}", flush=True)
    enc.stdin.close()
    enc.wait()

    # ---------------- audio: quiet bed until the logo, 100% music on the AJEX card
    n = int(dur * ASR)
    tt = np.arange(n) / ASR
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
    mv, mm, ms = spec.get("mix_voice", 0.7), spec.get("mix_music", 0.2), spec.get("mix_sfx", 0.4)
    voice *= 10 ** ((-16 - lufs(voice)) / 20)

    music = np.zeros(n, np.float32)
    mu = load_audio(os.path.join(ROOT, spec["music"]), offset=spec["music_drop"] - logo_in, duration=dur)[:n]
    music[:len(mu)] = mu
    music *= np.clip(tt / 0.6, 0, 1)
    i_drop = int(logo_in * ASR)
    bed = music * 10 ** ((-16 - lufs(music[:i_drop - int(0.1 * ASR)])) / 20)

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

    pre = mv * voice + mm * bed + ms * sfx
    pre *= 10 ** ((spec.get("loudness", -13) - lufs(pre[:i_drop])) / 20)
    xf = np.clip((tt - (logo_in - 0.03)) / 0.06, 0, 1)
    full = music * (spec.get("music_post", 1.0) * 0.87 / max(1.0, float(np.max(np.abs(music[i_drop:])))))
    mix = pre * (1 - xf) + full * xf
    mix *= np.clip((dur - tt) / spec.get("end_fade", 0.3), 0, 1)
    raw = os.path.join(bdir, "mix.f32")
    mix.astype(np.float32).tofile(raw)
    final = os.path.join(bdir, f"{spec['id']}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-f", "f32le", "-ar", str(ASR), "-ac", "1",
                    "-i", raw, "-filter_complex", "[1:a]alimiter=limit=0.87:attack=1:release=50:level=disabled[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-ar", "48000", "-shortest", "-movflags", "+faststart", final], check=True)
    os.remove(raw)
    os.remove(out)
    print("done ->", final)


if __name__ == "__main__":
    main(sys.argv[1])
