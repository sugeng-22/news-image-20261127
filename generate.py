#!/usr/bin/env python3
"""Render the news infographic for Friday 27 November 2026.

Deterministic, standard library + Pillow only, no network. Reads the
bundled hero illustration (hero.png, an AI-generated flat illustration
with no text) and composes the full 1024x1024 infographic: header with
the date, the hero banner, six story rows with drawn pictograms, and an
"Also today" footer. Run: python3 generate.py -> writes entry.png next
to this file.
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

NAVY = (11, 26, 48)
NAVY_DARK = (8, 19, 36)
GOLD = (232, 185, 74)
TEAL = (31, 168, 160)
WHITE = (245, 247, 250)
GREY = (199, 210, 224)
INK = (11, 26, 48)


def font(name, size):
    """Resolve a TrueType font, trying DejaVu then Liberation then Noto."""
    bases = [
        "/usr/share/fonts/truetype/dejavu/",
        "/usr/share/fonts/truetype/liberation/",
        "/usr/share/fonts/truetype/noto/",
    ]
    for base in bases:
        path = os.path.join(base, name)
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


F_KICKER = lambda s: font("DejaVuSans-Bold.ttf", s)
F_TITLE = lambda s: font("DejaVuSans-Bold.ttf", s)
F_TAG = lambda s: font("DejaVuSans-Bold.ttf", s)
F_HEAD = lambda s: font("DejaVuSans-Bold.ttf", s)
F_BODY = lambda s: font("DejaVuSans.ttf", s)

STORIES = [
    {
        "tag": "INDONESIA  ·  DISASTER",
        "head": "Flood traps illegal gold mine, 13 dead",
        "body": "Thirteen more miners feared trapped underground as rescue efforts intensify.",
        "icon": "wave",
        "accent": GOLD,
    },
    {
        "tag": "KUWAIT  ·  MIDDLE EAST",
        "head": "Kuwait intercepts Iranian drones",
        "body": "Four hurt by falling debris; two Italian technicians killed in a drone strike.",
        "icon": "drone",
        "accent": TEAL,
    },
    {
        "tag": "FRANKFURT  ·  ECONOMY",
        "head": "New chief for the European Central Bank",
        "body": "Spain's Pablo Hernández de Cos is elected to succeed Christine Lagarde.",
        "icon": "coin",
        "accent": GOLD,
    },
    {
        "tag": "SERBIA  ·  POLITICS",
        "head": "Serbia sets presidential vote for 27 Dec",
        "body": "Parliament calls the election after Aleksandar Vučić resigned in September.",
        "icon": "vote",
        "accent": TEAL,
    },
    {
        "tag": "DR CONGO  ·  HEALTH",
        "head": "Ebola cases pass 12,000 in Congo",
        "body": "Violence forces response teams to evacuate as the outbreak keeps growing.",
        "icon": "cross",
        "accent": GOLD,
    },
    {
        "tag": "SPORT  ·  TENNIS",
        "head": "Alcaraz beats Zverev to lift ATP Finals",
        "body": "A 6-2, 7-6(9-7) win gives the Spaniard his first title at the season finale.",
        "icon": "trophy",
        "accent": TEAL,
    },
]

ALSO_TODAY = [
    "Houthi missiles bound for Riyadh intercepted  ·  Trump: Putin welcome at the G20",
    "North Korea's Kim urges wider nuclear deployment  ·  London hit by 24-hour Tube strike",
]


def draw_spaced(draw, xy, text, fnt, fill, spacing=4):
    """Draw text with letter spacing (for the kicker line)."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + spacing
    return x


def truncate(draw, text, fnt, max_w):
    """Shorten text with an ellipsis so it fits max_w pixels."""
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    while text and draw.textlength(text + "…", font=fnt) > max_w:
        text = text[:-1]
    return text + "…"


def icon_wave(d, x, y, s, fg):
    # A droplet over two wave lines: flood water.
    d.polygon([(x + 30, y + 4), (x + 42, y + 24), (x + 18, y + 24)], fill=fg)
    d.pieslice([x + 17, y + 12, x + 43, y + 38], 0, 360, fill=fg)
    for wy, off in ((44, 0), (52, 6)):
        pts = []
        for px in range(8, 53, 4):
            pts.append((x + px, y + wy + (3 if ((px + off) // 8) % 2 else 0)))
        d.line(pts, fill=fg, width=3)


def icon_drone(d, x, y, s, fg):
    # Quadcopter: central body, four arms, rotor discs.
    d.rounded_rectangle([x + 22, y + 24, x + 38, y + 38], radius=4, fill=fg)
    for (cx, cy) in ((14, 14), (46, 14), (14, 48), (46, 48)):
        d.line([(x + 30, y + 31), (x + cx, y + cy)], fill=fg, width=3)
        d.ellipse([x + cx - 8, y + cy - 3, x + cx + 8, y + cy + 3], fill=fg)


def icon_coin(d, x, y, s, fg):
    d.ellipse([x + 8, y + 6, x + 52, y + 54], fill=fg)
    fnt = font("DejaVuSans-Bold.ttf", 32)
    tw = d.textlength("€", font=fnt)
    d.text((x + 30 - tw / 2, y + 12), "€", font=fnt, fill=NAVY_DARK)


def icon_vote(d, x, y, s, fg):
    # Ballot paper sliding into a box.
    d.polygon([(x + 22, y + 6), (x + 40, y + 6), (x + 40, y + 26),
               (x + 22, y + 26)], fill=fg)
    d.rectangle([x + 10, y + 26, x + 50, y + 32], fill=fg)
    d.rectangle([x + 12, y + 32, x + 48, y + 54], fill=fg)
    d.rectangle([x + 24, y + 28, x + 36, y + 30], fill=NAVY_DARK)


def icon_cross(d, x, y, s, fg):
    d.rectangle([x + 24, y + 10, x + 36, y + 50], fill=fg)
    d.rectangle([x + 10, y + 24, x + 50, y + 36], fill=fg)


def icon_trophy(d, x, y, s, fg):
    d.pieslice([x + 14, y + 8, x + 46, y + 38], 0, 180, fill=fg)
    d.rectangle([x + 14, y + 8, x + 46, y + 20], fill=fg)
    d.arc([x + 6, y + 12, x + 18, y + 30], 90, 270, fill=fg, width=4)
    d.arc([x + 42, y + 12, x + 54, y + 30], 270, 90, fill=fg, width=4)
    d.rectangle([x + 27, y + 38, x + 33, y + 48], fill=fg)
    d.rectangle([x + 20, y + 48, x + 40, y + 54], fill=fg)


ICONS = {
    "wave": icon_wave,
    "drone": icon_drone,
    "coin": icon_coin,
    "vote": icon_vote,
    "cross": icon_cross,
    "trophy": icon_trophy,
}


def hero_band(img, x, y, w, h):
    """Centre-crop the hero art to the banner box, keeping the globe."""
    art = Image.open(os.path.join(HERE, "hero.png")).convert("RGB")
    # Scale so the width matches, then take a band centred on the globe.
    scaled = art.resize((w, int(art.height * w / art.width)), Image.LANCZOS)
    globe_cy = int(scaled.height * 0.48)
    top = max(0, min(scaled.height - h, globe_cy - h // 2))
    band = scaled.crop((0, top, w, top + h))
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, w, h], radius=18, fill=255)
    img.paste(band, (x, y), mask)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x, y, x + w, y + h], radius=18,
                        outline=GOLD, width=2)


def main():
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)

    # Header
    draw_spaced(d, (48, 26), "THE WORLD IN ONE DAY", F_KICKER(27), GOLD, 5)
    d.text((48, 58), "Friday, 27 November 2026",
           font=F_TITLE(50), fill=WHITE)
    d.line([(48, 122), (976, 122)], fill=GOLD, width=3)

    # Hero banner
    hero_band(img, 48, 136, 928, 272)
    d = ImageDraw.Draw(img)

    # Story rows
    y = 428
    row_h, gap = 74, 6
    for story in STORIES:
        # Icon chip
        d.rounded_rectangle([48, y, 108, y + 60], radius=14,
                            fill=story["accent"])
        ICONS[story["icon"]](d, 48, y, 60, INK)
        tx = 128
        d.text((tx, y - 1), story["tag"], font=F_TAG(19), fill=GOLD)
        d.text((tx, y + 21), story["head"], font=F_HEAD(29), fill=WHITE)
        body = truncate(d, story["body"], F_BODY(21), 976 - tx)
        d.text((tx, y + 51), body, font=F_BODY(21), fill=GREY)
        y += row_h + gap

    # Footer
    d.line([(48, 916), (976, 916)], fill=(38, 58, 86), width=2)
    d.text((48, 928), "ALSO TODAY", font=F_TAG(19), fill=GOLD)
    d.text((48, 952), truncate(d, ALSO_TODAY[0], F_BODY(20), 928),
           font=F_BODY(20), fill=GREY)
    d.text((48, 978), truncate(d, ALSO_TODAY[1], F_BODY(20), 928),
           font=F_BODY(20), fill=GREY)

    out = os.path.join(HERE, "entry.png")
    img.save(out, format="PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
