"""Render original cue cards for a narrated archive review with Pillow."""

from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1920, 1080
INK = "#fbf3e4"
MUTED = "#bcb1ad"
ACCENT = "#ff8a73"
RIM = "#58484d"
PANEL = "#222024"
REVEALED = "#34292d"
FAINT = "#31292c"

MODULE_FORMS = {
    "opening": "archive",
    "neuro": "circuit",
    "models": "model",
    "guest": "dialogue",
    "fundamentals": "sequence",
    "community": "network",
    "symposium": "network",
    "field-test": "branch",
    "roundtables": "dialogue",
}


@lru_cache(maxsize=64)
def font(size, face="body"):
    names = {
        "body": ("Arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"),
        "medium": ("Arial Bold.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"),
        "display": ("Georgia.ttf", "LiberationSerif-Regular.ttf", "DejaVuSerif.ttf"),
    }[face]
    roots = (
        Path("/System/Library/Fonts/Supplemental"),
        Path("/usr/share/fonts/truetype/dejavu"),
        Path("/usr/share/fonts/truetype/liberation"),
        Path("/usr/share/fonts/truetype/liberation2"),
        Path("C:/Windows/Fonts"),
    )
    for name in names:
        for candidate in (name, *(root / name for root in roots)):
            try:
                return ImageFont.truetype(str(candidate), size)
            except OSError:
                continue
    return ImageFont.load_default(size=size)


def _fit(draw, content, *, face, width, max_lines, start, floor):
    for size in range(start, floor - 1, -2):
        typeface = font(size, face)
        lines, line = [], ""
        for word in content.split():
            candidate = f"{line} {word}" if line else word
            if line and draw.textlength(candidate, font=typeface) > width:
                lines.append(line)
                line = word
            else:
                line = candidate
        if line:
            lines.append(line)
        if len(lines) <= max_lines and all(draw.textlength(x, font=typeface) <= width for x in lines):
            return lines, typeface, size
    raise ValueError(f"Text does not fit on a cue card: {content!r}")


@lru_cache(maxsize=1)
def _background():
    low = Image.new("RGB", (160, 90))
    points = []
    for y in range(90):
        for x in range(160):
            glow = max(0, 1 - ((x - 137) / 104) ** 2 - ((y - 19) / 82) ** 2)
            points.append((int(18 + 24 * glow), int(17 + 11 * glow), int(20 + 11 * glow)))
    low.putdata(points)
    return low.resize((WIDTH, HEIGHT), Image.Resampling.BICUBIC)


def _center(draw, v, content, size=24, fill=INK):
    draw.text(v, content, anchor="mm", font=font(size, "medium"), fill=fill)


def _node(draw, x, y, radius, active):
    draw.ellipse((x - radius, y - radius, x + radius, y + radius),
                 fill=REVEALED if active else PANEL, outline=ACCENT if active else RIM, width=3)
    if active:
        draw.ellipse((x - 6, y - 6, x + 6, y + 6), fill=ACCENT)


def _arrow(draw, start, end, active):
    x1, y1 = start
    x2, y2 = end
    dx, dy = x2 - x1, y2 - y1
    length = (dx * dx + dy * dy) ** .5
    ux, uy = dx / length, dy / length
    color = ACCENT if active else RIM
    draw.line((x1, y1, x2, y2), fill=color, width=4)
    draw.polygon([(x2, y2), (x2 - 17 * ux + 8 * uy, y2 - 17 * uy - 8 * ux),
                  (x2 - 17 * ux - 8 * uy, y2 - 17 * uy + 8 * ux)], fill=color)


def _folio(draw, form, stage, card_number):
    x0, y0, x1, y1 = 1308, 334, 1820, 831
    draw.rounded_rectangle((x0, y0, x1, y1), radius=17, fill=PANEL, outline=RIM, width=2)
    for x in range(x0 + 48, x1 - 22, 53):
        for y in range(y0 + 61, y1 - 29, 47):
            draw.ellipse((x, y, x + 2, y + 2), fill=RIM)

    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if form == "counts":
        draw.text((1350, 405), "166 archive records", anchor="lt", font=font(32, "medium"), fill=INK)
        choices = (("Fundamentals", 65), ("Symposium", 44), ("Other nine series", 57))
        for i, (label, count) in enumerate(choices):
            y = 488 + i * 91
            draw.line((1350, y + 45, 1776, y + 45), fill=RIM, width=3)
            if stage > i:
                draw.text((1350, y), label, anchor="lt", font=font(23), fill=INK)
                draw.text((1776, y), str(count), anchor="rt", font=font(23, "medium"), fill=INK)
                draw.rounded_rectangle((1350, y + 35, 1350 + int(count * 426 / 65), y + 56),
                                       radius=6, fill=ACCENT if i == 0 else "#ac605a")
        return
    if form in {"archive", "sequence"}:
        widths = (248, 195, 158) if form == "archive" else (192, 192, 192)
        for i, width in enumerate(widths):
            x, y = cx - 113 + i * 45, cy - 90 + i * 55
            active = stage > i
            draw.rounded_rectangle((x, y, x + width, y + 117), radius=10,
                                   fill=REVEALED if active else PANEL, outline=ACCENT if active else RIM, width=3)
            draw.line((x + 19, y + 80, x + width - 22, y + 80), fill=RIM, width=2)
            if active:
                draw.rectangle((x + 20, y + 26, x + 54, y + 31), fill=ACCENT)
        return
    if form == "dialogue":
        for i, (dx, dy) in enumerate(((-126, -88), (2, -8), (-65, 90))):
            x, y = cx + dx, cy + dy
            color = ACCENT if stage > i else RIM
            draw.rounded_rectangle((x, y, x + 172, y + 81), radius=17, fill=PANEL, outline=color, width=3)
            for j in range(3):
                px = x + 46 + j * 31
                draw.ellipse((px, y + 34, px + 9, y + 43), fill=color)
        return
    if form == "branch":
        positions = ((cx - 117, cy), (cx + 110, cy - 94), (cx + 110, cy + 94))
        for i, (x, y) in enumerate(positions[1:], 1):
            _arrow(draw, (cx - 77, cy), (x - 27, y), stage > i)
        for i, (x, y) in enumerate(positions):
            _node(draw, x, y, 27, stage > i)
        return
    if form in {"model", "circuit"}:
        positions = [(cx + round(127 * cos(2 * pi * i / 3 - pi / 2)),
                      cy + round(127 * sin(2 * pi * i / 3 - pi / 2))) for i in range(3)]
        for i, (x, y) in enumerate(positions):
            nx, ny = positions[(i + 1) % 3] if form == "model" else (cx, cy)
            start = (int(.82 * x + .18 * nx), int(.82 * y + .18 * ny))
            end = (int(.19 * x + .81 * nx), int(.19 * y + .81 * ny))
            _arrow(draw, start, end, stage > i)
        if form == "circuit":
            _node(draw, cx, cy, 18, stage == 3)
        for i, (x, y) in enumerate(positions):
            _node(draw, x, y, 23, stage > i)
        return
    angle = pi / 6 if card_number % 2 else -pi / 6
    for radius in (50, 109, 151):
        draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), outline=RIM, width=2)
    for i in range(6):
        theta = pi * i / 3 + angle
        x = cx + round(144 * cos(theta))
        y = cy + round(144 * sin(theta))
        draw.line((cx, cy, x, y), fill=ACCENT if stage > i // 2 else RIM, width=2)
        _node(draw, x, y, 16, stage > i // 2)
    _node(draw, cx, cy, 21, stage > 0)


def _line_card(draw, content, row, visible):
    x0, y0 = 98, 451 + row * 127
    draw.rounded_rectangle((x0, y0, 1255, y0 + 105), radius=13,
                           fill=REVEALED if visible else FAINT, outline=RIM, width=2)
    draw.rectangle((x0, y0 + 26, x0 + 5, y0 + 79), fill=ACCENT if visible else RIM)
    _center(draw, (150, y0 + 52), f"{row + 1:02}", fill=ACCENT if visible else "#7d6d70")
    if not visible:
        return
    wrapped, typeface, size = _fit(draw, content, face="body", width=982, max_lines=2, start=44, floor=26)
    y = y0 + 53 - (len(wrapped) * size * 1.07) / 2
    for line in wrapped:
        draw.text((208, y), line, anchor="lt", fill=INK, font=typeface)
        y += size * 1.07


def _progress(draw, count, current):
    x0, y, gap, available = 1308, 900, 11, 314
    width = max(2, (available - gap * (count - 1)) / count)
    for index in range(count):
        start = x0 + index * (width + gap)
        color = ACCENT if index + 1 == current else "#7f5151" if index + 1 < current else RIM
        draw.rounded_rectangle((start, y - 3, start + width, y + 3), radius=3, fill=color)
    draw.text((1820, y), f"{current:02} / {count:02}", anchor="rm", fill=MUTED, font=font(23, "medium"))


def render(module, card, card_number, variant, destination):
    """Save a 1080p RGB PNG with zero to three cumulative, speech-aligned notes.

    Card numbers are one-based within a module. Variant is the count of
    visible lines. The lower 130 pixels are reserved for subtitles.
    """
    lines, count = card["lines"], len(module["cards"])
    if not (1 <= card_number <= count <= 30 and 2 <= len(lines) <= 3 and 0 <= variant <= len(lines)):
        raise ValueError("Cue number or reveal stage is outside the supported range")
    image = _background().copy()
    draw = ImageDraw.Draw(image)
    draw.rectangle((98, 89, 144, 96), fill=ACCENT)
    draw.text((163, 93), "ACTIVE INFERENCE INSTITUTE  /  2026 REVIEWSTREAM",
              anchor="lm", font=font(28, "medium"), fill=ACCENT)
    draw.line((98, 144, 1820, 144), fill=RIM, width=2)
    title, typeface, size = _fit(draw, card["title"], face="display", width=1540,
                                max_lines=2, start=90, floor=58)
    for index, line in enumerate(title):
        draw.text((98, 187 + index * size * 1.02), line, font=typeface, fill=INK, anchor="lt")
    _, subfont, _ = _fit(draw, module["title"], face="medium", width=1160,
                         max_lines=1, start=27, floor=19)
    draw.text((99, 404), module["title"], anchor="lm", font=subfont, fill=MUTED)
    form = MODULE_FORMS.get(module["id"], "model")
    if module["id"] == "opening" and card["title"] == "Formats have different jobs":
        form = "counts"
    _folio(draw, form, variant, card_number)
    for row, line in enumerate(lines):
        _line_card(draw, line, row, row < variant)

    draw.line((98, 858, 1820, 858), fill=RIM, width=2)
    sources = len(set(card.get("sources", ())))
    credit = f"{sources} reference{'s' if sources != 1 else ''} in the show notes" if sources else ""
    draw.text((99, 900), credit, anchor="lm", fill=MUTED, font=font(25))
    _progress(draw, count, card_number)
    draw.rectangle((0, 947, WIDTH, HEIGHT), fill="#141216")
    image.save(destination, format="PNG", compress_level=3)
