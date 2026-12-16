#!/usr/bin/env python3
"""Spec-driven 16:9 explainer reel in the look of reels 008/009: white background, person cut-out,
animated cards, CAPS captions (black + red), quiet music bed under the voice, full music on the
black AJEX end card.

Every reel has 6 script lines and the same shape:
  line 0  "versus" card   (an old idea struck out, the new idea in red)
  line 1  card of any type below
  line 2  card of any type below
  line 3  close-up: camera punch-in on the face, a card that strikes a word and shows a red pill
  line 4  final card (header h4), its curve starts drawing
  line 5  final card (header h5, red) with check chips popping on words of line 5

Card types for lines 1-2 (fields in the spec's "cards" list):
  versus     header, old, strike, new, new_at, mark ("check" | "alert"), in_at
  meter      header, from, to, kind, prefix, suffix, start, end, bar, footer, footer_at
  dots       header, n, from, to, pattern ("f" fill | "x" cross | "c" check, one char or one per dot),
             value {start, add | mult, kind}, bar, footer, footer_at, tag {text, at}
  chart      header, path (rise | fall | rise_then_fall | compound), color, split {x, at},
             markers [{at, label}], footer, footer_at
  checklist  header, rows [[label, value, word]], footer, footer_at
Footers are [[text, color], ...]; text may use {v} (formatted value), {n} (dots shown), {x} (crosses).
Triggers ("strike", "at", ...) are caption words of that card's line.

Usage: python3 reel_auto.py scripts/0NN-<name>.json   (voice first: python3 make_voice.py <same spec>)
"""
import json
import math
import os
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

from make_explainer import (FPS, GRAY, H, INK, LIGHT, MUTED, PUNCT, RED, ROOT, WHITE, W, caption_sprite,
                            card_base, chunk_words, circle_sprite, clamp01, ease_back, ease_in, ease_in_out,
                            ease_out, font, make_bg, marquee_strip, place_card, put_text, stamp, with_alpha)
from reel_005_limit import ASR, load_audio, lufs
from reel_008_trading import GRID, RULE, alert_sprite, chip_sprite, dashed, strike

COLORS = {"ink": INK, "red": RED, "gray": GRAY, "muted": MUTED}


def inr(n):
    """Indian digit grouping: 142576 -> 1,42,576."""
    s = str(abs(int(round(n))))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts + [tail])


def fmt_value(v, kind="int", prefix="", suffix=""):
    if kind == "inr":
        body = "₹" + inr(v)
    elif kind == "inr_neg":
        body = "-₹" + inr(v)
    elif kind == "inr_signed":
        body = ("+" if v >= 0 else "-") + "\u20b9" + inr(v)
    elif kind == "pct":
        body = f"{v:.0f}%"
    elif kind == "x":
        body = f"{v:.1f}X"
    else:
        body = f"{int(round(v)):,}"
    return prefix + body + suffix


def fit(txt, weight, size, max_w):
    f = font(weight, size)
    while f.getlength(txt) > max_w and size > 36:
        size -= 2
        f = font(weight, size)
    return f


_rng = random.Random(5)
_noise = [_rng.uniform(-1, 1) for _ in range(41)]


def noise(x):
    j = clamp01(x) * 40
    i = min(int(j), 39)
    return _noise[i] + (_noise[i + 1] - _noise[i]) * (j - i)


PATHS = {
    "rise": lambda x: 0.12 + 0.05 * math.sin(16 * x) * (1 - x) + 0.78 * x ** 2.3,
    "fall": lambda x: 0.86 - 0.74 * x + 0.04 * noise(x),
    "rise_then_fall": lambda x: (0.12 + 0.78 * (x / 0.55) ** 1.7 if x < 0.55
                                 else 0.9 - 0.8 * ((x - 0.55) / 0.45) ** 1.1) + 0.025 * noise(x),
    "compound": lambda x: 0.08 + 0.84 * (math.exp(2.6 * x) - 1) / (math.exp(2.6) - 1) + 0.015 * noise(x),
}


def karaoke_sprite(chunk, active):
    """Caption pill where words up to `active` are lit (black / red) and the rest wait in light gray."""
    from PIL import ImageFilter
    f = font("ExtraBold", 54)
    parts = []
    for i, w in enumerate(chunk):
        col = (RED if w["hl"] else INK) if i <= active else (196, 199, 205)
        parts.append((w["word"].strip(PUNCT).upper(), col))
    space = f.getlength(" ")
    tw = sum(f.getlength(p) for p, _ in parts) + space * (len(parts) - 1)
    asc, desc = f.getmetrics()
    px, py, P = 36, 20, 50
    pw, ph = int(tw + 2 * px), int(asc + desc + 2 * py - 10)
    img = Image.new("RGBA", (pw + 2 * P, ph + 2 * P), (15, 18, 30, 0))
    sh = Image.new("L", img.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle([P, P + 10, P + pw, P + ph + 10], 24, fill=50)
    img.putalpha(sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([P, P, P + pw, P + ph], 24, fill=WHITE + (255,), outline=(232, 233, 236, 255), width=2)
    x = P + px
    for p, c in parts:
        d.text((x, P + py - 5), p, font=f, fill=c + (255,))
        x += f.getlength(p) + space
    return img


def main(spec_path):
    spec = json.load(open(spec_path))
    adir = os.path.join(ROOT, "build", spec["audio_from"])
    bdir = os.path.join(ROOT, "build", spec["id"])
    os.makedirs(bdir, exist_ok=True)
    words = json.load(open(os.path.join(adir, "words.json")))["words"]
    nlines = max(w["line"] for w in words) + 1
    assert nlines == 6, "reel_auto expects 6 script lines"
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
        raise KeyError(f"{name!r} not in line {i}: {[w['word'] for w in L[i]['words']]}")

    cards = spec["cards"]
    logo_in = words[-1]["end"] + 0.7
    dur = logo_in + spec.get("logo_hold", 2.6)
    premium = spec.get("premium", False)
    fps = 60 if premium else FPS
    nframes = int(math.ceil(dur * fps))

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
    if premium:
        fb = font("ExtraBold", 26)
        btxt = spec.get("badge", "AJEX · TRADING RULES")
        bw = int(fb.getlength(btxt)) + 76
        badge = Image.new("RGBA", (bw, 56), (0, 0, 0, 0))
        bd = ImageDraw.Draw(badge)
        bd.rounded_rectangle([0, 0, bw - 1, 55], 28, fill=INK + (235,))
        bd.ellipse([22, 20, 38, 36], fill=RED + (255,))
        bd.text((52, 28), btxt, font=fb, fill=WHITE + (255,), anchor="lm")
        fe = font("Bold", 28)
        etxt = spec.get("end_line", "FOLLOW FOR DAILY TRADING RULES")
        end_line = Image.new("RGBA", (int(fe.getlength(etxt)) + 6 * len(etxt) + 20, 50), (0, 0, 0, 0))
        put_text(end_line, 10, 10, etxt, fe, (170, 172, 180), tracking=6)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        rr = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        vignette = (1 - 0.10 * np.clip(rr - 0.55, 0, None) ** 1.6)[..., None]
        grng = np.random.default_rng(3)
        grains = [grng.normal(0, 3.2, (H, W, 1)).astype(np.float32) for _ in range(6)]
    mq_bottom, mq_bottom_w = marquee_strip(spec.get("brand", "AJEX"), 210, (246, 196, 198), outline=True)

    x_big = circle_sprite(44, outline=LIGHT, width=4, mark="x", mark_color=MUTED)
    marks = {"check": circle_sprite(44, fill=RED, mark="check"), "alert": alert_sprite(44)}
    chk_small = circle_sprite(18, fill=RED, mark="check")
    chk_mid = circle_sprite(26, fill=RED, mark="check")
    marker_dot = circle_sprite(16, fill=RED)
    _dot_cache = {}

    def dot_sprites(r, style):
        key = (r, style)
        if key not in _dot_cache:
            off = circle_sprite(r, outline=LIGHT, width=4)
            on = {"f": circle_sprite(r, fill=RED), "x": circle_sprite(r, fill=RED, mark="x"),
                  "c": circle_sprite(r, fill=INK, mark="check")}[style]
            _dot_cache[key] = (off, on)
        return _dot_cache[key]

    fin = cards[4]
    chips5 = [(chip_sprite(label, chk_small), trig(5, word)) for label, word in fin["chips"]]

    chunks = chunk_words(words)
    cap_spans = []
    for ci, ch in enumerate(chunks):
        s = ch[0]["start"] - 0.05
        e = chunks[ci + 1][0]["start"] - 0.05 if ci + 1 < len(chunks) else ch[-1]["end"] + 0.45
        sprites = [karaoke_sprite(ch, k) for k in range(len(ch))] if premium else [caption_sprite(ch)]
        cap_spans.append((s, min(e, ch[-1]["end"] + 0.7), sprites, [w["start"] for w in ch]))

    # timings
    c0 = cards[0]
    t_cardA = trig(0, c0["in_at"]) if c0.get("in_at") else L[0]["words"][min(2, len(L[0]["words"]) - 1)]["start"]
    T_move = max(0.9, t_cardA - 0.25)
    t_cardA = max(t_cardA, T_move + 0.25)
    c3 = cards[3]
    t_pill = trig(3, c3.get("pill_at", c3["strike_at"]))
    T_zoom_in = L[3]["start"] - 0.15
    T_zoom_out = max(L[4]["start"] - 0.1, t_pill + 0.8)  # keep the pill readable

    sfx_events = [(at, "whoosh", 0.12) for at in (T_move, t_cardA - 0.05, L[1]["start"] - 0.2,
                                                   L[2]["start"] - 0.2, T_zoom_out)]
    sfx_events.append((logo_in, "logo", 0.3))
    CX = 990

    def section(t):
        for i in range(nlines):
            if t < L[i]["next"] - 0.1:
                return i
        return nlines if t >= logo_in - 0.2 else nlines - 1

    # ------------------------------------------------------------------ card pieces
    def footer(img, P, w, parts, a, subs=None):
        if a <= 0:
            return
        parts = [(txt.format(**(subs or {})), COLORS[col]) for txt, col in parts]
        full = "  ".join(p for p, _ in parts)
        f = fit(full, "ExtraBold", 64, w - 112)
        x = P + 56
        y = P + 366 + (64 - f.size) * 0.5
        for txt, col in parts:
            pw_, _ = put_text(img, x, y, txt, f, col, a=a)
            x += pw_ + 22

    def rule(img, P, w, y=340):
        ImageDraw.Draw(img).line([(P + 56, P + y), (P + w - 56, P + y)], fill=RULE + (255,), width=2)

    def header(img, P, text, color=GRAY, size=30):
        put_text(img, P + 56, P + 52, text, font("Bold", size), color, tracking=4)

    def bar(img, P, w, frac, color, y=238, bh=38):
        d = ImageDraw.Draw(img)
        left, right = P + 56, P + w - 56
        d.rounded_rectangle([left, P + y, right, P + y + bh], bh // 2, fill=GRID + (255,))
        if frac > 0:
            d.rounded_rectangle([left, P + y, left + max(bh, (right - left) * clamp01(frac)), P + y + bh],
                                bh // 2, fill=color + (255,))

    def card_versus(c, li, t):
        w, h = 840, 470
        img, P = card_base(w, h)
        header(img, P, c["header"])
        f1 = fit(c["old"], "ExtraBold", 96, w - 112 - 130)
        y1 = P + 125 + (96 - f1.size) * 0.45
        tw, th = put_text(img, P + 56, y1, c["old"], f1, MUTED)
        ts = trig(li, c["strike"])
        strike(img, P + 44, y1 + th / 2, tw + 18, ease_out((t - ts) / 0.35))
        stamp(img, x_big, P + w - 90, P + 125 + 36, ease_out((t - ts) / 0.3), 0.6 + 0.4 * ease_back((t - ts) / 0.4))
        rule(img, P, w, 272)
        tn = trig(li, c["new_at"])
        k2 = ease_out((t - tn) / 0.35)
        if k2 > 0:
            f2 = fit(c["new"], "ExtraBold", 96, w - 112 - 130)
            put_text(img, P + 56, P + 318 + (96 - f2.size) * 0.45, c["new"], f2, RED, a=k2, dx=(1 - k2) * 30)
            stamp(img, marks[c.get("mark", "check")], P + w - 90, P + 318 + 36, k2,
                  0.5 + 0.5 * ease_back((t - tn) / 0.45))
        return img, P

    def card_meter(c, li, t):
        w, h = 840, 470
        img, P = card_base(w, h)
        header(img, P, c["header"], RED if c.get("header_red") else GRAY)
        t0, t1 = trig(li, c["start"]), trig(li, c["end"])
        k = ease_in_out((t - t0) / max(0.5, t1 - t0))
        v = c["from"] + (c["to"] - c["from"]) * k
        txt = fmt_value(v, c.get("kind", "int"), c.get("prefix", ""), c.get("suffix", ""))
        col = COLORS[c.get("color", "ink")]
        put_text(img, P + 56, P + 106, txt, fit(txt, "ExtraBold", 80, w - 112), col)
        if c.get("bar", True):
            bar(img, P, w, 0.04 + 0.96 * k, col if col == RED else (205, 208, 214))
        rule(img, P, w)
        fa = trig(li, c["footer_at"]) if c.get("footer_at") else t0
        footer(img, P, w, c["footer"], ease_out((t - fa) / 0.3), {"v": txt})
        return img, P

    def card_dots(c, li, t):
        w, h = 840, 470
        img, P = card_base(w, h)
        header(img, P, c["header"])
        n = c["n"]
        t0, t1 = trig(li, c["from"]), trig(li, c["to"])
        times = [t0 + i * (t1 - t0) / max(1, n - 1) for i in range(n)]
        pattern = c.get("pattern", "f")
        pattern = pattern * n if len(pattern) == 1 else pattern
        left, right = P + 56 + 30, P + w - 56 - 30
        step = (right - left) / max(1, n - 1)
        r = int(min(26, step * 0.4))
        shown, crosses = 0, 0
        for i, ti in enumerate(times):
            off, on = dot_sprites(r, pattern[i])
            cx = left + i * step
            stamp(img, off, cx, P + 160)
            if t >= ti:
                shown += 1
                crosses += pattern[i] == "x"
                k = (t - ti) / 0.3
                stamp(img, on, cx, P + 160, ease_out(k), 0.4 + 0.6 * ease_back(k))
        subs = {"n": shown, "x": crosses, "v": ""}
        val = c.get("value")
        if val:
            if "per" in val:  # value per dot style, e.g. win +3000 / loss -1000
                v = val.get("start", 0) + sum(val["per"][pattern[i]] for i in range(shown))
            elif "mult" in val:
                v = val["start"] * val["mult"] ** shown
            else:
                v = val["start"] + val.get("add", 0) * shown
            subs["v"] = fmt_value(v, val.get("kind", "int"), val.get("prefix", ""), val.get("suffix", ""))
            if c.get("bar"):
                lo, hi = val.get("bar_range", [0, max(v, val["start"]) or 1])
                bar(img, P, w, (v - lo) / (hi - lo), INK)
        rule(img, P, w)
        fa = trig(li, c["footer_at"]) if c.get("footer_at") else t0 - 0.1
        footer(img, P, w, c["footer"], 1.0 if t >= fa else 0, subs)
        tag = c.get("tag")
        if tag:
            tg = trig(li, tag["at"])
            kg = ease_out((t - tg) / 0.35)
            if kg > 0:
                fg = font("ExtraBold", 34)
                put_text(img, P + w - 56 - 70 - fg.getlength(tag["text"]), P + 44, tag["text"], fg, INK, a=kg)
                stamp(img, chk_mid, P + w - 56 - 26, P + 64, kg, 0.5 + 0.5 * ease_back((t - tg) / 0.45))
        return img, P

    def card_chart(c, li, t):
        w, h = 840, 470
        img, P = card_base(w, h)
        header(img, P, c["header"], COLORS[c.get("header_color", "red")], 32)
        d = ImageDraw.Draw(img)
        left, right, top, bot = P + 56, P + w - 56, P + 120, P + 318
        for i in range(3):
            yy = top + i * (bot - top) / 2
            d.line([(left, yy), (right, yy)], fill=GRID + (255,), width=2)
        fn = PATHS[c["path"]]

        def pt(x):
            return left + (right - left) * x, bot - (bot - top) * fn(x)

        t0, t1 = L[li]["start"] - 0.1, L[li]["end"] + 0.2
        sp = c.get("split")

        def prog(tt):
            if sp:
                ts = trig(li, sp["at"])
                if tt < ts:
                    return sp["x"] * ease_out((tt - t0) / max(0.3, ts - t0))
                return sp["x"] + (1 - sp["x"]) * ease_in_out((tt - ts - 0.1) / 0.75)
            return ease_in_out((tt - t0) / (t1 - t0))

        kc = prog(t)
        n = 80
        pts = [pt(i / n) for i in range(int(n * kc) + 1)]
        col = COLORS[c.get("color", "ink")]
        if len(pts) > 1:
            d.line(pts, fill=col + (255,), width=8, joint="curve")
            ex, ey = pts[-1]
            d.ellipse([ex - 12, ey - 12, ex + 12, ey + 12], fill=col + (255,))
            d.ellipse([ex - 5, ey - 5, ex + 5, ey + 5], fill=WHITE + (255,))
        fm = font("ExtraBold", 28)
        for m in c.get("markers", []):
            tm = trig(li, m["at"])
            if t >= tm:
                k = (t - tm) / 0.35
                mx, my = pt(max(0.0, prog(tm)))
                stamp(img, marker_dot, mx, my, ease_out(k), 0.4 + 0.6 * ease_back(k))
                lw_ = fm.getlength(m["label"])
                if my - 60 > top - 30:  # room above the point
                    lx, ly = min(max(mx - lw_ / 2, left), right - lw_), my - 60
                else:  # point at the top of the chart: label to its left
                    lx, ly = max(left, mx - lw_ - 30), my - 16
                put_text(img, lx, ly, m["label"], fm, RED, a=ease_out(k))
        rule(img, P, w)
        fa = trig(li, c["footer_at"]) if c.get("footer_at") else L[li]["start"]
        footer(img, P, w, c["footer"], ease_out((t - fa) / 0.3))
        return img, P

    def card_checklist(c, li, t):
        w, h = 840, 470
        img, P = card_base(w, h)
        header(img, P, c["header"])
        d = ImageDraw.Draw(img)
        fl, fv = font("Bold", 34), font("ExtraBold", 40)
        for j, (label, value, word) in enumerate(c["rows"]):
            y = P + 112 + j * 72
            tw_ = trig(li, word)
            k = ease_out((t - tw_) / 0.3)
            put_text(img, P + 56, y, label, fl, INK if k > 0 else MUTED, tracking=2)
            if k > 0:
                put_text(img, P + 330, y - 4, value, fv, INK, a=k, dx=(1 - k) * 20)
                stamp(img, chk_mid, P + w - 56 - 26, y + 18, k, 0.5 + 0.5 * ease_back((t - tw_) / 0.4))
            if j < len(c["rows"]) - 1:
                d.line([(P + 56, y + 56), (P + w - 56, y + 56)], fill=GRID + (255,), width=2)
        rule(img, P, w)
        fa = trig(li, c["footer_at"]) if c.get("footer_at") else L[li]["end"]
        footer(img, P, w, c["footer"], ease_out((t - fa) / 0.3))
        return img, P

    builders = {"versus": card_versus, "meter": card_meter, "dots": card_dots, "chart": card_chart,
                "checklist": card_checklist}

    def card_closeup(t):
        w, h = 760, 330
        img, P = card_base(w, h)
        put_text(img, P + 50, P + 48, c3["header"], font("Bold", 30), GRAY, tracking=4)
        f = fit(c3["big"], "ExtraBold", 84, w - 110)
        tb = trig(3, c3["big_at"])
        kr = ease_out((t - tb) / 0.3)
        tw, th = 0, 0
        if kr > 0:
            tw, th = put_text(img, P + 50, P + 104 + (84 - f.size) * 0.4, c3["big"], f, INK, a=kr, dx=(1 - kr) * 30)
        ts = trig(3, c3["strike_at"])
        strike(img, P + 40, P + 104 + (84 - f.size) * 0.4 + th / 2, tw + 22, ease_out((t - ts) / 0.3))
        km = ease_out((t - t_pill) / 0.3)
        if km > 0:
            fp = font("ExtraBold", 40)
            pw_ = int(fp.getlength(c3["pill"])) + 64
            pill = Image.new("RGBA", (pw_, 76), (0, 0, 0, 0))
            pd = ImageDraw.Draw(pill)
            pd.rounded_rectangle([0, 0, pw_ - 1, 75], 38, fill=RED + (255,))
            pd.text((pw_ / 2, 38), c3["pill"], font=fp, fill=WHITE + (255,), anchor="mm")
            stamp(img, pill, P + 50 + pw_ / 2, P + 250, km, 0.6 + 0.4 * ease_back((t - t_pill) / 0.4))
        return img, P

    # final curve
    rng3 = random.Random(spec.get("seed", 9))
    curve = fin.get("curve", "equity")
    if curve == "equity":
        steps = [0.0]
        for _ in range(60):
            steps.append(steps[-1] + (0.035 if rng3.random() < 0.62 else -0.018))
        smax = max(steps)
        cvals = [max(0.0, v / smax) for v in steps]
    elif curve == "compound":
        cvals = [(math.exp(3.0 * i / 60) - 1) / (math.exp(3.0) - 1) + 0.012 * rng3.uniform(-1, 1) for i in range(61)]
        cvals = [max(0.0, v) for v in cvals]
    else:
        raise ValueError(curve)
    top = fin.get("top", {"from": 0, "to": 48, "kind": "pct", "prefix": "+"})

    def card_final(t):
        w, h = 860, 640
        img, P = card_base(w, h)
        is5 = t >= L[5]["start"] - 0.05
        put_text(img, P + 56, P + 52, fin["h5"] if is5 else fin["h4"], font("Bold", 32), RED if is5 else GRAY,
                 tracking=5)
        d = ImageDraw.Draw(img)
        left, right, top_, bot = P + 56, P + w - 56, P + 150, P + h - 170
        for i in range(4):
            yy = top_ + i * (bot - top_) / 3
            d.line([(left, yy), (right, yy)], fill=GRID + (255,), width=2)
        if fin.get("floor"):
            dashed(d, left, right, bot - 6, RED + (150,), width=3)
            fl = font("Bold", 22)
            put_text(img, right - fl.getlength(fin["floor"]) - 2, bot - 38, fin["floor"], fl, RED, tracking=2)
        t0 = T_zoom_out + 0.2
        kc = ease_in_out((t - t0) / max(1.5, L[5]["end"] - t0))
        if kc > 0:
            n = len(cvals) - 1
            pts = [(left + (right - left) * i / n, bot - 40 - (bot - top_ - 60) * cvals[i])
                   for i in range(int(n * kc) + 1)]
            if len(pts) > 1:
                d.line(pts, fill=RED + (255,), width=9, joint="curve")
                ex, ey = pts[-1]
                d.ellipse([ex - 13, ey - 13, ex + 13, ey + 13], fill=RED + (255,))
                d.ellipse([ex - 6, ey - 6, ex + 6, ey + 6], fill=WHITE + (255,))
            v = top["from"] + (top["to"] - top["from"]) * kc  # ends exactly on "to"
            val = fmt_value(v, top.get("kind", "pct"), top.get("prefix", ""), top.get("suffix", ""))
            f = font("ExtraBold", 72)
            put_text(img, right - f.getlength(val) - 6, P + 40, val, f, INK)
        x = left
        for chip, tc in chips5:
            kk = (t - tc) / 0.35
            if kk > 0:
                stamp(img, chip, x + chip.width / 2, P + h - 98, ease_out(kk), 0.7 + 0.3 * ease_back(kk))
            x += chip.width + 14
        return img, P

    # sanity: every trigger word exists before rendering anything
    for li in (0, 1, 2):
        c = cards[li]
        img_t = L[li]["end"]
        builders[c["type"]](c, li, img_t)
    card_closeup(L[3]["end"])
    card_final(L[5]["end"])
    if sum(ch.width + 14 for ch, _ in chips5) - 14 > 748:
        sys.exit("final chips too wide")

    # ------------------------------------------------------------------ render
    out = os.path.join(bdir, f"{spec['id']}-video.mp4")
    only = os.environ.get("ONLY_T")
    times = [float(x) for x in only.split(",")] if only else [fi / fps for fi in range(nframes)]
    enc = None if only else subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
         "-i", "pipe:0", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out],
        stdin=subprocess.PIPE)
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

        if t <= L[1]["start"] + 0.2:
            place_card(frame, *card_versus(c0, 0, t), CX, 260, t, t_cardA - 0.1, L[1]["start"] - 0.2)
        if L[1]["start"] - 0.25 <= t <= L[2]["start"] + 0.2:
            place_card(frame, *builders[cards[1]["type"]](cards[1], 1, t), CX, 260, t, L[1]["start"] - 0.1,
                       L[2]["start"] - 0.2)
        if L[2]["start"] - 0.25 <= t <= L[3]["start"] + 0.3:
            place_card(frame, *builders[cards[2]["type"]](cards[2], 2, t), CX, 260, t, L[2]["start"] - 0.1,
                       T_zoom_in)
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
            place_card(frame, *card_closeup(t), 1090, 190, t, L[3]["start"] + 0.15, T_zoom_out - 0.1)

        if t >= logo_in - 0.2:
            kb = ease_in_out((t - (logo_in - 0.2)) / 0.45)
            frame = Image.blend(frame, Image.new("RGBA", (W, H), (0, 0, 0, 255)), kb)
            k = (t - (logo_in + 0.15)) / 0.8
            if k > 0:
                stamp(frame, logo, W / 2, H / 2, ease_out(k), 0.94 + 0.06 * ease_out(k))

        if premium:  # slow, constant push-in on the whole scene (UI on top stays sharp)
            zp = 1 + 0.035 * clamp01(t / dur)
            cw, ch = W / zp, H / zp
            frame = frame.crop((int((W - cw) / 2), int((H - ch) / 2), int((W + cw) / 2), int((H + ch) / 2))
                               ).resize((W, H), Image.BICUBIC)
            if t >= logo_in + 0.6:
                ke = ease_out((t - (logo_in + 0.6)) / 0.6)
                stamp(frame, end_line, W / 2, H / 2 + logo.height / 2 + 70, ke)

        for s, e, sps, starts in cap_spans:
            if s <= t < e:
                k = (t - s) / 0.14
                a = ease_out(k) * (1 - ease_out((t - (e - 0.08)) / 0.08))
                ai = max(0, sum(1 for st in starts if st <= t + 0.03) - 1)
                stamp(frame, sps[min(ai, len(sps) - 1)], W / 2, H - 100, a, 0.94 + 0.06 * ease_back(k))

        if premium:
            kb_ = ease_out((t - 0.5) / 0.5) * (1 - ease_out((t - (logo_in - 0.3)) / 0.3))
            if kb_ > 0:
                frame.alpha_composite(with_alpha(badge, kb_), (52, 44))
            pb = clamp01(t / (logo_in - 0.2)) * (1 - ease_out((t - (logo_in - 0.3)) / 0.3))
            if pb > 0:
                ImageDraw.Draw(frame).rectangle([0, H - 7, int(W * clamp01(t / (logo_in - 0.2))), H],
                                                fill=RED + (int(255 * min(1.0, pb * 4)),))

        ef = spec.get("end_fade", 0.3)
        if t > dur - ef:
            frame = Image.blend(frame, Image.new("RGBA", (W, H), (0, 0, 0, 255)), clamp01((t - (dur - ef)) / ef))
        if only:
            frame.convert("RGB").save(os.path.join(bdir, f"frame_{t:05.2f}.png"))
            continue
        if premium:  # film grain + soft vignette
            arr = np.asarray(frame.convert("RGB"), np.float32)
            arr = arr * vignette + grains[fi % len(grains)]
            enc.stdin.write(arr.clip(0, 255).astype(np.uint8).tobytes())
        else:
            enc.stdin.write(frame.convert("RGB").tobytes())
        if fi % 150 == 0:
            print(f"frame {fi}/{nframes}", flush=True)
    if only:
        return
    enc.stdin.close()
    enc.wait()

    # ------------------------------------------------------------------ audio (same mix as reel 008/009)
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
    if premium:  # duck the music bed under the voice, let it breathe in the gaps
        win = int(0.05 * ASR)
        env = np.sqrt(np.convolve(voice ** 2, np.ones(win) / win, mode="same"))
        env /= (np.percentile(env[env > 1e-4], 90) if np.any(env > 1e-4) else 1.0)
        env = np.clip(env, 0, 1)
        sm = np.zeros_like(env)
        a_up, a_dn = math.exp(-1 / (0.01 * ASR)), math.exp(-1 / (0.25 * ASR))
        acc = 0.0
        for i in range(0, n, 48):  # envelope follower at 1 kHz, then upsample
            x = float(env[i])
            acc = x + (acc - x) * (a_up if x > acc else a_dn) ** 48
            sm[i:i + 48] = acc
        bed = bed * (1 - 0.5 * sm) * 1.35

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
    xf = np.clip((tt - (logo_in - 0.03)) / 0.06, 0, 1)
    full = music * (spec.get("music_post", 1.0) * 0.87 / max(1.0, float(np.max(np.abs(music[i_drop:])))))
    mix = pre * (1 - xf) + full * xf
    mix *= np.clip((dur - tt) / spec.get("end_fade", 0.3), 0, 1)
    raw = os.path.join(bdir, "mix.f32")
    mix.astype(np.float32).tofile(raw)
    final = os.path.join(bdir, f"{spec['id']}.mp4")
    # stereo output: some phones/apps play a mono AAC track badly (one side only or muted)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-f", "f32le", "-ar", str(ASR), "-ac", "1",
                    "-i", raw, "-filter_complex",
                    f"[1:a]alimiter=limit={spec.get('limit', 0.87)}:attack=1:release=50:level=disabled,"
                    "pan=stereo|c0=c0|c1=c0[a]", "-ac", "2",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-ar", "48000", "-shortest", "-movflags", "+faststart", final], check=True)
    os.remove(raw)
    os.remove(out)
    print("done ->", final)
    if not os.environ.get("SKIP_VOICE_CHECK"):
        from check_voice import check
        ok, ratio, text = check(spec, final)
        print(f"voice check {'OK' if ok else 'FAILED'} ({ratio:.2f}): {text}")
        if not ok:
            sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1])
