#!/usr/bin/env python3
"""Compose the 27 November 2026 news infographic, pixel by pixel.

The canvas is a 1024x1024 broadsheet: a masthead with the date, a wide
hero banner cropped from the bundled globe illustration, six story rows
(each with a small pictogram chip), and a two-line "Also today" footer.
Everything is drawn with Pillow from the data below — no network, no
randomness, so re-running this file always yields the same entry.png.
"""

import os

from PIL import Image, ImageDraw, ImageFont

FOLDER = os.path.dirname(os.path.abspath(__file__))
SIZE = 1024
MARGIN = 48

# Palette: deep navy paper, gold rules, teal as the second accent.
PAPER = (11, 26, 48)
SHADE = (8, 19, 36)
GOLD = (232, 185, 74)
TEAL = (31, 168, 160)
HEAD_INK = (245, 247, 250)
BODY_INK = (199, 210, 224)
CHIP_INK = (11, 26, 48)
HAIRLINE = (38, 58, 86)

FONT_FILES = ("DejaVuSans-Bold.ttf", "DejaVuSans.ttf")
FONT_DIRS = (
    "/usr/share/fonts/truetype/dejavu/",
    "/usr/share/fonts/truetype/liberation/",
    "/usr/share/fonts/truetype/noto/",
)


def load_font(bold, size):
    wanted = FONT_FILES[0] if bold else FONT_FILES[1]
    for folder in FONT_DIRS:
        candidate = os.path.join(folder, wanted)
        if os.path.exists(candidate):
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def spaced(draw, origin, text, font, fill, tracking=5):
    """Letter-spaced text for the masthead kicker."""
    x, y = origin
    for char in text:
        draw.text((x, y), char, font=font, fill=fill)
        x += draw.textlength(char, font=font) + tracking


def fitted(draw, text, font, limit):
    """Trim text with an ellipsis until it fits the given width."""
    if draw.textlength(text, font=font) <= limit:
        return text
    trimmed = text
    while trimmed and draw.textlength(trimmed + "…", font=font) > limit:
        trimmed = trimmed[:-1]
    return trimmed + "…"


# --- Story data: (kicker, headline, summary, pictogram, chip colour) ---
ROWS = [
    ("INDONESIA  ·  DISASTER",
     "Flood traps illegal gold mine, 13 dead",
     "Thirteen more miners feared trapped underground as rescue efforts intensify.",
     "droplet", GOLD),
    ("KUWAIT  ·  MIDDLE EAST",
     "Kuwait intercepts Iranian drones",
     "Four hurt by falling debris; two Italian technicians killed in a drone strike.",
     "quadcopter", TEAL),
    ("FRANKFURT  ·  ECONOMY",
     "New chief for the European Central Bank",
     "Spain's Pablo Hernández de Cos is elected to succeed Christine Lagarde.",
     "euro", GOLD),
    ("SERBIA  ·  POLITICS",
     "Serbia sets presidential vote for 27 Dec",
     "Parliament calls the election after Aleksandar Vučić resigned in September.",
     "ballot", TEAL),
    ("DR CONGO  ·  HEALTH",
     "Ebola cases pass 12,000 in Congo",
     "Violence forces response teams to evacuate as the outbreak keeps growing.",
     "medic", GOLD),
    ("SPORT  ·  TENNIS",
     "Alcaraz beats Zverev to lift ATP Finals",
     "A 6-2, 7-6(9-7) win gives the Spaniard his first title at the season finale.",
     "cup", TEAL),
]

FOOTER_LINES = (
    "Houthi missiles bound for Riyadh intercepted  ·  Trump: Putin welcome at the G20",
    "North Korea's Kim urges wider nuclear deployment  ·  London hit by 24-hour Tube strike",
)


def glyph(draw, kind, left, top, ink):
    """Draw one 60x60 pictogram inside the chip at (left, top)."""
    if kind == "droplet":
        draw.polygon([(left + 30, top + 3), (left + 43, top + 25),
                      (left + 17, top + 25)], fill=ink)
        draw.pieslice([left + 16, top + 12, left + 44, top + 40], 0, 360,
                      fill=ink)
        for wave_y, phase in ((45, 0), (53, 5)):
            points = []
            for px in range(8, 54, 4):
                lift = 3 if ((px + phase) // 8) % 2 else 0
                points.append((left + px, top + wave_y + lift))
            draw.line(points, fill=ink, width=3)
    elif kind == "quadcopter":
        draw.rounded_rectangle([left + 22, top + 24, left + 38, top + 38],
                               radius=4, fill=ink)
        draw.ellipse([left + 27, top + 36, left + 33, top + 42], fill=ink)
        for cx, cy in ((14, 14), (46, 14), (14, 48), (46, 48)):
            draw.line([(left + 30, top + 31), (left + cx, top + cy)],
                      fill=ink, width=3)
            draw.ellipse([left + cx - 8, top + cy - 3,
                          left + cx + 8, top + cy + 3], fill=ink)
    elif kind == "euro":
        draw.ellipse([left + 8, top + 6, left + 52, top + 54], fill=ink)
        sign = load_font(True, 32)
        width = draw.textlength("€", font=sign)
        draw.text((left + 30 - width / 2, top + 12), "€", font=sign,
                  fill=SHADE)
    elif kind == "ballot":
        draw.polygon([(left + 22, top + 6), (left + 40, top + 6),
                      (left + 40, top + 26), (left + 22, top + 26)],
                     fill=ink)
        draw.rectangle([left + 10, top + 26, left + 50, top + 32], fill=ink)
        draw.rectangle([left + 12, top + 32, left + 48, top + 54], fill=ink)
        draw.rectangle([left + 24, top + 28, left + 36, top + 30], fill=SHADE)
    elif kind == "medic":
        draw.rectangle([left + 24, top + 10, left + 36, top + 50], fill=ink)
        draw.rectangle([left + 10, top + 24, left + 50, top + 36], fill=ink)
    elif kind == "cup":
        draw.pieslice([left + 14, top + 8, left + 46, top + 38], 0, 180,
                      fill=ink)
        draw.rectangle([left + 14, top + 8, left + 46, top + 20], fill=ink)
        draw.arc([left + 6, top + 12, left + 18, top + 30], 90, 270,
                 fill=ink, width=4)
        draw.arc([left + 42, top + 12, left + 54, top + 30], 270, 90,
                 fill=ink, width=4)
        draw.rectangle([left + 27, top + 38, left + 33, top + 48], fill=ink)
        draw.rectangle([left + 20, top + 48, left + 40, top + 54], fill=ink)


def banner(canvas, box):
    """Paste the hero art into the banner box, centred on the globe."""
    x, y, w, h = box
    art = Image.open(os.path.join(FOLDER, "hero.png")).convert("RGB")
    scaled = art.resize((w, round(art.height * w / art.width)),
                        Image.LANCZOS)
    middle = round(scaled.height * 0.48)
    top = min(max(middle - h // 2, 0), scaled.height - h)
    piece = scaled.crop((0, top, w, top + h))
    stencil = Image.new("L", (w, h), 0)
    ImageDraw.Draw(stencil).rounded_rectangle([0, 0, w, h], radius=18,
                                              fill=255)
    canvas.paste(piece, (x, y), stencil)
    ImageDraw.Draw(canvas).rounded_rectangle(
        [x, y, x + w, y + h], radius=18, outline=GOLD, width=2)


def render():
    canvas = Image.new("RGB", (SIZE, SIZE), PAPER)
    pen = ImageDraw.Draw(canvas)

    # Masthead
    spaced(pen, (MARGIN, 26), "THE WORLD IN ONE DAY",
           load_font(True, 27), GOLD)
    pen.text((MARGIN, 58), "Friday, 27 November 2026",
             font=load_font(True, 50), fill=HEAD_INK)
    pen.line([(MARGIN, 122), (SIZE - MARGIN, 122)], fill=GOLD, width=3)

    # Hero banner under the masthead
    banner(canvas, (MARGIN, 136, SIZE - 2 * MARGIN, 272))
    pen = ImageDraw.Draw(canvas)

    # Six story rows
    kicker_f = load_font(True, 19)
    head_f = load_font(True, 29)
    body_f = load_font(False, 21)
    cursor = 428
    for kicker, headline, summary, icon, chip in ROWS:
        pen.rounded_rectangle([MARGIN, cursor, MARGIN + 60, cursor + 60],
                              radius=14, fill=chip)
        glyph(pen, icon, MARGIN, cursor, CHIP_INK)
        text_x = MARGIN + 80
        pen.text((text_x, cursor - 1), kicker, font=kicker_f, fill=GOLD)
        pen.text((text_x, cursor + 21), headline, font=head_f,
                 fill=HEAD_INK)
        pen.text((text_x, cursor + 51),
                 fitted(pen, summary, body_f, SIZE - MARGIN - text_x),
                 font=body_f, fill=BODY_INK)
        cursor += 80

    # Footer
    pen.line([(MARGIN, 916), (SIZE - MARGIN, 916)], fill=HAIRLINE, width=2)
    pen.text((MARGIN, 928), "ALSO TODAY", font=kicker_f, fill=GOLD)
    foot_f = load_font(False, 20)
    for index, line in enumerate(FOOTER_LINES):
        pen.text((MARGIN, 952 + 26 * index),
                 fitted(pen, line, foot_f, SIZE - 2 * MARGIN),
                 font=foot_f, fill=BODY_INK)

    target = os.path.join(FOLDER, "entry.png")
    canvas.save(target, format="PNG", optimize=True)
    print("wrote", target, os.path.getsize(target), "bytes")


if __name__ == "__main__":
    render()
