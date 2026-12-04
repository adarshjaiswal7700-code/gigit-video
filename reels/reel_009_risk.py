#!/usr/bin/env python3
"""Reel 009 'Risk management' - 16:9 explainer, white theme (same look as reels 003 / 008):
person cut-out, animated trading cards, CAPS captions (black + red), black end card with the logo.

Usage: python3 reel_009_risk.py scripts/009-risk-management-16x9.json
Voice and word timings come from build/<audio_from>/ (made by make_voice.py).
"""
import json
import math
import os
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

from reel_005_limit import ASR, load_audio, lufs
from make_explainer import (FPS, GRAY, H, INK, LIGHT, MUTED, PUNCT, RED, ROOT, WHITE, W, caption_sprite,
                            card_base, chunk_words, circle_sprite, clamp01, ease_back, ease_in, ease_in_out,
                            ease_out, font, make_bg, marquee_strip, place_card, put_text, stamp, with_alpha)

GRID = (241, 242, 245)
RULE = (238, 239, 242)


def alert_sprite(r):
    """Red circle with a white '!' (warning mark)."""
    img = circle_sprite(r, fill=RED)
    d = ImageDraw.Draw(img)
    c = img.width / 2
    d.rounded_rectangle([c - r * 0.1, c - r * 0.55, c + r * 0.1, c + r * 0.18], r * 0.1, fill=WHITE + (255,))
    d.ellipse([c - r * 0.12, c + r * 0.32, c + r * 0.12, c + r * 0.56], fill=WHITE + (255,))
    return img


def dashed(d, x0, x1, y, color, width=4, dash=18, gap=12):
    x = x0
    while x < x1:
        d.line([(x, y), (min(x + dash, x1), y)], fill=color, width=width)
        x += dash + gap


def strike(img, x0, y_mid, length, k, a=1.0):
    if k <= 0:
        return
    s = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle([x0, y_mid - 5, x0 + length * k, y_mid + 5], 5, fill=RED + (255,))
    img.alpha_composite(with_alpha(s, a))


def chip_sprite(label, mark):
    fc = font("ExtraBold", 36)
    cw = int(fc.getlength(label)) + 100
    chip = Image.new("RGBA", (cw + 4, 80), (0, 0, 0, 0))
    cd = ImageDraw.Draw(chip)
    cd.rounded_rectangle([2, 2, cw, 76], 38, fill=(250, 250, 251, 255), outline=(232, 233, 236, 255), width=2)
    chip.alpha_composite(mark, (18, 39 - mark.height // 2))
    cd.text((64, 39), label, font=fc, fill=INK + (255,), anchor="lm")
    return chip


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
        L[i]["next"] = L[i + 1]["start"] if i + 1 < nlines else L[i]["end"] + 0.6

    def trig(i, name):
        for w in L[i]["words"]:
            if w["word"].strip(PUNCT).lower() == name.lower():
                return w["start"]
        raise KeyError(f"{name} not in line {i}")

    logo_in = words[-1]["end"] + 0.7
    dur = logo_in + spec.get("logo_hold", 2.6)
    nframes = int(math.ceil(dur * FPS))

    # assets
    bg = make_bg()
    person = Image.open(os.path.join(ROOT, spec["person"])).convert("RGBA")
    ph = spec.get("person_height", 1000)
    person = person.resize((round(person.width * ph / person.height), ph), Image.LANCZOS)
    pw = person.width
    face = (0.47, 0.11)
    logo = Image.open(os.path.join(ROOT, spec["logo"])).convert("RGBA")
    lw = 640
    logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)

    mq_top = [marquee_strip(s, 210, (234, 235, 239)) for s in spec["marquee"]]
    mq_bottom, mq_bottom_w = marquee_strip(spec.get("brand", "AJEX"), 210, (246, 196, 198), outline=True)

    x_big = circle_sprite(44, outline=LIGHT, width=4, mark="x", mark_color=MUTED)
    chk_big = circle_sprite(44, fill=RED, mark="check")
    chk_mid = circle_sprite(26, fill=RED, mark="check")
    loss_off = circle_sprite(26, outline=LIGHT, width=4)
    loss_on = circle_sprite(26, fill=RED, mark="x")
    chk_small = circle_sprite(18, fill=RED, mark="check")
    chips5 = [(chip_sprite("1-2%", chk_small), trig(5, "pehle")),
              (chip_sprite("STOP LOSS", chk_small), trig(5, "capital")),
              (chip_sprite("SABR", chk_small), trig(5, "seekho"))]

    chunks = chunk_words(words)
    cap_spans = []
    for ci, ch in enumerate(chunks):
        s = ch[0]["start"] - 0.05
        e = chunks[ci + 1][0]["start"] - 0.05 if ci + 1 < len(chunks) else ch[-1]["end"] + 0.45
        cap_spans.append((s, min(e, ch[-1]["end"] + 0.7), caption_sprite(ch)))

    # timings
    T_move = trig(0, "skill") - 0.35
    T_zoom_in = L[3]["start"] - 0.15
    T_zoom_out = max(L[4]["start"] - 0.1, trig(3, "mat") + 0.75)  # keep "MAT LO" readable

    sfx_events = []
    if spec.get("sfx", "minimal") == "minimal":
        for at in (T_move, trig(0, "skill") - 0.15, L[1]["start"] - 0.2, L[2]["start"] - 0.2, T_zoom_out):
            sfx_events.append((at, "whoosh", 0.12))
        sfx_events.append((logo_in, "logo", 0.3))
    CX = 990

    def section(t):
        for i in range(nlines):
            if t < L[i]["next"] - 0.1:
                return i
        return nlines if t >= logo_in - 0.2 else nlines - 1

    def fit(txt, weight, size, max_w):
        f = font(weight, size)
        while f.getlength(txt) > max_w and size > 40:
            size -= 2
            f = font(weight, size)
        return f

    # ---------------- card A: entry nahi, risk management
    def card_A(t):
        w, h = 840, 470
        img, P = card_base(w, h)
        put_text(img, P + 56, P + 52, "SABSE BADA SKILL", font("Bold", 30), GRAY, tracking=4)
        f = font("ExtraBold", 96)
        y1 = P + 125
        tw, th = put_text(img, P + 56, y1, "ENTRY", f, MUTED)
        tn = trig(0, "nahi")
        strike(img, P + 44, y1 + th / 2, tw + 18, ease_out((t - tn) / 0.35))
        stamp(img, x_big, P + w - 90, y1 + th / 2, ease_out((t - tn) / 0.3), 0.6 + 0.4 * ease_back((t - tn) / 0.4))
        ImageDraw.Draw(img).line([(P + 56, P + 272), (P + w - 56, P + 272)], fill=RULE + (255,), width=2)
        tr = trig(0, "risk")
        k2 = ease_out((t - tr) / 0.35)
        if k2 > 0:
            f2 = fit("RISK MANAGEMENT", "ExtraBold", 96, w - 112 - 120)
            _, th2 = put_text(img, P + 56, P + 318 + (96 - f2.size) * 0.45, "RISK MANAGEMENT", f2, RED, a=k2,
                              dx=(1 - k2) * 30)
            stamp(img, chk_big, P + w - 90, P + 318 + 36, k2, 0.5 + 0.5 * ease_back((t - tr) / 0.45))
        return img, P

    # ---------------- card B: 1-2% risk per trade
    def card_capital(t):
        w, h = 840, 470
        img, P = card_base(w, h)
        d = ImageDraw.Draw(img)
        put_text(img, P + 56, P + 52, "CAPITAL", font("Bold", 32), GRAY, tracking=5)
        tc = trig(1, "capital")
        k0 = ease_out((t - tc) / 0.35)
        if k0 > 0:
            put_text(img, P + 56, P + 106, "\u20b91,00,000", font("ExtraBold", 80), INK, a=k0, dx=(1 - k0) * 30)
        left, right, y0, bh = P + 56, P + w - 56, P + 238, 38
        d.rounded_rectangle([left, y0, right, y0 + bh], bh // 2, fill=GRID + (255,))
        kb = ease_in_out((t - (tc - 0.1)) / 0.6)
        if kb > 0:
            d.rounded_rectangle([left, y0, left + max(bh, (right - left) * kb), y0 + bh], bh // 2,
                                fill=(205, 208, 214, 255))
        ts = trig(1, "sirf")
        ks = ease_out((t - ts) / 0.35)
        if ks > 0:
            sw = max(26, (right - left) * 0.02)
            layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ld = ImageDraw.Draw(layer)
            ld.rounded_rectangle([right - sw, y0 - 6, right, y0 + bh + 6], 8, fill=RED + (255,))
            lbl = "MAX RISK \u20b92,000"
            fl = font("ExtraBold", 28)
            ld.text((right - fl.getlength(lbl), y0 - 48), lbl, font=fl, fill=RED + (255,))
            img.alpha_composite(with_alpha(layer, ks))
        d.line([(P + 56, P + 340), (P + w - 56, P + 340)], fill=RULE + (255,), width=2)
        ka = ease_out((t - trig(1, "do")) / 0.3)
        if ka > 0:
            x = P + 56
            for part, col in (("RISK SIRF", INK), ("1-2%", RED)):
                pw_, _ = put_text(img, x, P + 366, part, font("ExtraBold", 64), col, a=ka)
                x += pw_ + 22
        return img, P

    # ---------------- card C: 10 losses, still in the game
    def card_losses(t):
        w, h = 840, 470
        img, P = card_base(w, h)
        d = ImageDraw.Draw(img)
        put_text(img, P + 56, P + 52, "10 LOSS KE BAAD BHI", font("Bold", 30), GRAY, tracking=4)
        t0, t1 = trig(2, "das"), trig(2, "tum")
        times = [t0 + i * (t1 - t0) / 9 for i in range(10)]
        left, right = P + 56 + 30, P + w - 56 - 30
        n_on = 0
        for i, ti in enumerate(times):
            cx = left + i * (right - left) / 9
            stamp(img, loss_off, cx, P + 160)
            if t >= ti:
                n_on += 1
                k = (t - ti) / 0.3
                stamp(img, loss_on, cx, P + 160, ease_out(k), 0.4 + 0.6 * ease_back(k))
        cap = 100 * 0.98 ** n_on
        bl, br, y0, bh = P + 56, P + w - 56, P + 238, 38
        d.rounded_rectangle([bl, y0, br, y0 + bh], bh // 2, fill=GRID + (255,))
        d.rounded_rectangle([bl, y0, bl + (br - bl) * cap / 100, y0 + bh], bh // 2, fill=INK + (255,))
        d.line([(P + 56, P + 340), (P + w - 56, P + 340)], fill=RULE + (255,), width=2)
        if t >= t0 - 0.1:
            x = P + 56
            for part, col in (("CAPITAL", INK), (f"{cap:.0f}%", RED)):
                pw_, _ = put_text(img, x, P + 366, part, font("ExtraBold", 64), col)
                x += pw_ + 22
        tg = trig(2, "game")
        kg = ease_out((t - tg) / 0.35)
        if kg > 0:
            fg = font("ExtraBold", 34)
            lbl = "GAME ON"
            put_text(img, P + w - 56 - 70 - fg.getlength(lbl), P + 384, lbl, fg, INK, a=kg)
            stamp(img, chk_mid, P + w - 56 - 26, P + 404, kg, 0.5 + 0.5 * ease_back((t - tg) / 0.45))
        return img, P

    # ---------------- card D (close-up): stop loss ke bina trade mat lo
    def card_nosl(t):
        w, h = 760, 330
        img, P = card_base(w, h)
        put_text(img, P + 50, P + 48, "STOP LOSS KE BINA", font("Bold", 30), GRAY, tracking=4)
        f = font("ExtraBold", 84)
        tr = trig(3, "trade")
        kr = ease_out((t - tr) / 0.3)
        tw, th = 0, 0
        if kr > 0:
            tw, th = put_text(img, P + 50, P + 104, "TRADE", f, INK, a=kr, dx=(1 - kr) * 30)
        tm = trig(3, "mat")
        km = ease_out((t - tm) / 0.3)
        strike(img, P + 40, P + 104 + th / 2, tw + 22, km)
        if km > 0:
            fp = font("ExtraBold", 40)
            label = "MAT LO"
            pw_ = int(fp.getlength(label)) + 64
            pill = Image.new("RGBA", (pw_, 76), (0, 0, 0, 0))
            pd = ImageDraw.Draw(pill)
            pd.rounded_rectangle([0, 0, pw_ - 1, 75], 38, fill=RED + (255,))
            pd.text((pw_ / 2, 38), label, font=fp, fill=WHITE + (255,), anchor="mm")
            stamp(img, pill, P + 50 + pw_ / 2, P + 250, km, 0.6 + 0.4 * ease_back((t - tm) / 0.4))
        return img, P

    # ---------------- card E: steady equity curve, capital bachao
    rng3 = random.Random(9)
    steps = [0.0]
    for i in range(60):
        steps.append(steps[-1] + (0.035 if rng3.random() < 0.62 else -0.018))
    smax = max(steps)
    equity = [v / smax for v in steps]

    def card_final(t):
        w, h = 860, 640
        img, P = card_base(w, h)
        is5 = t >= L[5]["start"] - 0.05
        put_text(img, P + 56, P + 52, "CAPITAL BACHAO" if is5 else "PROFIT", font("Bold", 32),
                 RED if is5 else GRAY, tracking=5)
        d = ImageDraw.Draw(img)
        left, right, top, bot = P + 56, P + w - 56, P + 150, P + h - 170
        for i in range(4):
            yy = top + i * (bot - top) / 3
            d.line([(left, yy), (right, yy)], fill=GRID + (255,), width=2)
        # max-risk floor under the curve
        floor_y = bot - 6
        dashed(d, left, right, floor_y, RED + (150,), width=3)
        fl = font("Bold", 22)
        put_text(img, right - fl.getlength("MAX RISK") - 2, floor_y - 32, "MAX RISK", fl, RED, tracking=2)
        t0 = T_zoom_out + 0.2
        kc = ease_in_out((t - t0) / max(1.5, L[5]["end"] - t0))
        if kc > 0:
            n = len(equity) - 1
            pts = [(left + (right - left) * i / n, bot - 40 - (bot - top - 60) * max(0.0, equity[i]))
                   for i in range(int(n * kc) + 1)]
            if len(pts) > 1:
                d.line(pts, fill=RED + (255,), width=9, joint="curve")
                ex, ey = pts[-1]
                d.ellipse([ex - 13, ey - 13, ex + 13, ey + 13], fill=RED + (255,))
                d.ellipse([ex - 6, ey - 6, ex + 6, ey + 6], fill=WHITE + (255,))
            f = font("ExtraBold", 72)
            val = f"+{int(round(48 * max(0.0, equity[int(n * kc)])))}%"
            put_text(img, right - f.getlength(val) - 6, P + 40, val, f, INK)
        x = left
        for chip, tc in chips5:
            kk = (t - tc) / 0.35
            if kk > 0:
                stamp(img, chip, x + chip.width / 2, P + h - 98, ease_out(kk), 0.7 + 0.3 * ease_back(kk))
            x += chip.width + 14
        return img, P

    # ---------------- render
    out = os.path.join(bdir, f"{spec['id']}-video.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                            "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    only = os.environ.get("ONLY_T")  # debug: render single frames at these times
    times = [float(x) for x in only.split(",")] if only else [fi / FPS for fi in range(nframes)]
    for fi, t in enumerate(times):
        ox = 200 + 60 * math.sin(t * 0.35)
        oy = 200 + 40 * math.cos(t * 0.27)
        frame = bg.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))

        sec = section(t)
        boundaries = [L[i]["next"] - 0.1 for i in range(nlines - 1)] + [logo_in - 0.2]
        prev_b = max([b for b in boundaries if b <= t], default=-10)
        kx = ease_out((t - prev_b) / 0.4)
        for idx, a in ((sec, kx), (max(0, sec - 1), 1 - kx if sec > 0 else 0)):
            if a <= 0.01:
                continue
            strip, uw = mq_top[min(idx, len(mq_top) - 1)]
            off = (t * 70) % uw
            frame.alpha_composite(with_alpha(strip.crop((int(off), 0, int(off) + W, strip.height)), a), (0, 40))
        off = mq_bottom_w - (t * 55) % mq_bottom_w
        frame.alpha_composite(mq_bottom.crop((int(off), 0, int(off) + W, mq_bottom.height)), (0, H - 330))

        k_move = ease_in_out((t - T_move) / 0.7)
        pcx = 960 + (560 - 960) * k_move
        rise = (1 - ease_back(t / 0.85)) * 900
        exit_ = ease_in((t - (logo_in - 0.35)) / 0.55) * 1000
        idle = 5 * math.sin(2 * math.pi * t / 3.4)
        ptop = 112 + rise + exit_ + idle
        if ptop < H:
            frame.alpha_composite(person, (int(pcx - pw / 2), int(ptop)))

        place_card(frame, *card_A(t), CX, 260, t, trig(0, "skill") - 0.1, L[1]["start"] - 0.2)
        if L[1]["start"] - 0.25 <= t <= L[2]["start"] + 0.2:
            place_card(frame, *card_capital(t), CX, 260, t, L[1]["start"] - 0.1, L[2]["start"] - 0.2)
        if L[2]["start"] - 0.25 <= t <= L[3]["start"] + 0.3:
            place_card(frame, *card_losses(t), CX, 260, t, L[2]["start"] - 0.1, T_zoom_in)
        if t >= T_zoom_out:
            place_card(frame, *card_final(t), CX - 10, 160, t, T_zoom_out + 0.15, logo_in - 0.35)

        z = 1 + 0.5 * (ease_in_out((t - T_zoom_in) / 0.6) - ease_in_out((t - T_zoom_out) / 0.5))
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
            place_card(frame, *card_nosl(t), 1090, 190, t, L[3]["start"] + 0.15, T_zoom_out - 0.1)

        if t >= logo_in - 0.2:
            kb = ease_in_out((t - (logo_in - 0.2)) / 0.45)
            frame = Image.blend(frame, Image.new("RGBA", (W, H), (0, 0, 0, 255)), kb)
            k = (t - (logo_in + 0.15)) / 0.8
            if k > 0:
                stamp(frame, logo, W / 2, H / 2, ease_out(k), 0.94 + 0.06 * ease_out(k))

        for s, e, sp in cap_spans:
            if s <= t < e:
                k = (t - s) / 0.14
                a = ease_out(k) * (1 - ease_out((t - (e - 0.08)) / 0.08))
                stamp(frame, sp, W / 2, H - 100, a, 0.94 + 0.06 * ease_back(k))

        if t > dur - 0.3:
            frame = Image.blend(frame, Image.new("RGBA", (W, H), (0, 0, 0, 255)), clamp01((t - (dur - 0.3)) / 0.3))
        if only:
            frame.convert("RGB").save(os.path.join(bdir, f"frame_{t:05.2f}.png"))
            continue
        enc.stdin.write(frame.convert("RGB").tobytes())
        if fi % 90 == 0:
            print(f"frame {fi}/{nframes}", flush=True)
    enc.stdin.close()
    enc.wait()
    if only:
        os.remove(out) if os.path.exists(out) else None
        return

    # audio: quiet music bed under the voice until the logo, full-level music on the AJEX card,
    # short fade at the very end (same mix as reel 007)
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
    if spec.get("music"):
        mu = load_audio(os.path.join(ROOT, spec["music"]), offset=spec["music_drop"] - logo_in, duration=dur)[:n]
        music[:len(mu)] = mu
        music *= np.clip(tt / 0.6, 0, 1)
    i_drop = int(logo_in * ASR)
    bed_l = lufs(music[:i_drop - int(0.1 * ASR)]) if spec.get("music") else 0
    bed = music * 10 ** ((-16 - bed_l) / 20) if spec.get("music") else music

    sfx = np.zeros(n, np.float32)
    for at, name, g in sfx_events:
        s = load_audio(os.path.join(ROOT, "assets", "sfx", f"{name}.mp3"))
        s = s / (np.max(np.abs(s)) or 1.0) * g
        i = max(0, int(at * ASR))
        k = min(len(s), n - i)
        sfx[i:i + k] += s[:k]
    if np.max(np.abs(sfx)) > 0:
        sfx *= np.max(np.abs(voice)) / np.max(np.abs(sfx))

    pre = mv * voice + mm * bed + ms * sfx
    pre *= 10 ** ((spec.get("loudness", -13) - lufs(pre[:i_drop])) / 20)
    if spec.get("music"):
        xf = np.clip((tt - (logo_in - 0.03)) / 0.06, 0, 1)
        full = music * (spec.get("music_post", 1.0) * 0.87 / max(1.0, float(np.max(np.abs(music[i_drop:])))))
        mix = pre * (1 - xf) + full * xf
    else:
        mix = pre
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
