#!/usr/bin/env python3
"""Reel 004 'Slow progress is still progress' - 16:9, white/black/red, person cut-out.

Hook: shutter flash + 'ZINDAGI' meter draining to 0 with a beat drop on 'barbaad'.
SFX: click, DSLR shutter, beat, ting, watch tick (no whooshes).
Usage: python3 reel_004_sabr.py scripts/004-sabr-16x9.json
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
        L[i]["next"] = L[i + 1]["start"] if i + 1 < nlines else L[i]["end"] + 0.4

    def trig(i, name, n=1):
        k = 0
        for w in L[i]["words"]:
            if w["word"].strip(PUNCT).lower() == name.lower():
                k += 1
                if k == n:
                    return w["start"]
        raise KeyError(f"{name}#{n} not in line {i}")

    logo_in = words[-1]["end"] + 0.4
    dur = logo_in + 2.4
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

    # "AAJ HI" rubber stamp
    fs = font("ExtraBold", 76)
    sw = int(fs.getlength("AAJ HI")) + 70
    stamp_img = Image.new("RGBA", (sw + 20, 150), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp_img)
    sd.rounded_rectangle([10, 10, sw + 10, 140], 18, outline=RED + (255,), width=8)
    sd.text((10 + sw / 2, 75), "AAJ HI", font=fs, fill=RED + (255,), anchor="mm")
    stamp_img = stamp_img.rotate(7, resample=Image.BICUBIC, expand=True)

    chunks = chunk_words(words)
    cap_spans = []
    for ci, ch in enumerate(chunks):
        s = ch[0]["start"] - 0.05
        e = chunks[ci + 1][0]["start"] - 0.05 if ci + 1 < len(chunks) else ch[-1]["end"] + 0.3
        cap_spans.append((s, min(e, ch[-1]["end"] + 0.6), caption_sprite(ch)))

    # ---------------- timings
    T_card0 = trig(0, "jaldi") - 0.1
    T_move = T_card0 - 0.3
    T_barbaad = trig(0, "barbaad")
    T_waqt_in, T_waqt_out = L[1]["start"] - 0.1, L[4]["start"] - 0.15
    T_zoom_in, T_zoom_out = L[4]["start"] - 0.15, L[5]["start"] - 0.1
    CX = 990

    sfx_events = [
        (0.0, "shutter", 0.75), (0.02, "beat", 0.35),
        (T_card0, "click", 0.5),
        (T_barbaad, "beat", 0.85),
        (T_waqt_in, "click", 0.5), (L[2]["start"], "click", 0.4), (L[3]["start"], "click", 0.4),
        (trig(1, "waqt"), "tick", 0.6), (trig(2, "waqt"), "tick", 0.6), (trig(3, "waqt"), "tick", 0.6),
        (T_zoom_in, "beat", 0.45),
        (trig(4, "sab"), "click", 0.45), (trig(4, "aaj"), "beat", 0.4), (trig(4, "aaj"), "click", 0.5),
        (T_zoom_out + 0.1, "click", 0.5), (trig(5, "still"), "ting", 0.55),
        (L[6]["start"] - 0.1, "click", 0.45), (trig(6, "mat", 1), "click", 0.5),
        (trig(6, "jaldbaazi"), "click", 0.4), (trig(6, "mat", 2), "click", 0.5),
        (logo_in, "beat", 0.7), (logo_in + 0.15, "ting", 0.4),
    ]

    # ---------------- cards
    def card_hook(t):
        w, h = 840, 470
        img, P = card_base(w, h)
        fb = font("Bold", 24)
        pill_w = int(sum(fb.getlength(c) for c in "ALERT") + 3 * 4) + 36
        pill = Image.new("RGBA", (pill_w, 44), (0, 0, 0, 0))
        ImageDraw.Draw(pill).rounded_rectangle([0, 0, pill_w - 1, 43], 22, fill=RED + (255,))
        img.alpha_composite(pill, (P + 56, P + 44))
        put_text(img, P + 56 + 18, P + 54, "ALERT", fb, WHITE, tracking=4)
        f = font("ExtraBold", 70)
        k1 = ease_out((t - trig(0, "jaldi")) / 0.3)
        if k1 > 0:
            put_text(img, P + 56, P + 118, "JALDI PAANE KI", f, INK, a=k1, dx=(1 - k1) * 30)
        k2 = ease_out((t - trig(0, "aadat")) / 0.3)
        if k2 > 0:
            put_text(img, P + 56, P + 198, "AADAT", f, RED, a=k2, dx=(1 - k2) * 30)
        d = ImageDraw.Draw(img)
        d.line([(P + 56, P + 300), (P + w - 56, P + 300)], fill=TRACK + (255,), width=2)
        put_text(img, P + 56, P + 336, "ZINDAGI", font("Bold", 30), GRAY, tracking=5)
        tz, tb = trig(0, "zindagi"), T_barbaad
        v = 100 - 100 * ease_in_out((t - tz) / max(0.3, tb + 0.15 - tz))
        fp = font("ExtraBold", 60)
        txt = f"{int(round(v))}%"
        put_text(img, P + w - 56 - fp.getlength(txt), P + 318, txt, fp, INK if v > 30 else RED)
        d.rounded_rectangle([P + 56, P + 404, P + w - 56, P + 426], 11, fill=TRACK + (255,))
        if v > 0.5:
            d.rounded_rectangle([P + 56, P + 404, P + 56 + max(22, (w - 112) * v / 100), P + 426], 11,
                                fill=RED + (255,))
        return img, P

    def card_waqt(t):
        w, h = 840, 470
        img, P = card_base(w, h)
        put_text(img, P + 56, P + 52, "WAQT LAGTA HAI", font("Bold", 32), RED, tracking=5)
        d = ImageDraw.Draw(img)
        # spinning clock icon
        cx, cy, r = P + w - 86, P + 66, 28
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK + (255,), width=5)
        am = t * 2 * math.pi / 1.2
        ah = t * 2 * math.pi / 14
        d.line([(cx, cy), (cx + 19 * math.sin(am), cy - 19 * math.cos(am))], fill=RED + (255,), width=4)
        d.line([(cx, cy), (cx + 12 * math.sin(ah), cy - 12 * math.cos(ah))], fill=INK + (255,), width=5)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=INK + (255,))
        rows = [("PED", 1), ("PAISA", 2), ("KHUD KO", 3)]
        f = font("ExtraBold", 56)
        for j, (label, li) in enumerate(rows):
            y = P + 135 + j * 108
            k = ease_out((t - (L[li]["start"] - 0.05)) / 0.3)
            if k <= 0:
                continue
            _, th = put_text(img, P + 56, y, label, f, INK, a=k, dx=(1 - k) * 30)
            x0, x1, yb = P + 330, P + w - 56, y + th / 2
            bar = Image.new("RGBA", img.size, (0, 0, 0, 0))
            bd = ImageDraw.Draw(bar)
            bd.rounded_rectangle([x0, yb - 10, x1, yb + 10], 10, fill=TRACK + (255,))
            tw0 = trig(li, "waqt")
            p = clamp01((t - tw0) / max(0.5, T_waqt_out - 0.1 - tw0))
            if p > 0:
                bd.rounded_rectangle([x0, yb - 10, x0 + max(20, (x1 - x0) * p), yb + 10], 10, fill=RED + (255,))
            img.alpha_composite(with_alpha(bar, k))
        return img, P

    def card_expect(t):
        w, h = 660, 380
        img, P = card_base(w, h)
        put_text(img, P + 52, P + 50, "HUM CHAHTE HAIN", font("Bold", 30), GRAY, tracking=5)
        k = ease_out((t - trig(4, "sab")) / 0.3)
        if k > 0:
            put_text(img, P + 52, P + 108, "SAB KUCH", font("ExtraBold", 100), INK, a=k, dx=(1 - k) * 30)
        ka = (t - trig(4, "aaj")) / 0.25
        if ka > 0:
            stamp(img, stamp_img, P + w / 2 + 60, P + 292, ease_out(ka), 1.0 + 0.6 * (1 - ease_out(ka)))
        return img, P

    def card_slow(t):
        w, h = 860, 600
        img, P = card_base(w, h)
        put_text(img, P + 56, P + 52, "SLOW PROGRESS", font("Bold", 32), RED, tracking=5)
        d = ImageDraw.Draw(img)
        left, right, top, bot = P + 56, P + w - 56, P + 120, P + h - 200
        for i in range(4):
            yy = top + i * (bot - top) / 3
            d.line([(left, yy), (right, yy)], fill=(241, 242, 245, 255), width=2)
        steps = 8
        pts = []
        for i in range(steps):
            x0 = left + (right - left) * i / steps
            x1 = left + (right - left) * (i + 1) / steps
            y = bot - 16 - (bot - top - 40) * i / steps
            pts += [(x0, y), (x1, y)]
            if i + 1 < steps:
                pts.append((x1, bot - 16 - (bot - top - 40) * (i + 1) / steps))
        seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
        total = sum(seg)
        k = clamp01((t - (L[5]["start"] + 0.1)) / max(1.0, L[5]["end"] - L[5]["start"] + 0.2))
        target, acc, path = total * k, 0.0, [pts[0]]
        for (a, b), sl in zip(zip(pts, pts[1:]), seg):
            if acc + sl <= target:
                path.append(b)
                acc += sl
            else:
                f_ = (target - acc) / sl if sl else 0
                path.append((a[0] + (b[0] - a[0]) * f_, a[1] + (b[1] - a[1]) * f_))
                break
        if k > 0 and len(path) > 1:
            d.line(path, fill=RED + (255,), width=9, joint="curve")
            ex, ey = path[-1]
            d.ellipse([ex - 13, ey - 13, ex + 13, ey + 13], fill=RED + (255,))
            d.ellipse([ex - 6, ey - 6, ex + 6, ey + 6], fill=WHITE + (255,))
        ts = trig(5, "still")
        ks = ease_out((t - ts) / 0.35)
        if ks > 0:
            f = font("ExtraBold", 66)
            tw, th = put_text(img, left, P + h - 150, "STILL", f, INK, a=ks, dx=(1 - ks) * 30)
            put_text(img, left + tw + 22, P + h - 150, "PROGRESS", f, RED, a=ks, dx=(1 - ks) * 30)
            stamp(img, chk_big, right - 44, P + h - 150 + th / 2, ks, 0.5 + 0.5 * ease_back((t - ts) / 0.45))
        return img, P

    def card_rukna(t):
        w, h = 840, 470
        img, P = card_base(w, h)
        put_text(img, P + 56, P + 52, "BAS", font("Bold", 32), GRAY, tracking=5)
        f = font("ExtraBold", 96)
        d = ImageDraw.Draw(img)
        for j, (label, appear, strike_t) in enumerate([
                ("RUKNA", trig(6, "rukna") - 0.05, trig(6, "mat", 1)),
                ("JALDBAAZI", trig(6, "jaldbaazi") - 0.05, trig(6, "mat", 2))]):
            y = P + 115 + j * 170
            k = ease_out((t - appear) / 0.3)
            if k <= 0:
                continue
            tw, th = put_text(img, P + 56, y, label, f, INK, a=k, dx=(1 - k) * 30)
            ks = ease_out((t - strike_t) / 0.3)
            if ks > 0:
                ym = y + th / 2
                d.rounded_rectangle([P + 48, ym - 6, P + 56 + (tw + 16) * ks, ym + 6], 6, fill=RED + (255,))
                stamp(img, x_big, P + w - 100, ym, ks, 0.6 + 0.4 * ease_back((t - strike_t) / 0.4))
            if j == 0:
                d.line([(P + 56, P + 268), (P + w - 56, P + 268)], fill=TRACK + (255,), width=2)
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

        # person: already there on the shutter flash, small settle, then slides left
        k_move = ease_in_out((t - T_move) / 0.6)
        pcx = 960 + (560 - 960) * k_move
        exit_ = ease_in((t - (logo_in - 0.35)) / 0.5) * 1000
        idle = 5 * math.sin(2 * math.pi * t / 3.4)
        ptop = 112 + exit_ + idle
        settle = 1.06 - 0.06 * ease_out(t / 0.5)
        if ptop < H:
            sp = person if settle < 1.002 else person.resize((int(pw * settle), int(ph * settle)), Image.BICUBIC)
            frame.alpha_composite(sp, (int(pcx - sp.width / 2), int(ptop + ph - sp.height)))

        place_card(frame, *card_hook(t), CX, 260, t, T_card0, T_waqt_in - 0.05)
        if T_waqt_in - 0.05 <= t <= T_waqt_out + 0.35:
            place_card(frame, *card_waqt(t), CX, 260, t, T_waqt_in, T_waqt_out)
        if T_zoom_out <= t <= L[6]["start"] + 0.2:
            place_card(frame, *card_slow(t), CX - 10, 150, t, T_zoom_out + 0.1, L[6]["start"] - 0.15)
        if L[6]["start"] - 0.15 <= t:
            place_card(frame, *card_rukna(t), CX, 260, t, L[6]["start"] - 0.1, logo_in - 0.3)

        # punch-in on the face for "lekin hum chahte hain..."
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
            place_card(frame, *card_expect(t), 1160, 180, t, L[4]["start"] + 0.05, T_zoom_out - 0.1)

        # beat drop on "barbaad": shake + red flash
        db = t - T_barbaad
        if 0 <= db < 0.45:
            amp = 16 * math.exp(-db * 9)
            sx, sy = int(amp * math.sin(db * 95)), int(amp * math.cos(db * 77))
            shaken = Image.new("RGBA", (W, H), WHITE + (255,))
            shaken.alpha_composite(frame, (sx, sy))
            frame = Image.blend(shaken, Image.new("RGBA", (W, H), RED + (255,)), 0.16 * math.exp(-db * 8))

        # black end card with the white logo
        if t >= logo_in - 0.2:
            kb = ease_in_out((t - (logo_in - 0.2)) / 0.35)
            frame = Image.blend(frame, Image.new("RGBA", (W, H), (0, 0, 0, 255)), kb)
            k = (t - (logo_in + 0.05)) / 0.7
            if k > 0:
                stamp(frame, logo, W / 2, H / 2, ease_out(k), 0.92 + 0.08 * ease_out(k))

        for s, e, sp in cap_spans:
            if s <= t < e:
                k = (t - s) / 0.12
                a = ease_out(k) * (1 - ease_out((t - (e - 0.06)) / 0.06))
                stamp(frame, sp, W / 2, H - 100, a, 0.94 + 0.06 * ease_back(k))

        # shutter flash at the very start
        if t < 0.4:
            frame = Image.blend(frame, Image.new("RGBA", (W, H), WHITE + (255,)), 1 - ease_out(t / 0.4))
        if t > dur - 0.3:
            frame = Image.blend(frame, Image.new("RGBA", (W, H), (0, 0, 0, 255)), clamp01((t - (dur - 0.3)) / 0.3))
        enc.stdin.write(frame.convert("RGB").tobytes())
        if fi % 120 == 0:
            print(f"frame {fi}/{nframes}", flush=True)
    enc.stdin.close()
    enc.wait()

    # ---------------- audio: voice + SFX, voice-forward mastering
    final = os.path.join(bdir, f"{spec['id']}.mp4")
    ASR = 48000

    def load(path):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(ASR),
                              "pipe:1"], capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.float32).copy()

    mix = np.zeros(int(dur * ASR) + ASR, np.float32)
    v = load(os.path.join(adir, "voice.wav"))
    mix[:len(v)] += v
    cache = {}
    for at, name, gain in sfx_events:
        if name not in cache:
            s = load(os.path.join(ROOT, "assets", "sfx", f"{name}.mp3"))
            cache[name] = s / (np.max(np.abs(s)) or 1.0)
        s = cache[name] * gain * spec.get("sfx_gain", 0.6)
        i = max(0, int(at * ASR))
        n = min(len(s), len(mix) - i)
        mix[i:i + n] += s[:n]
    mix = mix[:int(dur * ASR)]
    mix /= max(1.0, float(np.max(np.abs(mix))) / 0.95)
    raw = os.path.join(bdir, "mix.f32")
    mix.tofile(raw)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-f", "f32le", "-ar", str(ASR), "-ac", "1",
                    "-i", raw, "-filter_complex",
                    "[1:a]acompressor=threshold=-24dB:ratio=3:attack=4:release=80:makeup=2,"
                    "loudnorm=I=-10:TP=-0.5:LRA=6,alimiter=limit=0.9:attack=2:release=40:level=disabled[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-shortest", "-movflags", "+faststart", final], check=True)
    os.remove(raw)
    os.remove(out)
    print("done ->", final)


if __name__ == "__main__":
    main(sys.argv[1])
