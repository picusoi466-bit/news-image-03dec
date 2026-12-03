#!/usr/bin/env python3
"""Draw the 3 December 2026 front page as a 1024x1024 PNG.

A dense newspaper front page: masthead, lead story, two-column
middle, three-column band and a bottom row of briefs. Everything
is drawn with PIL and DejaVu fonts; no network, no photos.
Sections flow top-down from measured text heights.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 244, 233)
INK = (17, 17, 17)
RED = (164, 30, 34)
BLUE = (31, 58, 110)
GREY = (90, 86, 76)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap returning a list of lines fitting width."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, width, text, fnt, fill=INK, leading=1.28):
    """Draw a wrapped paragraph; return the y just below it."""
    size = fnt.size
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += int(size * leading)
    return y


def kicker(draw, x, y, text, color=RED):
    f = font(SANS_B, 15)
    draw.text((x, y), text, font=f, fill=color)
    return y + 21


def headline(draw, x, y, width, text, fnt):
    return para(draw, x, y, width, text, fnt, leading=1.08)


def rule(draw, x0, y, x1, width=1, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def skyline(draw, x, y, w, h):
    """Small decorative skyline: pale sky, red sun, dark towers."""
    draw.rectangle([x, y, x + w, y + h], fill=(214, 222, 236))
    draw.ellipse([x + w - 54, y + 8, x + w - 14, y + 48], fill=(196, 52, 48))
    heights = [0.62, 0.82, 0.55, 0.95, 0.68, 0.78, 0.5, 0.88]
    bw = w / len(heights)
    for i, frac in enumerate(heights):
        th = int(h * frac)
        tx0, tx1 = x + i * bw + 2, x + (i + 1) * bw - 2
        draw.rectangle([tx0, y + h - th, tx1, y + h], fill=(38, 48, 74))
        for wy in range(y + h - th + 8, y + h - 8, 14):
            draw.rectangle([tx0 + 4, wy, tx0 + 8, wy + 5],
                           fill=(232, 226, 210))
    draw.rectangle([x, y + h - 3, x + w, y + h], fill=(38, 48, 74))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([6, 6, W - 7, H - 7], outline=INK, width=2)

    # ---- top dateline bar ----
    f_small = font(SANS_B, 15)
    d.text((22, 16), "THURSDAY, 3 DECEMBER 2026", font=f_small, fill=INK)
    tag = "WORLD EDITION  •  ONE DAY, ONE IMAGE"
    d.text((W - 22 - d.textlength(tag, font=f_small), 16), tag,
           font=f_small, fill=INK)
    rule(d, 22, 40, W - 22, 1)

    # ---- masthead (fitted to the page width) ----
    size = 92
    while size > 40:
        f_mast = font(SERIF_B, size)
        if d.textlength("THE WORLD TODAY", font=f_mast) <= W - 44:
            break
        size -= 2
    title = "THE WORLD TODAY"
    d.text(((W - d.textlength(title, font=f_mast)) / 2, 44), title,
           font=f_mast, fill=INK)
    rule(d, 22, 148, W - 22, 3, RED)
    rule(d, 22, 153, W - 22, 1)
    f_sub = font(SERIF, 19)
    sub = "The day's world news, summed up in a single page"
    d.text(((W - d.textlength(sub, font=f_sub)) / 2, 160), sub,
           font=f_sub, fill=GREY)

    # ---- lead story: Kim in Beijing ----
    y = 192
    kicker(d, 22, y, "ASIA  •  CHINA – NORTH KOREA")
    y = headline(d, 22, y + 24, 700, "KIM IN BEIJING AS XI ROLLS OUT THE RED CARPET",
                 font(SERIF_B, 40))
    y = para(d, 22, y + 6, 700,
             "North Korea's Kim Jong Un arrived in Beijing for his first "
             "state visit to China in fifteen years. President Xi Jinping "
             "welcomed him warmly and pledged closer economic and "
             "diplomatic ties — even as the two sides differ over Russia "
             "and Donald Trump.",
             font(SERIF, 17), leading=1.32)
    skyline(d, 748, 196, 254, 148)
    d.text((748, 350), "Kim's first state visit to China in 15 years.",
           font=font(SANS, 12), fill=GREY)
    rule(d, 22, y + 12, W - 22, 2)

    # ---- two-column row ----
    y = y + 26
    col_w = 480
    y1 = kicker(d, 22, y, "MIDDLE EAST")
    y1 = headline(d, 22, y1 + 2, col_w,
                  "ISRAEL RAZES SIX SETTLER OUTPOSTS IN RARE CRACKDOWN",
                  font(SERIF_B, 26))
    y1 = para(d, 22, y1 + 4, col_w,
              "Israeli troops demolished six Jewish settler outposts in "
              "the occupied West Bank from which attacks on Palestinians "
              "had been launched, in a rare large-scale move to stem "
              "surging settler violence.",
              font(SERIF, 15), leading=1.3)
    y2 = kicker(d, 522, y, "AFRICA  •  MIGRATION")
    y2 = headline(d, 522, y2 + 2, col_w,
                  "224 DEAD AS MIGRANT BOAT CAPSIZES OFF MAURITANIA",
                  font(SERIF_B, 26))
    y2 = para(d, 522, y2 + 4, col_w,
              "At least 224 people died when a boat carrying about 300 "
              "migrants capsized off Mauritania. Senegal asked TikTok to "
              "remove footage of the deadly crossings as deaths at sea surge.",
              font(SERIF, 15), leading=1.3)
    y = max(y1, y2)
    rule(d, 22, y + 10, W - 22, 2)

    # ---- three-column band ----
    y = y + 24
    cw = 312
    xs = [22, 356, 690]
    items = [
        ("EUROPE  •  DEFENCE",
         "GERMANY PLANS €6.7BN SPACE DEFENCE PACKAGE",
         "Berlin plans to spend €6.7 billion boosting its armed "
         "forces' capabilities in space, a package due before "
         "parliament in the coming weeks."),
        ("TECHNOLOGY  •  WASHINGTON",
         "NVIDIA CHIEF ON THE HILL AS CHIPS REACH CHINA",
         "Nvidia chief Jensen Huang returned to Capitol Hill as "
         "lawmakers pressed the company over how its coveted AI "
         "chips ended up in China."),
        ("UNITED STATES",
         "TRUMP CLEARS SYRIA FOR US MILITARY AID",
         "President Trump cleared Syria to receive US military "
         "assistance, the latest step towards normalising ties "
         "with Damascus."),
    ]
    ends = []
    for x, (kick, head, body) in zip(xs, items):
        yy = kicker(d, x, y, kick)
        yy = headline(d, x, yy + 2, cw, head, font(SERIF_B, 22))
        yy = para(d, x, yy + 4, cw, body, font(SERIF, 14), leading=1.3)
        ends.append(yy)
    for x in (344, 678):
        d.line([(x, y), (x, max(ends))], fill=GREY, width=1)
    y = max(ends)
    rule(d, 22, y + 10, W - 22, 2)

    # ---- bottom briefs, four across ----
    y = y + 24
    cw = 232
    xs = [22, 270, 518, 766]
    briefs = [
        ("SUDAN",
         "UAE QUITS SUDAN PEACE GROUP",
         "The UAE pulled out of the Quartet seeking to end "
         "Sudan's war as peace efforts falter."),
        ("UNITED STATES",
         "SENATE VOTES TO OPEN MORE EPSTEIN FILES",
         "The Senate voted for the release of more documents "
         "on Jeffrey Epstein; a judge approved a $35m "
         "settlement for accusers."),
        ("BRITAIN",
         "PRINCE HARRY LOSES PROTECTION BID",
         "Prince Harry lost his bid to restore "
         "taxpayer-funded UK police protection."),
        ("SPORT",
         "CHELSEA'S LATE COMEBACK STUNS PALACE",
         "Chelsea scored twice in stoppage time to beat "
         "Crystal Palace 2–1 and end their losing run."),
    ]
    ends = []
    for x, (kick, head, body) in zip(xs, briefs):
        yy = kicker(d, x, y, kick)
        yy = headline(d, x, yy + 2, cw, head, font(SERIF_B, 18))
        yy = para(d, x, yy + 4, cw, body, font(SERIF, 13), leading=1.28)
        ends.append(yy)
    y = max(ends)
    rule(d, 22, y + 8, W - 22, 1)

    # ---- footer strip (one line) ----
    f_foot = font(SANS, 12)
    foot = ("ALSO:  Tributes for Warren Buffett, 96, who died Tuesday  •  "
            "India passes delimitation bill  •  LA braces for flash floods  •  "
            "Salesforce slides 11%")
    fy = y + 16
    d.text((22, fy), foot, font=f_foot, fill=GREY)
    print("bottom edge at", fy + 16)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
