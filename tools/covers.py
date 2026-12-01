"""Cover images for posts: images/covers/<slug>.webp (1200 x 675).

Each cover uses the site's lime / charcoal / grey palette and a simple drawn
symbol for the post's topic, so the writing list does not look like one
repeated card. Run by build.py; only missing or out-of-date covers are drawn.
"""
import hashlib
import json
from pathlib import Path

import math

from PIL import Image, ImageDraw, ImageFont

GROTESK = str(Path(__file__).parent / "fonts" / "SpaceGrotesk.ttf")  # OFL, from Google Fonts


def grotesk(size, weight=500):
    f = ImageFont.truetype(GROTESK, size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def star(d, cx, cy, r, fill):
    """Four-point sparkle, the site's mark."""
    pts = []
    for i in range(96):
        t = i / 96 * 2 * math.pi
        x, y = math.cos(t), math.sin(t)
        pts.append((cx + r * math.copysign(abs(x) ** 3, x), cy + r * math.copysign(abs(y) ** 3, y)))
    d.polygon(pts, fill=fill)


def wrap(draw, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

W, H, S = 1200, 675, 2          # drawn at 2x, then scaled down for smooth edges
LIME = (185, 255, 102)
CHAR = (25, 26, 35)
GREY = (243, 243, 243)
WHITE = (255, 255, 255)

# topic -> (background, text, accent)
PALETTE = {
    "surveillance": (CHAR, WHITE, LIME),
    "data": (LIME, CHAR, CHAR),
    "ai-courts": (GREY, CHAR, CHAR),
    "deepfakes": (CHAR, WHITE, LIME),
    "platforms": (LIME, CHAR, CHAR),
    "copyright": (GREY, CHAR, CHAR),
    "other": (CHAR, WHITE, LIME),
}
VERSION = "1"


def _icon(d, topic, cx, cy, s, fg, accent, bg):
    lw = int(s * 0.07)
    if topic == "surveillance":                     # an eye
        d.ellipse((cx - s, cy - s * 0.55, cx + s, cy + s * 0.55), outline=fg, width=lw)
        d.ellipse((cx - s * 0.38, cy - s * 0.38, cx + s * 0.38, cy + s * 0.38), fill=accent)
        d.ellipse((cx - s * 0.15, cy - s * 0.15, cx + s * 0.15, cy + s * 0.15), fill=bg)
    elif topic == "data":                           # a padlock
        d.arc((cx - s * 0.45, cy - s * 0.95, cx + s * 0.45, cy + s * 0.05), 180, 360, fill=fg, width=lw)
        d.line((cx - s * 0.45, cy - s * 0.45, cx - s * 0.45, cy - s * 0.1), fill=fg, width=lw)
        d.line((cx + s * 0.45, cy - s * 0.45, cx + s * 0.45, cy - s * 0.1), fill=fg, width=lw)
        d.rounded_rectangle((cx - s * 0.75, cy - s * 0.15, cx + s * 0.75, cy + s * 0.85), radius=int(s * 0.14), fill=fg)
        d.ellipse((cx - s * 0.13, cy + s * 0.18, cx + s * 0.13, cy + s * 0.44), fill=bg)
        d.rectangle((cx - s * 0.05, cy + s * 0.35, cx + s * 0.05, cy + s * 0.62), fill=bg)
    elif topic == "ai-courts":                      # scales of justice
        d.line((cx, cy - s * 0.85, cx, cy + s * 0.75), fill=fg, width=lw)
        d.line((cx - s * 0.85, cy - s * 0.6, cx + s * 0.85, cy - s * 0.6), fill=fg, width=lw)
        for sx in (-0.85, 0.85):
            px = cx + s * sx
            d.line((px, cy - s * 0.6, px - s * 0.3, cy + s * 0.05), fill=fg, width=int(lw * 0.6))
            d.line((px, cy - s * 0.6, px + s * 0.3, cy + s * 0.05), fill=fg, width=int(lw * 0.6))
            d.pieslice((px - s * 0.38, cy - s * 0.25, px + s * 0.38, cy + s * 0.35), 0, 180, fill=LIME if bg != LIME else CHAR)
        d.rounded_rectangle((cx - s * 0.45, cy + s * 0.72, cx + s * 0.45, cy + s * 0.88), radius=int(s * 0.05), fill=fg)
        star(d, cx, cy - s * 0.85, s * 0.16, LIME if bg != LIME else CHAR)
    elif topic == "deepfakes":                      # a face and its copy
        d.ellipse((cx - s * 0.2, cy - s * 0.75, cx + s * 1.0, cy + s * 0.75), outline=accent, width=lw)
        d.ellipse((cx - s * 1.0, cy - s * 0.75, cx + s * 0.2, cy + s * 0.75), fill=fg)
        for ex in (-0.6, -0.2):
            d.ellipse((cx + s * ex - s * 0.08, cy - s * 0.2, cx + s * ex + s * 0.08, cy - s * 0.04), fill=bg)
            d.ellipse((cx + s * (ex + 0.8) - s * 0.08, cy - s * 0.2, cx + s * (ex + 0.8) + s * 0.08, cy - s * 0.04), fill=accent)
    elif topic == "platforms":                      # a phone and a speech bubble
        d.rounded_rectangle((cx - s * 0.85, cy - s * 0.9, cx + s * 0.15, cy + s * 0.9), radius=int(s * 0.16), outline=fg, width=lw)
        d.rounded_rectangle((cx - s * 0.5, cy + s * 0.62, cx - s * 0.2, cy + s * 0.7), radius=4, fill=fg)
        d.rounded_rectangle((cx - s * 0.2, cy - s * 0.55, cx + s * 1.0, cy + s * 0.1), radius=int(s * 0.14), fill=fg)
        d.polygon([(cx + s * 0.05, cy + s * 0.08), (cx + s * 0.3, cy + s * 0.08), (cx + s * 0.02, cy + s * 0.32)], fill=fg)
        for k in range(3):
            x = cx + s * (0.12 + k * 0.28)
            d.ellipse((x - s * 0.07, cy - s * 0.3, x + s * 0.07, cy - s * 0.16), fill=bg)
    elif topic == "copyright":                      # the copyright sign
        d.ellipse((cx - s * 0.9, cy - s * 0.9, cx + s * 0.9, cy + s * 0.9), outline=fg, width=lw)
        d.arc((cx - s * 0.48, cy - s * 0.48, cx + s * 0.48, cy + s * 0.48), 40, 320, fill=fg, width=int(lw * 1.2))
        star(d, cx + s * 0.95, cy - s * 0.8, s * 0.22, LIME if bg != LIME else CHAR)
    else:                                           # the site's star
        star(d, cx, cy, s * 0.9, accent)
        star(d, cx + s * 0.85, cy - s * 0.75, s * 0.22, fg)


def make_cover(path, topic, kicker, title):
    bg, fg, accent = PALETTE.get(topic, PALETTE["other"])
    w, h = W * S, H * S
    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)
    soft = tuple(int(c * 0.82 + (255 if bg == CHAR else 0) * 0.18) if bg == CHAR else int(c * 0.9) for c in bg)

    # orbit rings behind the symbol
    icx, icy, isz = int(w * 0.79), int(h * 0.47), int(h * 0.2)
    for r, width in ((int(h * 0.42), 3), (int(h * 0.31), 2)):
        d.ellipse((icx - r, icy - r, icx + r, icy + r), outline=soft, width=width * S)
    _icon(d, topic, icx, icy, isz, fg, accent, bg)

    # kicker pill
    pad = 72 * S
    kf = grotesk(26 * S, 700)
    kt = kicker.upper()
    kw = d.textlength(kt, font=kf)
    pill_bg, pill_fg = (CHAR, LIME) if bg != CHAR else (LIME, CHAR)
    d.rounded_rectangle((pad, pad, pad + kw + 40 * S, pad + 52 * S), radius=10 * S, fill=pill_bg)
    d.text((pad + 20 * S, pad + 26 * S), kt, font=kf, fill=pill_fg, anchor="lm")

    # title, up to 4 lines in the left column
    max_w = int(w * 0.56)
    for size in (64, 58, 52, 46, 42):
        tf = grotesk(size * S, 600)
        lines = wrap(d, title, tf, max_w)
        if len(lines) <= 4:
            break
    if len(lines) > 4:
        lines = lines[:4]
        lines[-1] = lines[-1].rstrip(".,;:") + "…"
    y = pad + 52 * S + 44 * S
    lh = int(size * S * 1.14)
    for ln in lines:
        d.text((pad, y), ln, font=tf, fill=fg)
        y += lh

    # brand line
    bf = grotesk(24 * S, 700)
    star(d, pad + 14 * S, h - pad + 4 * S, 14 * S, accent if bg != LIME else CHAR)
    d.text((pad + 38 * S, h - pad + 4 * S), "Custos", font=bf, fill=fg, anchor="lm")

    img = img.resize((W, H), Image.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "WEBP", quality=86, method=6)


def build(records, out):
    """Draw any missing or changed covers. Returns {slug: path relative to site root}."""
    out = Path(out)
    stamp_file = out / "images" / "covers" / "stamps.json"
    stamps = json.loads(stamp_file.read_text()) if stamp_file.exists() else {}
    paths = {}
    for r in records:
        rel = f"images/covers/{r['slug']}.webp"
        key = hashlib.sha1(f"{VERSION}|{r['topic']}|{r['kicker']}|{r['title']}".encode()).hexdigest()[:12]
        if stamps.get(r["slug"]) != key or not (out / rel).exists():
            make_cover(out / rel, r["topic"], r["kicker"], r["title"])
            stamps[r["slug"]] = key
        paths[r["slug"]] = rel
    stamp_file.parent.mkdir(parents=True, exist_ok=True)
    stamp_file.write_text(json.dumps(stamps, indent=1, sort_keys=True))
    return paths
