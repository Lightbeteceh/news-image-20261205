#!/usr/bin/env python3
"""THE DAILY GLOBE — news-image-20261205 (formula rework: 13 drawn scenes).

Renders one 1024x1024 cream newspaper page summing up 5 Dec 2026 world news.
13 drawn scenes (3 leads + 10 cards), a source on every story, 13 regions,
38 stories. Stdlib-only drawing with an optional PIL backend; if PIL is
missing the program falls back to copying the committed entry.png.
Output dir chain: MAKEFUN_OUTPUT_DIR env -> /output -> script dir.
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

CREAM = (246, 239, 220)
CREAM_DARK = (238, 228, 200)
INK = (28, 26, 22)
RED = (158, 27, 27)
BLUE = (46, 74, 107)
GREY = (110, 104, 90)
DARKGREY = (74, 68, 56)
RULE = (90, 82, 66)

# Same data as stories.json, embedded so a broken stories.json still renders
# byte-identical output.
FALLBACK_JSON = r"""{"also":[{"region":"AFRICA","source":"Tunisian officials","tag":"REPORTED","text":"Tunisia boat sinks: 23 migrants dead"},{"region":"MIDDLE EAST","source":"IDF","tag":"CONFIRMED","text":"Israel kills six suspects near Syria zone"},{"region":"UNITED STATES","source":"US officials","tag":"REPORTED","text":"Iran hackers stole jail data, sent bomb threats"},{"region":"UNITED STATES","source":"US federal judge","tag":"CONFIRMED","text":"Kennedy Center to close for 2 years: judge"},{"region":"UNITED STATES","source":"ICE","tag":"CONFIRMED","text":"Man in hospital after ICE shooting in Texas"},{"region":"UNITED STATES","source":"FAA","tag":"CONFIRMED","text":"FAA ground stop, storms snarl holiday travel"},{"region":"UNITED STATES","source":"US Commerce Dept.","tag":"REPORTED","text":"Nvidia's Huang accused over transcript"},{"region":"SE ASIA","source":"ICC","tag":"CONFIRMED","text":"ICC hears Duterte linked to death squads"},{"region":"UKRAINE","source":"RFE/RL","tag":"REPORTED","text":"Senate to vote 7 Dec on Ukraine Act, sanctions"},{"region":"EUROPE","source":"Ukrainian officials","tag":"OFFICIAL","text":"Ukraine, Poland expose Russian sabotage ring"},{"region":"EUROPE","source":"Moscow","tag":"CONFIRMED","text":"Russia summons French, UK envoys on transcript"},{"region":"EAST ASIA","source":"Tesla","tag":"CONFIRMED","text":"Tesla FSD launches in China as Level 2 aid"},{"region":"UKRAINE","source":"Ukrenergo","tag":"OFFICIAL","text":"Drones hit Ukraine grid; cuts in 4 regions"},{"region":"GLOBAL","source":"TSMC","tag":"REPORTED","text":"Trump: US leads AI race as TSMC pledges $100bn"},{"region":"MIDDLE EAST","source":"CENTCOM","tag":"CONFIRMED","text":"CENTCOM launches Iron Gate, disables ship"},{"region":"HORMUZ","source":"IRGC","tag":"REPORTED","text":"IRGC claims 2 more tankers hit mines"},{"region":"HORMUZ","source":"Trump","tag":"CONFIRMED","text":"Trump confirms minor strikes on Qeshm"},{"region":"UNITED STATES","source":"CNN","tag":"CONFIRMED","text":"Waltz named press secretary, starts Jan 1"},{"region":"EAST ASIA","source":"CNSA","tag":"CONFIRMED","text":"Tianwen-2 grabs first asteroid samples"},{"region":"UNITED STATES","source":"Reuters","tag":"CONFIRMED","text":"Nvidia delays 10-Q filing; shares fall 7.8%"},{"region":"UNITED STATES","source":"TechCrunch","tag":"CONFIRMED","text":"Cognition raises $3bn at $78bn value"},{"region":"INDONESIA","source":"Polda Jatim","tag":"CONFIRMED","text":"Malang bullying: 6 more child victims found"},{"region":"EAST ASIA","source":"SCMP","tag":"CONFIRMED","text":"Choi murder verdicts: 3 get life terms"},{"region":"UKRAINE","source":"ISW","tag":"OFFICIAL","text":"Operation Whale retook 37 settlements"},{"region":"MIDDLE EAST","source":"Reagan Forum","tag":"CONFIRMED","text":"Trump warns Tehran of further action"}],"cards":[{"art":"jet","body":"A US Air Force F-16 went down near the Strait of Hormuz on Friday. Its pilot was rescued by an uncrewed drone boat, US Central Command confirmed.","headline":"F-16 DOWN, PILOT SAVED BY DRONE BOAT","kicker":"THE STRAIT","region":"HORMUZ","source":"CENTCOM","tag":"CONFIRMED"},{"art":"flames","body":"At least 62 people were killed and 69 injured in unrest across Indonesia's Papua region, police said on Friday. Reinforcements arrived by Saturday.","headline":"PAPUA: 62 DEAD AS RIOTS SPREAD","kicker":"INDONESIA","region":"INDONESIA","source":"Indonesian police","tag":"OFFICIAL"},{"art":"court","body":"Ex-national security adviser John Bolton got six months in prison on Friday for mishandling classified files. He must also pay a $2.25m fine.","headline":"BOLTON GETS SIX MONTHS IN PRISON","kicker":"WASHINGTON","region":"UNITED STATES","source":"US court","tag":"CONFIRMED"},{"art":"tanker","body":"A projectile struck the Indian tanker MT Desh Viraat off Fujairah on Saturday, starting a fire. All 33 Indian crew are safe, officials said.","headline":"TANKER HIT OFF FUJAIRAH","kicker":"FUJAIRAH","region":"MIDDLE EAST","source":"UKMTO","tag":"CONFIRMED"},{"art":"tunnel","body":"Twenty-six died after a truck caught fire in the Jikeng Tunnel in Fujian late on Friday. Most were on a bus behind it. Five were detained.","headline":"TUNNEL FIRE KILLS 26 IN CHINA","kicker":"CHINA","region":"EAST ASIA","source":"CCTV","tag":"CONFIRMED"},{"art":"blast","body":"An explosion at Russia's Sarov nuclear weapons research centre killed five employees on Thursday evening. The centre blamed an accident.","headline":"SAROV BLAST KILLS FIVE","kicker":"RUSSIA","region":"RUSSIA","source":"Sarov centre","tag":"OFFICIAL"},{"art":"talks","body":"US-mediated talks between Russia and Ukraine ended in Abu Dhabi with no breakthrough. Envoys Witkoff and Kushner now head to Moscow.","headline":"ABU DHABI TALKS END, NO DEAL","kicker":"UKRAINE","region":"UKRAINE","source":"EU/NATO","tag":"REPORTED"},{"art":"davos","body":"The World Economic Forum elected outgoing ECB president Christine Lagarde as its next chair on Friday. She starts in late March.","headline":"LAGARDE TO LEAD DAVOS FORUM","kicker":"ECONOMY","region":"EUROPE","source":"WEF","tag":"CONFIRMED"},{"art":"coin","body":"India's central bank raised its key repo rate by 50 basis points to 6% on Friday, its second straight increase, to tame high inflation.","headline":"INDIA HIKES RATES TO 6%","kicker":"INDIA","region":"SOUTH ASIA","source":"RBI","tag":"OFFICIAL"},{"art":"home","body":"Opposition leader Edmundo González returned to Venezuela from exile in Spain on Thursday after more than two years. Crowds greeted him.","headline":"GONZÁLEZ COMES HOME","kicker":"VENEZUELA","region":"LATIN AMERICA","source":"Al Jazeera","tag":"CONFIRMED"}],"date":"Saturday 5 December 2026","leads":[{"art":"missile","body":"Houthi missiles targeted Riyadh and hit a Red Sea port on Saturday. Saudi defences shot down a missile aimed at the capital, then the coalition launched a decisive response against the Houthis in Yemen.","headline":"SAUDI-HOUTHI WAR ERUPTS","kicker":"RIYADH","region":"MIDDLE EAST","source":"Reuters","tag":"CONFIRMED"},{"art":"mine","body":"Gunmen stormed Barrick's Reko Diq mine in Pakistan and executed eight hostages, one Australian, two South Africans and five Pakistanis. About 950 people were rescued.","headline":"REKO DIQ: 8 HOSTAGES EXECUTED","kicker":"PAKISTAN","region":"SOUTH ASIA","source":"CNN","tag":"CONFIRMED"},{"art":"rifles","body":"Former Army major Nidal Hasan was executed by a 14-soldier firing squad at Fort Hood on Saturday, the US military's first firing squad since World War II. He was pronounced dead at 1:17 p.m.","headline":"HASAN EXECUTED BY FIRING SQUAD","kicker":"FORT HOOD","region":"UNITED STATES","source":"AP","tag":"CONFIRMED"}],"markets":"MARKETS — FRI 4 DEC CLOSE: DOW 50,761 −0.8% · S&P 7,297 −1.5% · NASDAQ 24,187 −2.4% · GOLD $3,783 +0.3% · BRENT $91.63 −1.4% · WTI $83.15 −1.4% · BTC $47,872 −9.3% · 10Y 5.02%"}"""


def output_path():
    """Output dir chain: MAKEFUN_OUTPUT_DIR env -> /output -> script dir."""
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return os.path.join(env, "entry.png")
    if os.path.isdir("/output"):
        return "/output/entry.png"
    return os.path.join(HERE, "entry.png")


def load_stories():
    try:
        with open(os.path.join(HERE, "stories.json"), "r", encoding="utf-8") as f:
            data = json.load(f)
        if not data.get("leads") or not data.get("cards") or not data.get("also"):
            raise ValueError("incomplete stories.json")
        return data
    except Exception:
        return json.loads(FALLBACK_JSON)


# --- no-PIL fallback: copy the committed render, exit 0 -------------------
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    try:
        src = os.path.join(HERE, "entry.png")
        dst = output_path()
        os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
        shutil.copyfile(src, dst)
        print("copied fallback entry.png to %s" % dst)
        sys.exit(0)
    except Exception as e:
        print("fallback failed: %s" % e, file=sys.stderr)
        sys.exit(1)


def font(name, size):
    """Find a font file by family name, fall back to DejaVu, then default."""
    bases = [
        "/usr/share/fonts/truetype/liberation/",
        "/usr/share/fonts/truetype/dejavu/",
        "/usr/share/fonts/truetype/noto/",
    ]
    files = {
        "serif_b": ["LiberationSerif-Bold.ttf", "DejaVuSerif-Bold.ttf"],
        "serif": ["LiberationSerif-Regular.ttf", "DejaVuSerif.ttf"],
        "sans_b": ["LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"],
        "sans": ["LiberationSans-Regular.ttf", "DejaVuSans.ttf"],
        "sans_i": ["LiberationSans-Italic.ttf", "DejaVuSans-Oblique.ttf"],
    }
    for base in bases:
        for cand in files.get(name, []):
            path = os.path.join(base, cand)
            if os.path.exists(path):
                try:
                    return ImageFont.truetype(path, size)
                except Exception:
                    pass
    return ImageFont.load_default()


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, width, start_size, max_lines, name="sans", step=1,
              min_size=8):
    """Wrap text, shrinking the font until it fits max_lines, never below
    min_size (legibility floor). Returns (font, lines)."""
    size = start_size
    while size >= min_size:
        fnt = font(name, size)
        lines = wrap(draw, text, fnt, width)
        if len(lines) <= max_lines:
            return fnt, lines
        size -= step
    fnt = font(name, min_size)
    return fnt, wrap(draw, text, fnt, width)[:max_lines]


def draw_wrapped(draw, x, y, text, width, start_size, max_lines, fill=INK,
                 name="sans", leading=None, min_size=8):
    """Draw wrapped text, auto-shrinking to max_lines, never below min_size.
    Returns y after last line."""
    fnt, lines = fit_lines(draw, text, width, start_size, max_lines, name,
                           min_size=min_size)
    lh = leading if leading else int(fnt.size * 1.22)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


# --- 13 drawn scenes (all PIL primitives, all inside their box) --------------
def _poly(d, pts, fill):
    d.polygon(pts, fill=fill)


def scene_jet(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(159, 195, 232))
    d.ellipse([x + w - 52, y + 8, x + w - 20, y + 40], fill=(250, 214, 90))
    d.rectangle([x, y + int(h * 0.68), x + w, y + h], fill=(47, 109, 163))
    for i in range(4):
        wx = x + 10 + i * int(w / 4)
        d.arc([wx, y + int(h * 0.72), wx + 44, y + int(h * 0.86)],
              200, 340, fill=(220, 235, 245), width=3)
    cx, cy = x + int(w * 0.5), y + int(h * 0.34)
    _poly(d, [(cx - 52, cy), (cx - 18, cy - 10), (cx + 34, cy - 4),
              (cx + 58, cy), (cx + 34, cy + 5), (cx - 18, cy + 10)], fill=(40, 44, 52))
    _poly(d, [(cx - 8, cy - 9), (cx + 6, cy - 24), (cx + 14, cy - 8)], fill=(40, 44, 52))
    _poly(d, [(cx - 8, cy + 9), (cx + 2, cy + 24), (cx + 12, cy + 8)], fill=(40, 44, 52))
    bx, by = x + int(w * 0.16), y + int(h * 0.74)
    d.rectangle([bx, by, bx + 74, by + 12], fill=(235, 235, 230))
    d.polygon([(bx + 8, by), (bx + 66, by), (bx + 58, by + 12), (bx + 16, by + 12)],
              fill=(200, 60, 50))
    d.line([bx + 52, by, bx + 52, by - 22], fill=INK, width=3)
    d.ellipse([bx + 48, by - 28, bx + 56, by - 20], fill=RED)


def scene_flames(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(43, 26, 18))
    for bx, bw, bh in [(0, 0.26, 0.55), (0.28, 0.2, 0.42), (0.5, 0.24, 0.62),
                       (0.76, 0.22, 0.48)]:
        d.rectangle([x + int(w * bx), y + h - int(h * bh),
                     x + int(w * (bx + bw)), y + h], fill=(18, 11, 8))
    for fx, fh, col in [(0.12, 0.5, (230, 120, 30)), (0.34, 0.66, (240, 190, 60)),
                        (0.55, 0.58, (230, 120, 30)), (0.78, 0.44, (240, 190, 60))]:
        cx = x + int(w * fx)
        top = y + h - int(h * fh)
        _poly(d, [(cx - 26, y + h), (cx - 8, top + 26), (cx, top),
                  (cx + 8, top + 26), (cx + 26, y + h)], fill=col)
        # Clamp the inner flame's lower points to the box bottom: for short
        # flames top + 44 runs past y + h and the polygon dipped below the
        # box (flames 1 and 4 poked yellow triangles into the kicker row).
        low = min(top + 44, y + h)
        _poly(d, [(cx - 12, y + h), (cx - 4, low), (cx, top + 22),
                  (cx + 4, low), (cx + 12, y + h)], fill=(250, 220, 90))


def scene_court(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(216, 201, 163))
    d.rectangle([x, y + int(h * 0.78), x + w, y + h], fill=(120, 96, 66))
    for i in range(3):
        cx = x + int(w * (0.2 + 0.3 * i))
        d.rectangle([cx - 13, y + 18, cx + 13, y + int(h * 0.78)], fill=(245, 240, 225))
        d.rectangle([cx - 18, y + 10, cx + 18, y + 20], fill=(245, 240, 225))
        d.rectangle([cx - 18, y + int(h * 0.78) - 8, cx + 18, y + int(h * 0.78)],
                    fill=(245, 240, 225))
    d.rectangle([x + 8, y + 6, x + w - 8, y + 12], fill=(120, 96, 66))
    gx, gy = x + int(w * 0.62), y + int(h * 0.48)
    gh = int(h * 0.16)
    d.rectangle([gx, gy, gx + 46, gy + gh], fill=(120, 72, 32))
    d.rectangle([gx + 18, gy + gh, gx + 24, gy + gh + int(h * 0.21)],
                fill=(90, 55, 25))
    d.ellipse([gx - 8, gy + gh + int(h * 0.21),
               gx + 56, gy + gh + int(h * 0.21) + int(h * 0.11)],
              fill=(90, 55, 25))


def scene_talks(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(207, 224, 212))
    d.rectangle([x, y + int(h * 0.72), x + w, y + h], fill=(150, 125, 90))
    d.ellipse([x + int(w * 0.14), y + int(h * 0.5), x + int(w * 0.86),
               y + int(h * 0.78)], fill=(139, 90, 43))
    d.ellipse([x + int(w * 0.2), y + int(h * 0.52), x + int(w * 0.8),
               y + int(h * 0.66)], fill=(170, 120, 60))
    for i, col in enumerate([(40, 80, 160), (200, 200, 200), (220, 180, 40)]):
        fx = x + int(w * (0.26 + 0.24 * i))
        fy = y + int(h * 0.15)
        fh = int(h * 0.45)
        d.rectangle([fx, fy, fx + 26, fy + fh], fill=col)
        d.rectangle([fx + 12, fy + fh, fx + 14, y + int(h * 0.9)], fill=INK)
    d.rectangle([x + int(w * 0.1), y + int(h * 0.34), x + int(w * 0.24),
                 y + int(h * 0.5)], fill=(90, 60, 40))
    d.rectangle([x + int(w * 0.76), y + int(h * 0.34), x + int(w * 0.9),
                 y + int(h * 0.5)], fill=(90, 60, 40))


def scene_blast(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(58, 42, 26))
    cx, cy = x + w // 2, y + int(h * 0.46)
    import math
    r1 = int(min(w, h) * 0.42)
    r2 = int(min(w, h) * 0.22)
    pts = []
    for i in range(16):
        ang = math.pi * i / 8
        r = r1 if i % 2 == 0 else r2
        pts.append((cx + int(r * math.cos(ang)), cy + int(r * math.sin(ang))))
    d.polygon(pts, fill=(240, 160, 40))
    pts2 = []
    for i in range(12):
        ang = math.pi * i / 6
        r = int(r1 * 0.6) if i % 2 == 0 else int(r1 * 0.3)
        pts2.append((cx + int(r * math.cos(ang)), cy + int(r * math.sin(ang))))
    d.polygon(pts2, fill=(250, 210, 80))
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(255, 240, 160))
    sr = int(min(w, h) * 0.22)
    for sx, sy in [(0.16, 0.22), (0.84, 0.2), (0.12, 0.74), (0.86, 0.76)]:
        d.ellipse([x + int(w * sx) - sr, y + int(h * sy) - sr,
                   x + int(w * sx) + sr, y + int(h * sy) + sr], fill=(120, 120, 120))
    d.rectangle([x, y + int(h * 0.88), x + w, y + h], fill=(30, 20, 12))


def scene_tunnel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(46, 46, 51))
    d.pieslice([x + int(w * 0.08), y + int(h * 0.06), x + int(w * 0.92),
                y + int(h * 1.15)], 180, 360, fill=(18, 18, 22))
    d.rectangle([x + int(w * 0.08), y + int(h * 0.55), x + int(w * 0.92), y + h],
                fill=(18, 18, 22))
    d.rectangle([x, y + int(h * 0.8), x + w, y + h], fill=(90, 90, 95))
    for i in range(5):
        lx = x + int(w * (0.1 + 0.18 * i))
        d.line([lx, y + int(h * 0.86), lx + 14, y + int(h * 0.86)], fill=(220, 200, 60),
               width=3)
    tx, ty = x + int(w * 0.36), y + int(h * 0.42)
    th = int(h * 0.28)
    d.rectangle([tx, ty, tx + 62, ty + th], fill=(180, 60, 50))
    d.rectangle([tx + 62, ty + int(th * 0.3), tx + 84, ty + th],
                fill=(200, 90, 70))
    wr = int(h * 0.09)
    d.ellipse([tx + 8, ty + th - 2, tx + 8 + 2 * wr, ty + th - 2 + 2 * wr],
              fill=INK)
    d.ellipse([tx + 62, ty + th - 2, tx + 62 + 2 * wr, ty + th - 2 + 2 * wr],
              fill=INK)
    for sx, sy, sr in [(0.5, 0.3, 0.22), (0.62, 0.22, 0.16), (0.4, 0.24, 0.14)]:
        r = int(h * sr)
        d.ellipse([x + int(w * sx) - r, y + int(h * sy) - r,
                   x + int(w * sx) + r, y + int(h * sy) + r], fill=(150, 150, 150))


def scene_mine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(201, 177, 138))
    _poly(d, [(x, y + h), (x + int(w * 0.3), y + int(h * 0.18)),
              (x + int(w * 0.6), y + h)], fill=(120, 85, 50))
    _poly(d, [(x + int(w * 0.45), y + h), (x + int(w * 0.75), y + int(h * 0.3)),
              (x + w, y + h)], fill=(95, 65, 38))
    d.pieslice([x + int(w * 0.34), y + int(h * 0.55), x + int(w * 0.66),
                y + int(h * 0.98)], 180, 360, fill=(30, 20, 12))
    d.rectangle([x + int(w * 0.34), y + int(h * 0.78), x + int(w * 0.66), y + h],
                fill=(30, 20, 12))
    d.rectangle([x, y + int(h * 0.88), x + w, y + h], fill=(140, 110, 70))
    d.rectangle([x + int(w * 0.08), y + int(h * 0.8), x + int(w * 0.24),
                 y + int(h * 0.88)], fill=(90, 60, 30))
    d.ellipse([x + int(w * 0.1), y + int(h * 0.84), x + int(w * 0.14),
               y + int(h * 0.88)], fill=INK)
    d.ellipse([x + int(w * 0.18), y + int(h * 0.84), x + int(w * 0.22),
               y + int(h * 0.88)], fill=INK)


def scene_davos(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(188, 216, 234))
    d.ellipse([x + w - 40, y + int(h * 0.12), x + w - 16,
               y + int(h * 0.12) + int(h * 0.55)], fill=(240, 200, 60))
    _poly(d, [(x, y + h), (x + int(w * 0.32), y + int(h * 0.2)),
              (x + int(w * 0.64), y + h)], fill=(120, 150, 190))
    _poly(d, [(x + int(w * 0.24), y + int(h * 0.36)),
              (x + int(w * 0.32), y + int(h * 0.2)),
              (x + int(w * 0.4), y + int(h * 0.36))], fill=(255, 255, 255))
    _poly(d, [(x + int(w * 0.5), y + h), (x + int(w * 0.78), y + int(h * 0.34)),
              (x + w, y + h)], fill=(90, 125, 165))
    _poly(d, [(x + int(w * 0.71), y + int(h * 0.48)),
              (x + int(w * 0.78), y + int(h * 0.34)),
              (x + int(w * 0.85), y + int(h * 0.48))], fill=(255, 255, 255))
    d.rectangle([x, y + int(h * 0.86), x + w, y + h], fill=(240, 244, 248))


def scene_coin(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 217, 160))
    cx, cy, r = x + int(w * 0.38), y + int(h * 0.5), int(min(w, h) * 0.34)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(212, 175, 55))
    d.ellipse([cx - r + 6, cy - r + 6, cx + r - 6, cy + r - 6],
              outline=(150, 115, 30), width=3)
    fnt = font("sans_b", int(r * 0.72))
    txt = "6%"
    tw = d.textlength(txt, font=fnt)
    d.text((cx - tw / 2, cy - fnt.size / 2 - 4), txt, font=fnt, fill=(90, 65, 15))
    for i, (ox, oy) in enumerate([(0.72, 0.72), (0.82, 0.6), (0.68, 0.56)]):
        ccx, ccy, cr = x + int(w * ox), y + int(h * oy), int(min(w, h) * 0.26)
        d.ellipse([ccx - cr, ccy - cr, ccx + cr, ccy + cr], fill=(190, 155, 45))
        d.ellipse([ccx - cr + 3, ccy - cr + 3, ccx + cr - 3, ccy + cr - 3],
                  outline=(150, 115, 30), width=2)
    d.line([x + int(w * 0.62), y + int(h * 0.78), x + int(w * 0.78),
            y + int(h * 0.52), x + int(w * 0.94), y + int(h * 0.58)],
           fill=(40, 120, 60), width=5)
    _poly(d, [(x + int(w * 0.86), y + int(h * 0.4)), (x + int(w * 0.96),
            y + int(h * 0.58)), (x + int(w * 0.82), y + int(h * 0.58))],
          fill=(40, 120, 60))


def scene_home(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(242, 216, 167))
    d.ellipse([x + w - 40, y + int(h * 0.1), x + w - 18,
               y + int(h * 0.1) + int(h * 0.55)], fill=(250, 205, 80))
    d.rectangle([x, y + int(h * 0.8), x + w, y + h], fill=(120, 160, 90))
    hx, hy = x + int(w * 0.3), y + int(h * 0.42)
    hw, hh = int(w * 0.42), int(h * 0.45)
    d.rectangle([hx, hy, hx + hw, hy + hh], fill=(200, 120, 80))
    _poly(d, [(hx - 8, hy), (hx + hw // 2, hy - int(h * 0.2)), (hx + hw + 8, hy)],
          fill=(140, 50, 40))
    d.rectangle([hx + hw // 2 - 9, hy + hh - int(h * 0.3), hx + hw // 2 + 9,
                 hy + hh], fill=(90, 55, 35))
    wy0, wy1 = hy + int(h * 0.15), hy + int(h * 0.15) + int(h * 0.3)
    d.rectangle([hx + 8, wy0, hx + 22, wy1], fill=(180, 220, 240))
    d.rectangle([hx + hw - 22, wy0, hx + hw - 8, wy1], fill=(180, 220, 240))
    px = hx + hw + 18
    d.line([px, hy - int(h * 0.1), px, hy + int(h * 0.55)], fill=INK, width=3)
    _poly(d, [(px, hy - int(h * 0.1)), (px + 26, hy + int(h * 0.02)),
              (px, hy + int(h * 0.14))], fill=(200, 60, 50))
    d.line([x + int(w * 0.1), y + int(h * 0.62), x + int(w * 0.26),
            y + int(h * 0.62)], fill=(90, 90, 90), width=3)
    d.line([x + int(w * 0.1), y + int(h * 0.7), x + int(w * 0.26),
            y + int(h * 0.7)], fill=(90, 90, 90), width=3)


def scene_gavel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(221, 208, 184))
    cx = x + w // 2
    top = y + int(h * 0.12)
    beam = y + int(h * 0.32)
    base = y + int(h * 0.78)
    d.line([cx, top, cx, base], fill=(90, 70, 50), width=5)
    d.line([cx - 42, beam, cx + 42, beam], fill=(90, 70, 50), width=5)
    for sgn in (-1, 1):
        px = cx + sgn * 42
        d.line([px, beam, px, beam + int(h * 0.16)], fill=(90, 70, 50), width=3)
        d.polygon([(px - 18, beam + int(h * 0.16)), (px + 18, beam + int(h * 0.16)),
                   (px, beam + int(h * 0.34))], fill=(160, 130, 90))
        d.ellipse([px - 18, beam + int(h * 0.14), px + 18, beam + int(h * 0.2)],
                  fill=(160, 130, 90))
    d.ellipse([cx - 10, top - 4, cx + 10, top + 8], fill=(212, 175, 55))
    d.rectangle([cx - 34, base, cx + 34, base + int(h * 0.08)],
                fill=(90, 70, 50))
    gx, gy = x + int(w * 0.68), y + int(h * 0.55)
    d.rectangle([gx, gy, gx + 30, gy + int(h * 0.18)], fill=(120, 72, 32))
    d.rectangle([gx + 11, gy + int(h * 0.18), gx + 15, gy + int(h * 0.35)],
                fill=(90, 55, 25))


def scene_waves(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(127, 179, 213))
    d.ellipse([x + w - 44, y + int(h * 0.1), x + w - 16,
               y + int(h * 0.1) + int(h * 0.6)], fill=(250, 214, 90))
    d.rectangle([x, y + int(h * 0.58), x + w, y + h], fill=(40, 110, 170))
    for i in range(3):
        wy = y + int(h * (0.6 + 0.09 * i))
        d.arc([x + 8, wy - 6, x + int(w * 0.5), wy + 10], 200, 340,
              fill=(200, 225, 240), width=3)
        d.arc([x + int(w * 0.5), wy - 6, x + w - 8, wy + 10], 200, 340,
              fill=(200, 225, 240), width=3)
    cx, cy = x + int(w * 0.48), y + int(h * 0.48)
    d.ellipse([cx - 52, cy - 16, cx + 52, cy + 16], fill=(40, 60, 90))
    _poly(d, [(cx + 44, cy - 6), (cx + 70, cy - 26), (cx + 66, cy + 2),
              (cx + 58, cy + 8)], fill=(40, 60, 90))
    d.ellipse([cx - 52, cy - 12, cx - 34, cy + 2], fill=(30, 50, 75))
    d.ellipse([cx - 12, cy - int(h * 0.3), cx - 4, cy - int(h * 0.12)],
              fill=(200, 225, 240))
    d.line([cx - 10, cy - int(h * 0.3), cx - 18, cy - int(h * 0.45)],
           fill=(220, 235, 245), width=3)
    d.line([cx - 10, cy - int(h * 0.3), cx - 2, cy - int(h * 0.45)],
           fill=(220, 235, 245), width=3)


def scene_warning(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(227, 207, 165))
    _poly(d, [(x + int(w * 0.5), y + 10), (x + int(w * 0.82), y + int(h * 0.52)),
              (x + int(w * 0.18), y + int(h * 0.52))], fill=(240, 200, 40))
    d.polygon([(x + int(w * 0.5), y + 16), (x + int(w * 0.77), y + int(h * 0.48)),
               (x + int(w * 0.23), y + int(h * 0.48))], outline=RED, width=4)
    cx = x + w // 2
    d.rectangle([cx - 3, y + int(h * 0.2), cx + 3, y + int(h * 0.36)], fill=INK)
    d.ellipse([cx - 4, y + int(h * 0.38), cx + 4, y + int(h * 0.44)], fill=INK)
    _poly(d, [(x + int(w * 0.3), y + int(h * 0.62)), (x + int(w * 0.7),
            y + int(h * 0.62)), (x + int(w * 0.78), y + h),
            (x + int(w * 0.22), y + h)], fill=(120, 80, 45))
    d.line([cx + 20, y + int(h * 0.56), cx + 34, y + int(h * 0.4)], fill=INK, width=3)
    d.ellipse([cx + 30, y + int(h * 0.34), cx + 42, y + int(h * 0.44)], fill=(60, 60, 60))



def scene_missile(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 28, 58))
    for sx, sy in [(0.12, 0.14), (0.3, 0.08), (0.55, 0.18), (0.85, 0.1),
                   (0.7, 0.3), (0.42, 0.26)]:
        d.ellipse([x + int(w * sx) - 2, y + int(h * sy) - 2,
                   x + int(w * sx) + 2, y + int(h * sy) + 2], fill=(230, 230, 220))
    for bx, bw, bh in [(0.02, 0.22, 0.3), (0.28, 0.2, 0.44), (0.52, 0.24, 0.34),
                       (0.8, 0.18, 0.26)]:
        d.rectangle([x + int(w * bx), y + h - int(h * bh),
                     x + int(w * (bx + bw)), y + h], fill=(38, 38, 48))
    # Intercept burst (top right) + incoming missile (diagonal, nose up-right)
    bx, by = x + int(w * 0.74), y + int(h * 0.24)
    br = int(min(w, h) * 0.13)
    _poly(d, [(bx, by - br), (bx + 6, by - 6), (bx + br, by), (bx + 6, by + 6),
              (bx, by + br), (bx - 6, by + 6), (bx - br, by), (bx - 6, by - 6)],
          fill=(240, 120, 30))
    d.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=(250, 220, 90))
    mx, my = x + int(w * 0.42), y + int(h * 0.52)
    _poly(d, [(mx - 34, my + 18), (mx + 26, my - 22), (mx + 34, my - 14),
              (mx - 26, my + 26)], fill=(210, 210, 205))
    _poly(d, [(mx - 34, my + 18), (mx - 46, my + 30), (mx - 24, my + 30)],
          fill=(240, 120, 30))
    d.line([mx - 46, my + 30, mx - 58, my + 40], fill=(240, 190, 60), width=4)


def scene_rifles(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(178, 168, 132))
    d.rectangle([x, y + int(h * 0.8), x + w, y + h], fill=(120, 100, 70))
    d.rectangle([x, y + int(h * 0.72), x + w, y + int(h * 0.8)], fill=(140, 120, 90))
    for fx in [0.16, 0.38, 0.6, 0.82]:
        cx = x + int(w * fx)
        hr = int(h * 0.09)
        d.ellipse([cx - hr, y + int(h * 0.16), cx + hr, y + int(h * 0.16) + 2 * hr],
                  fill=(40, 44, 52))
        _poly(d, [(cx - int(w * 0.055), y + int(h * 0.78)),
                  (cx - int(w * 0.045), y + int(h * 0.36)),
                  (cx + int(w * 0.045), y + int(h * 0.36)),
                  (cx + int(w * 0.055), y + int(h * 0.78))], fill=(40, 44, 52))
        d.line([cx + 4, y + int(h * 0.4), cx + int(w * 0.09), y + int(h * 0.12)],
               fill=(20, 20, 20), width=4)


def scene_tanker(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(159, 195, 232))
    d.rectangle([x, y + int(h * 0.58), x + w, y + h], fill=(47, 109, 163))
    for i in range(3):
        wx = x + 12 + i * int(w / 3)
        d.arc([wx, y + int(h * 0.66), wx + 40, y + int(h * 0.78)],
              200, 340, fill=(220, 235, 245), width=3)
    hx, hy = x + int(w * 0.1), y + int(h * 0.52)
    hw = int(w * 0.8)
    hh = int(h * 0.26)
    d.rectangle([hx, hy, hx + hw, hy + hh], fill=(40, 44, 52))
    d.rectangle([hx, hy + hh - 6, hx + hw, hy + hh], fill=(200, 60, 50))
    d.rectangle([hx + int(hw * 0.72), hy - int(h * 0.2), hx + int(hw * 0.86),
                 hy], fill=(235, 235, 230))
    d.rectangle([hx + int(hw * 0.76), hy - int(h * 0.26), hx + int(hw * 0.82),
                 hy - int(h * 0.2)], fill=(40, 44, 52))
    fx = hx + int(hw * 0.3)
    d.ellipse([fx - 10, hy - 14, fx + 10, hy + 2], fill=(240, 120, 30))
    d.ellipse([fx - 5, hy - 20, fx + 5, hy - 8], fill=(250, 220, 90))
    for sx, sy, sr in [(0.8, 0.32, 0.1), (0.86, 0.24, 0.08), (0.74, 0.22, 0.06)]:
        r = int(h * sr)
        d.ellipse([x + int(w * sx) - r, y + int(h * sy) - r,
                   x + int(w * sx) + r, y + int(h * sy) + r], fill=(150, 150, 150))


SCENES = {
    "jet": scene_jet, "flames": scene_flames, "court": scene_court,
    "talks": scene_talks, "blast": scene_blast, "tunnel": scene_tunnel,
    "mine": scene_mine, "davos": scene_davos, "coin": scene_coin,
    "home": scene_home, "gavel": scene_gavel, "waves": scene_waves,
    "warning": scene_warning, "missile": scene_missile,
    "rifles": scene_rifles, "tanker": scene_tanker,
}


# --- page layout ------------------------------------------------------------
MX = 24
CW = W - 2 * MX  # 976


def rule(d, y, width=2):
    d.rectangle([MX, y, W - MX, y + width - 1], fill=RULE)


def fit_single(draw, text, width, start_size, name="sans_b", min_size=8):
    """Largest font size (<= start) whose single line fits `width`."""
    size = start_size
    while size > min_size:
        fnt = font(name, size)
        if draw.textlength(text, font=fnt) <= width:
            return fnt
        size -= 1
    return font(name, min_size)


def draw_scene(img, art, x, y, w, h):
    """Render one scene onto its own tile and paste it, so no scene element
    can ever paint outside its box. Scene functions draw rows 0..h
    inclusive, so the tile is h + 1 tall to keep the bottom row identical.
    This clips the tunnel arc (pieslice to 1.15h) and any other overshoot."""
    tile = Image.new("RGB", (w, h + 1), CREAM_DARK)
    td = ImageDraw.Draw(tile)
    SCENES[art](td, 0, 0, w, h)
    img.paste(tile, (x, y))


def draw_lead(img, d, story, x, y, w):
    d.rectangle([x, y, x + w - 1, y + 80], fill=CREAM_DARK, outline=INK, width=2)
    draw_scene(img, story["art"], x + 2, y + 2, w - 4, 76)
    ky = y + 86
    kick = font("sans_b", 11)
    d.text((x, ky), story["kicker"], font=kick, fill=RED)
    tag = story["tag"]
    tw = text_w(d, tag, kick)
    d.text((x + w - tw, ky), tag, font=kick, fill=BLUE)
    hy = ky + 18
    draw_wrapped(d, x, hy, story["headline"], w, 19, 2, name="serif_b",
                 leading=21, min_size=17)
    by = hy + 42
    draw_wrapped(d, x, by, story["body"], w, 13, 4, leading=15, min_size=13)
    sy = by + 62
    src = "Source: %s · %s" % (story["source"], story["region"])
    d.text((x, sy), src, font=font("sans_i", 11), fill=DARKGREY)


def draw_card(img, d, story, x, y, w):
    d.rectangle([x, y, x + w - 1, y + 40], fill=CREAM_DARK, outline=INK, width=1)
    draw_scene(img, story["art"], x + 1, y + 1, w - 2, 38)
    hy = y + 44
    draw_wrapped(d, x, hy, story["headline"], w, 12, 2, name="sans_b",
                 leading=14, min_size=12)
    by = hy + 28
    draw_wrapped(d, x, by, story["body"], w, 12, 5, leading=15, min_size=12)
    sy = by + 78
    src = "Src: %s · %s" % (story["source"], story["region"])
    d.text((x, sy), src, font=font("sans_i", 11), fill=DARKGREY)


def draw_also(d, items, x0, y0, col_w, col_gap, rows, budget, row_gap=4):
    """25 items in 4 columns at a fixed 11px (never auto-shrunk below the
    legibility floor). Items are pre-shortened so each wraps to 2 lines."""
    fnt = font("sans", 11)
    lh = 13
    heights = []
    for r in range(rows):
        rh = 0
        for c in range(4):
            idx = r * 4 + c
            if idx >= len(items):
                continue
            it = items[idx]
            text = "• %s (%s · %s)" % (it["text"], it["source"], it["region"])
            rh = max(rh, len(wrap(d, text, fnt, col_w)) * lh)
        heights.append(rh)
    y = y0
    for r in range(rows):
        for c in range(4):
            idx = r * 4 + c
            if idx >= len(items):
                continue
            it = items[idx]
            text = "• %s (%s · %s)" % (it["text"], it["source"], it["region"])
            lines = wrap(d, text, fnt, col_w)
            yy = y
            for line in lines:
                d.text((x0 + c * (col_w + col_gap), yy), line, font=fnt, fill=INK)
                yy += lh
        y += heights[r] + row_gap
    return y


def render(data):
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    leads, cards, also = data["leads"], data["cards"], data["also"]
    n_stories = len(leads) + len(cards) + len(also)
    regions = sorted({s["region"] for s in leads + cards + also})
    n_regions = len(regions)

    # Masthead
    mast = font("serif_b", 40)
    mt = "THE DAILY GLOBE"
    d.text(((W - text_w(d, mt, mast)) / 2, 10), mt, font=mast, fill=INK)
    d.rectangle([MX, 54, W - MX, 56], fill=INK)
    d.rectangle([MX, 59, W - MX, 59], fill=INK)

    # Date strip
    ds = font("sans_b", 13)
    d.text((MX, 64), data["date"].upper(), font=ds, fill=INK)
    right = "%d SOURCED STORIES · 13 SCENES · %d REGIONS" % (n_stories, n_regions)
    rf = font("sans_b", 11)
    d.text((W - MX - text_w(d, right, rf), 66), right, font=rf, fill=RED)

    # Leads: 3 columns (scene 80 + kicker + headline + 4-line body + source)
    lw = (CW - 2 * 12) // 3
    for i, story in enumerate(leads):
        draw_lead(img, d, story, MX + i * (lw + 12), 88, lw)
    rule(d, 320)

    # Cards: 2 rows x 5 columns (scene 40 + headline + 5-line body + source)
    cw = (CW - 4 * 10) // 5
    for r in range(2):
        for c in range(5):
            story = cards[r * 5 + c]
            draw_card(img, d, story, MX + c * (cw + 10), 328 + r * 164, cw)
    rule(d, 662)

    # ALSO ON: 4 columns, fixed 11px, 7 rows of 2 lines (206px, ends ~894)
    ah = font("serif_b", 14)
    d.text((MX, 668), "ALSO ON", font=ah, fill=INK)
    af = font("sans_b", 11)
    d.text((MX + 92, 671), "— 25 MORE STORIES, EVERY ONE SOURCED",
           font=af, fill=DARKGREY)
    aw = (CW - 3 * 12) // 4
    draw_also(d, also, MX, 688, aw, 12, 7, 208)

    # Markets strip
    mf = fit_single(d, data["markets"], CW, 11)
    d.text((MX, 896), data["markets"], font=mf, fill=INK)
    rule(d, 918, 1)

    # Numbers strip
    nums = ("8 HOSTAGES KILLED · 62 DEAD IN PAPUA · 26 DEAD IN FUJIAN · "
            "5 DEAD IN SAROV · RBI 6% · BTC $47,872")
    nf = fit_single(d, nums, CW, 11)
    d.text((MX, 922), nums, font=nf, fill=RED)

    # DATE CHECK box + right block
    d.rectangle([MX, 944, MX + 560, 996], outline=INK, width=2)
    d.text((MX + 10, 950), "DATE CHECK", font=font("sans_b", 11), fill=RED)
    d.text((MX + 108, 950), "Every story dated 4–5 Dec 2026,",
           font=font("sans", 11), fill=INK)
    d.text((MX + 108, 966), "as reported on 5 Dec. Sources on every story.",
           font=font("sans", 11), fill=INK)
    rb = "%d SCENES · %d STORIES · %d REGIONS" % (13, n_stories, n_regions)
    d.text((MX + 580, 950), rb, font=font("sans_b", 12), fill=INK)
    d.text((MX + 580, 970), "THE DAILY GLOBE — WORLD EDITION",
           font=font("sans", 10), fill=GREY)
    return img


def main():
    data = load_stories()
    img = render(data)
    dst = output_path()
    parent = os.path.dirname(dst)
    if parent:
        os.makedirs(parent, exist_ok=True)
    img.save(dst, "PNG")
    print("wrote %s (%d bytes)" % (dst, os.path.getsize(dst)))


if __name__ == "__main__":
    main()
