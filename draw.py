#!/usr/bin/env python3
"""Draw the entry image: a one-page newspaper front page summing up the
world news of Sunday 29 November 2026.

Drawn with PIL primitives and set in DejaVu; the lead photo is an
AI-generated illustration (hero.png, made in this session, no text in it),
pasted in as a press photo. No network, no fetched assets. Re-running this
file reproduces entry.png byte-for-byte. Output: entry.png, 1024x1024,
under 1 MiB."""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (251, 247, 239)
INK = (22, 22, 22)
NAVY = (18, 44, 88)
CRIMSON = (176, 32, 32)
GOLD = (182, 136, 42)
GREEN = (12, 100, 36)
TEAL = (13, 94, 90)
GREY = (96, 96, 96)
CARD = (255, 255, 255)
CREAM = (239, 232, 217)
SKY = (64, 128, 180)
RUST = (150, 74, 28)

FDIR = "/usr/share/fonts/truetype/dejavu/"


def serif_b(size):
    return ImageFont.truetype(FDIR + "DejaVuSerif-Bold.ttf", size)


def serif(size):
    return ImageFont.truetype(FDIR + "DejaVuSerif.ttf", size)


def sans_b(size):
    return ImageFont.truetype(FDIR + "DejaVuSans-Bold.ttf", size)


def sans(size):
    return ImageFont.truetype(FDIR + "DejaVuSans.ttf", size)


def wrap(d, text, font, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, x, y, lines, font, fill, leading):
    for line in lines:
        d.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


# ---------- pictograms: small drawn icons, one per story ----------
def icon_ballot(d, x, y, s, col):
    d.rectangle([x + s * 0.14, y + s * 0.42, x + s * 0.86, y + s * 0.92],
                outline=col, width=4)
    d.line([x + s * 0.32, y + s * 0.42, x + s * 0.68, y + s * 0.42],
           fill=col, width=4)
    d.line([x + s * 0.26, y + s * 0.24, x + s * 0.42, y + s * 0.38],
           fill=col, width=5)
    d.line([x + s * 0.42, y + s * 0.38, x + s * 0.76, y + s * 0.04],
           fill=col, width=5)


def icon_ship(d, x, y, s, col):
    d.polygon([(x + s * 0.08, y + s * 0.55), (x + s * 0.92, y + s * 0.55),
               (x + s * 0.78, y + s * 0.82), (x + s * 0.22, y + s * 0.82)],
              outline=col, width=4)
    d.line([x + s * 0.50, y + s * 0.55, x + s * 0.50, y + s * 0.12],
           fill=col, width=4)
    d.polygon([(x + s * 0.50, y + s * 0.14), (x + s * 0.82, y + s * 0.42),
               (x + s * 0.50, y + s * 0.42)], fill=col)
    for wy in (0.90,):
        d.arc([x, y + s * wy, x + s * 0.45, y + s * wy + s * 0.14],
              0, 180, fill=col, width=3)
        d.arc([x + s * 0.55, y + s * wy, x + s, y + s * wy + s * 0.14],
              0, 180, fill=col, width=3)


def icon_drone(d, x, y, s, col):
    cx, cy = x + s * 0.5, y + s * 0.5
    for px, py in [(0.16, 0.16), (0.84, 0.16), (0.16, 0.84), (0.84, 0.84)]:
        d.ellipse([x + s * px - 7, y + s * py - 7, x + s * px + 7,
                   y + s * py + 7], outline=col, width=3)
    d.line([x + s * 0.16, y + s * 0.16, x + s * 0.84, y + s * 0.84],
           fill=col, width=4)
    d.line([x + s * 0.84, y + s * 0.16, x + s * 0.16, y + s * 0.84],
           fill=col, width=4)
    d.rectangle([cx - 11, cy - 8, cx + 11, cy + 8], fill=col)


def icon_blast(d, x, y, s, col):
    cx, cy = x + s * 0.5, y + s * 0.52
    pts = []
    import math
    for i in range(16):
        r = s * 0.46 if i % 2 == 0 else s * 0.20
        a = math.pi * i / 8 - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=col)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=PAPER)


def icon_cross(d, x, y, s, col):
    d.ellipse([x + s * 0.06, y + s * 0.06, x + s * 0.94, y + s * 0.94],
              fill=col)
    d.rectangle([x + s * 0.44, y + s * 0.20, x + s * 0.56, y + s * 0.80],
                fill=(255, 255, 255))
    d.rectangle([x + s * 0.20, y + s * 0.44, x + s * 0.80, y + s * 0.56],
                fill=(255, 255, 255))


def icon_waves(d, x, y, s, col):
    d.polygon([(x + s * 0.10, y + s * 0.62), (x + s * 0.50, y + s * 0.30),
               (x + s * 0.90, y + s * 0.62), (x + s * 0.72, y + s * 0.86),
               (x + s * 0.28, y + s * 0.86)], outline=col, width=4)
    d.line([x + s * 0.50, y + s * 0.30, x + s * 0.50, y + s * 0.10],
           fill=col, width=4)
    d.arc([x, y + s * 0.86, x + s * 0.45, y + s + s * 0.10],
          0, 180, fill=col, width=3)
    d.arc([x + s * 0.55, y + s * 0.86, x + s, y + s + s * 0.10],
          0, 180, fill=col, width=3)


ICONS = {
    "ballot": icon_ballot,
    "ship": icon_ship,
    "drone": icon_drone,
    "blast": icon_blast,
    "cross": icon_cross,
    "waves": icon_waves,
}

STORIES = [
    ("TAIWAN", NAVY, "ballot",
     "KMT sweeps local polls; nuclear vote passes",
     "Opposition KMT takes 11 of 22 mayor and county posts to the DPP's 10; "
     "the nuclear-power referendum passes, 7.43m yes to 4.56m no."),
    ("STRAIT OF HORMUZ", TEAL, "ship",
     "Two more tankers hit mines and burn",
     "Iran's IRGC Navy says two tankers exploded and caught fire after "
     "striking mines near Khasab port and on an offshore route."),
    ("KUWAIT", CRIMSON, "drone",
     "Two Italians killed in drone attack",
     "Antonio Saccoccio, 65, and Emanuele Lo Russo, 36, die from debris of "
     "intercepted drones at a military site; a Kuwaiti and a Pakistani hurt."),
    ("AFGHANISTAN", RUST, "blast",
     "School blast kills 10, wounds 110",
     "An explosion at a mining-explosives depot beside a school in Asadabad, "
     "Kunar, kills 10 and wounds 110 \u2014 most of them children."),
    ("GAZA", CRIMSON, "cross",
     "Funerals for two MSF watchmen killed",
     "Funerals in Gaza City for the two MSF watchmen shot outside a clinic "
     "on Friday night; MSF staff killed in Gaza now number 17."),
    ("UKRAINE", NAVY, "waves",
     "Zelensky: sea-drone strike was solo",
     "President Zelensky confirms the sea-drone strike that sank the Russian "
     "corvette Merkury on 22 November was run without EU coordination."),
]

ALSO = ("ALSO TODAY \u2014 Davis Cup: Spain beats Britain 2\u20130 into the final "
       "\u00b7 Hackers breach the US Air Force's Cloud One platform, Reuters "
       "reports \u00b7 Macy's 100th Thanksgiving parade steps off after a storm "
       "delay \u00b7 5.0 quake rattles Los Angeles \u00b7 Myanmar airstrikes kill "
       "about 60, 21 of them at a wedding \u00b7 Netanyahu offers rival Eisenkot "
       "first turn as PM in unity talks")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 28  # margin

    # masthead
    d.text((W // 2, 18), "THE WORLD TODAY", font=serif_b(56),
           fill=INK, anchor="ma")
    d.line([mx, 92, W - mx, 92], fill=INK, width=3)
    d.text((W // 2, 100), "SUNDAY  \u00b7  29 NOVEMBER 2026",
           font=sans_b(24), fill=CRIMSON, anchor="ma")
    d.text((W // 2, 132), "The day's world news, in one page",
           font=serif(17), fill=GREY, anchor="ma")

    # hero photo
    hero = Image.open("hero.png").convert("RGB")
    hero = hero.resize((968, 252), Image.LANCZOS)
    img.paste(hero, (mx, 162))
    d.rectangle([mx, 162, W - mx, 414], outline=INK, width=2)
    # caption strip over the photo's foot
    strip = Image.new("RGB", (968, 34), (18, 18, 18))
    img.paste(strip, (mx, 380))
    d.text((mx + 12, 386),
           "SPAIN VOTES \u2014 voters queue at dawn in Madrid as polls open",
           font=sans_b(16), fill=(255, 255, 255))

    # lead headline + deck
    d.text((W // 2, 426), "Spain votes in snap election",
           font=serif_b(40), fill=INK, anchor="ma")
    d.text((W // 2, 476),
           "38.7 million eligible \u00b7 350 Congress seats \u00b7 polls favour "
           "the conservative People's Party",
           font=sans(16), fill=GREY, anchor="ma")

    # story grid: 2 columns x 3 rows
    col_w, row_h, gap = 474, 138, 20
    gx, gy = mx, 504
    for i, (kicker, col, icon, head, body) in enumerate(STORIES):
        x = gx + (i % 2) * (col_w + gap)
        y = gy + (i // 2) * (row_h + 12)
        d.rectangle([x, y, x + col_w, y + row_h], fill=CARD,
                    outline=(200, 192, 176), width=1)
        d.line([x, y, x + col_w, y], fill=col, width=4)
        ICONS[icon](d, x + col_w - 58, y + 12, 44, col)
        d.text((x + 14, y + 12), kicker, font=sans_b(14), fill=col)
        hl = wrap(d, head, serif_b(19), col_w - 86)
        yy = draw_lines(d, x + 14, y + 34, hl[:2], serif_b(19), INK, 23)
        bl = wrap(d, body, sans(14), col_w - 28)
        draw_lines(d, x + 14, yy + 3, bl[:3], sans(14), (58, 58, 58), 18)

    # also-today box
    ay = gy + 3 * row_h + 2 * 12 + 12
    d.rectangle([mx, ay, W - mx, ay + 64], fill=CREAM,
                outline=(200, 192, 176), width=1)
    al = wrap(d, ALSO, sans(14), W - 2 * mx - 28)
    draw_lines(d, mx + 14, ay + 8, al[:3], sans(14), INK, 18)

    img.save("entry.png", optimize=True)


if __name__ == "__main__":
    main()
