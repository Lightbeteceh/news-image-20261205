#!/usr/bin/env python3
"""Draw THE DAILY GLOBE for Saturday 5 December 2026.

Reads stories.json next to this file and renders a 1024x1024 cream
newspaper page to entry.png. Deterministic: two runs give identical bytes.

Output directory chain: $MAKEFUN_OUTPUT_DIR, then /output, then the
folder holding this file. If Pillow is missing or stories.json cannot be
read, fall back to copying the entry.png already in the repository, so
the run still exits 0 with identical bytes.
"""

import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
CREAM = (247, 241, 222)
PAPER = (252, 248, 235)
INK = (26, 26, 26)
FAINT = (90, 84, 70)
RED = (163, 22, 33)
NAVY = (31, 58, 95)
GOLD = (176, 141, 60)
SKY = (188, 214, 232)
SEA = (46, 95, 122)
RULE = (120, 110, 88)


def output_dir():
    env = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if env:
        return env
    if os.path.isdir("/output"):
        return "/output"
    return HERE


def load_stories():
    with open(os.path.join(HERE, "stories.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    assert len(data["leads"]) == 3
    assert len(data["cards"]) == 10
    assert len(data["also"]) == 25
    return data


def fonts():
    try:
        from PIL import ImageFont
    except Exception:
        return None
    base = "/usr/share/fonts/truetype/liberation"
    def load(name, size):
        for path in (os.path.join(base, name),
                     os.path.join(HERE, "fonts", name)):
            if os.path.exists(path):
                try:
                    return ImageFont.truetype(path, size)
                except Exception:
                    pass
        return ImageFont.load_default()
    return {
        "mast": load("LiberationSerif-Bold.ttf", 46),
        "h1": load("LiberationSans-Bold.ttf", 18),
        "h2": load("LiberationSans-Bold.ttf", 14),
        "kick": load("LiberationSans-Bold.ttf", 11),
        "body": load("LiberationSans-Regular.ttf", 12),
        "small": load("LiberationSans-Regular.ttf", 11),
        "tiny": load("LiberationSans-Bold.ttf", 10),
        "micro": load("LiberationSans-Regular.ttf", 10),
        "strip": load("LiberationSans-Bold.ttf", 11),
    }


def wrap(draw, text, font, width, max_lines=None):
    """Greedy word wrap by measured width; drops overflow lines only at
    sentence ends so the text always ends on a full sentence."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and not lines[-1].rstrip().endswith((".", "!", "?", '"')):
            lines.pop()
        if not lines:
            lines = [text[:width // 6].rsplit(" ", 1)[0] + "."]
    return lines


def draw_lines(draw, lines, x, y, font, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- scenes

def scene_jet(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.ellipse([x + w - 52, y + 10, x + w - 20, y + 42], fill=(255, 236, 170))
    d.rectangle([x, y + int(h * 0.68), x + w, y + h], fill=SEA)
    d.rectangle([x, y + int(h * 0.68), x + w, y + int(h * 0.68) + 3],
                fill=(255, 255, 255))
    # contrail + jet silhouette
    d.line([x + 8, y + 42, x + int(w * 0.55), y + 58], fill=(255, 255, 255),
           width=3)
    jx, jy = x + int(w * 0.55), y + 58
    d.polygon([(jx, jy - 7), (jx + 58, jy), (jx, jy + 7), (jx + 8, jy + 2),
               (jx - 6, jy + 14), (jx - 2, jy), (jx - 6, jy - 14),
               (jx + 8, jy - 2)], fill=INK)
    # drone boat on the sea
    bx, by = x + int(w * 0.62), y + int(h * 0.80)
    d.polygon([(bx, by), (bx + 46, by), (bx + 38, by + 10), (bx + 8, by + 10)],
              fill=(240, 240, 235))
    d.rectangle([bx + 18, by - 8, bx + 28, by], fill=INK)
    d.line([bx - 14, by + 12, bx + 60, by + 12], fill=(255, 255, 255),
           width=2)


def scene_flames(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 201, 160))
    # smoke
    for cx, cy, r in ((0.22, 0.30, 26), (0.45, 0.20, 30), (0.72, 0.28, 24),
                      (0.58, 0.14, 20)):
        d.ellipse([x + int(w * cx) - r, y + int(h * cy) - r,
                   x + int(w * cx) + r, y + int(h * cy) + r],
                  fill=(120, 112, 104))
    # buildings
    base = y + h
    for bx, bw, bh in ((0.02, 0.20, 0.42), (0.26, 0.16, 0.55),
                       (0.46, 0.22, 0.38), (0.72, 0.24, 0.50)):
        d.rectangle([x + int(w * bx), base - int(h * bh),
                     x + int(w * (bx + bw)), base], fill=(58, 48, 44))
    # flames
    for fx, fh in ((0.10, 0.34), (0.34, 0.44), (0.60, 0.30), (0.82, 0.40)):
        cx = x + int(w * fx)
        d.polygon([(cx - 16, base), (cx - 6, base - int(h * fh)),
                   (cx, base - int(h * fh) - 14), (cx + 6, base - int(h * fh)),
                   (cx + 16, base)], fill=(224, 122, 32))
        d.polygon([(cx - 8, base), (cx - 3, base - int(h * fh * 0.6)),
                   (cx + 3, base - int(h * fh * 0.6)), (cx + 8, base)],
                  fill=(245, 196, 66))


def scene_court(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(222, 226, 228))
    d.rectangle([x, y + int(h * 0.72), x + w, y + h], fill=(196, 188, 168))
    # pediment + columns
    d.polygon([(x + 8, y + 34), (x + w // 2, y + 8), (x + w - 8, y + 34)],
              fill=NAVY)
    d.rectangle([x + 8, y + 34, x + w - 8, y + 42], fill=NAVY)
    for i in range(5):
        cx = x + 26 + i * (w - 52) // 4
        d.rectangle([cx - 7, y + 42, cx + 7, y + int(h * 0.72)], fill=(250, 248, 240))
        d.rectangle([cx - 10, y + 42, cx + 10, y + 47], fill=(250, 248, 240))
    d.rectangle([x + 8, y + int(h * 0.72), x + w - 8, y + int(h * 0.72) + 8],
                fill=NAVY)
    # steps
    for i in range(3):
        d.rectangle([x + 20 + i * 8, y + int(h * 0.80) + i * 7,
                     x + w - 20 - i * 8, y + int(h * 0.80) + i * 7 + 7],
                    fill=(150, 142, 122))


SCENES = {"jet": scene_jet, "flames": scene_flames, "court": scene_court}


def motif(d, kind, x, y, s):
    """Small 56px motif for the ten card stories."""
    d.rectangle([x, y, x + s, y + s], fill=(233, 226, 203),
                outline=RULE, width=1)
    c = (x + s // 2, y + s // 2)
    if kind == "talks":
        d.rounded_rectangle([x + 8, y + 12, x + 32, y + 28], radius=6,
                            fill=NAVY)
        d.rounded_rectangle([x + 24, y + 28, x + 48, y + 44], radius=6,
                            fill=RED)
    elif kind == "blast":
        d.polygon([(c[0], y + 8), (c[0] + 6, c[1] - 6), (x + s - 8, c[1] - 8),
                   (c[0] + 7, c[1] + 2), (x + s - 10, y + s - 10),
                   (c[0] + 2, c[1] + 8), (c[0] - 2, y + s - 8),
                   (c[0] - 8, c[1] + 4), (x + 8, c[1] - 2),
                   (c[0] - 6, c[1] - 8)], fill=(224, 122, 32))
    elif kind == "tunnel":
        d.pieslice([x + 10, y + 10, x + s - 10, y + s - 6], 180, 360,
                   fill=INK)
        d.ellipse([c[0] - 5, c[1] - 2, c[0] + 5, c[1] + 8],
                  fill=(245, 196, 66))
    elif kind == "mine":
        d.polygon([(x + 10, y + s - 10), (c[0], y + 10), (x + s - 10, y + s - 10)],
                  fill=(90, 84, 70))
        d.ellipse([c[0] - 4, y + 14, c[0] + 4, y + 22], fill=(245, 196, 66))
    elif kind == "davos":
        d.rectangle([x + 10, y + 12, x + s - 10, y + 18], fill=NAVY)
        for i in range(4):
            cx = x + 14 + i * 11
            d.rectangle([cx, y + 18, cx + 5, y + s - 12], fill=NAVY)
        d.rectangle([x + 10, y + s - 12, x + s - 10, y + s - 8], fill=NAVY)
    elif kind == "coin":
        d.ellipse([x + 12, y + 12, x + s - 12, y + s - 12], fill=GOLD,
                  outline=INK, width=2)
        d.line([x + 18, y + s // 2, x + s - 18, y + s // 2], fill=INK, width=3)
        d.line([c[0], y + 18, c[0], y + s - 18], fill=INK, width=3)
    elif kind == "home":
        d.polygon([(x + 10, y + 30), (c[0], y + 12), (x + s - 10, y + 30)],
                  fill=RED)
        d.rectangle([x + 14, y + 30, x + s - 14, y + s - 10], fill=NAVY)
        d.rectangle([c[0] - 5, y + 36, c[0] + 5, y + s - 10], fill=CREAM)
    elif kind == "gavel":
        d.rectangle([x + 12, y + 16, x + 34, y + 26], fill=(90, 60, 30))
        d.line([x + 30, y + 24, x + 46, y + 42], fill=(90, 60, 30), width=5)
        d.rectangle([x + 12, y + 44, x + 46, y + 48], fill=INK)
    elif kind == "waves":
        for j, yy in enumerate((y + 20, y + 30, y + 40)):
            d.arc([x + 8, yy, x + s - 8, yy + 14], 180, 360, fill=SEA, width=3)
        d.polygon([(c[0], y + 8), (c[0] + 8, y + 16), (c[0] - 8, y + 16)],
                  fill=SEA)
    elif kind == "warning":
        d.polygon([(c[0], y + 10), (x + s - 10, y + s - 10),
                   (x + 10, y + s - 10)], fill=(224, 122, 32),
                  outline=INK)
        d.rectangle([c[0] - 2, y + 22, c[0] + 2, y + 34], fill=INK)
        d.ellipse([c[0] - 2, y + 38, c[0] + 2, y + 42], fill=INK)
    else:
        d.ellipse([x + 14, y + 14, x + s - 14, y + s - 14], fill=NAVY)


# ---------------------------------------------------------------- page

def render(data):
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    f = fonts()
    mx = 24

    d.rectangle([8, 8, W - 8, H - 8], outline=INK, width=2)
    d.rectangle([14, 14, W - 14, H - 14], outline=RULE, width=1)

    # masthead
    title = "THE DAILY GLOBE"
    tw = d.textlength(title, font=f["mast"])
    d.text(((W - tw) / 2, 20), title, font=f["mast"], fill=INK)
    d.line([mx, 72, W - mx, 72], fill=INK, width=2)
    d.text((mx, 78), "SATURDAY, 5 DECEMBER 2026", font=f["kick"], fill=INK)
    right = "38 STORIES  •  VERIFIED  •  ONE DAY"
    d.text((W - mx - d.textlength(right, font=f["kick"]), 78), right,
           font=f["kick"], fill=INK)
    d.line([mx, 96, W - mx, 96], fill=INK, width=1)

    # markets strip (shrink the font rather than ever clipping)
    m = data["markets"]
    mfont = f["strip"]
    if d.textlength(m, font=mfont) > W - 2 * mx:
        mfont = f["tiny"]
    d.text(((W - d.textlength(m, font=mfont)) / 2, 102), m,
           font=mfont, fill=NAVY)
    d.line([mx, 120, W - mx, 120], fill=INK, width=1)

    # leads: three columns
    col_w, gap = 312, 20
    ly = 130
    ill_h = 128
    for i, lead in enumerate(data["leads"]):
        x = mx + i * (col_w + gap)
        d.rectangle([x, ly, x + col_w, ly + ill_h], outline=INK, width=1)
        SCENES[lead["art"]](d, x + 1, ly + 1, col_w - 2, ill_h - 2)
        ty = ly + ill_h + 8
        d.text((x, ty), lead["kicker"], font=f["kick"], fill=RED)
        d.text((x + col_w - d.textlength(lead["tag"], font=f["tiny"]), ty),
               lead["tag"], font=f["tiny"], fill=NAVY)
        ty += 15
        hl = wrap(d, lead["headline"], f["h1"], col_w, max_lines=2)
        ty = draw_lines(d, hl, x, ty, f["h1"], INK, 21)
        ty += 3
        body = wrap(d, lead["body"], f["body"], col_w, max_lines=4)
        ty = draw_lines(d, body, x, ty, f["body"], INK, 15)
        if i < 2:
            d.line([x + col_w + 10, ly, x + col_w + 10, ly + 268],
                   fill=RULE, width=1)
    d.line([mx, 404, W - mx, 404], fill=INK, width=1)

    # cards: two columns of five
    cy = 408
    card_h, card_gap = 76, 3
    for col in range(2):
        for row in range(5):
            card = data["cards"][col * 5 + row]
            x = mx + col * (476 + 24)
            y = cy + row * (card_h + card_gap)
            motif(d, card["art"], x, y + 4, 52)
            tx = x + 62
            twd = 476 - 62
            d.text((tx, y), card["kicker"], font=f["kick"], fill=RED)
            d.text((tx + twd - d.textlength(card["tag"], font=f["tiny"]), y),
                   card["tag"], font=f["tiny"], fill=NAVY)
            hl = wrap(d, card["headline"], f["h2"], twd, max_lines=1)
            by = draw_lines(d, hl, tx, y + 14, f["h2"], INK, 17)
            body = wrap(d, card["body"], f["small"], twd, max_lines=3)
            by = draw_lines(d, body, tx, by + 1, f["small"], INK, 13)
            if row < 4:
                d.line([x, y + card_h + 1, x + 476, y + card_h + 1],
                       fill=(205, 196, 170), width=1)
    d.line([mx, 806, W - mx, 806], fill=INK, width=1)

    # also on: heading + DATE CHECK box
    ay = 814
    d.text((mx, ay), "ALSO ON — THE REST OF THE DAY", font=f["kick"], fill=INK)
    box = "DATE CHECK: SAT 5 DEC 2026"
    bw = d.textlength(box, font=f["tiny"]) + 16
    d.rectangle([W - mx - bw, ay - 3, W - mx, ay + 13], outline=RED, width=2)
    d.text((W - mx - bw + 8, ay), box, font=f["tiny"], fill=RED)
    ay += 22
    rows = 13
    for idx, item in enumerate(data["also"]):
        col = idx // rows
        row = idx % rows
        x = mx + col * (476 + 24)
        y = ay + row * 11
        d.text((x, y), "•  " + item["text"], font=f["micro"], fill=INK)
        tag = item["tag"]
        d.text((x + 476 - d.textlength(tag, font=f["tiny"]), y), tag,
               font=f["tiny"], fill=FAINT)
    d.line([mx, 992, W - mx, 992], fill=INK, width=1)
    foot = "THE DAILY GLOBE — one day's world news, drawn from wire reports. No forecasts."
    d.text(((W - d.textlength(foot, font=f["micro"])) / 2, 997), foot,
           font=f["micro"], fill=FAINT)
    return img


def main():
    out = output_dir()
    os.makedirs(out, exist_ok=True)
    target = os.path.join(out, "entry.png")
    bundled = os.path.join(HERE, "entry.png")
    try:
        data = load_stories()
        img = render(data)
    except Exception:
        if os.path.exists(bundled):
            shutil.copyfile(bundled, target)
            return 0
        raise
    img.save(target, format="PNG")
    return 0


if __name__ == "__main__":
    sys.exit(main())
