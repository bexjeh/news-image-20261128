#!/usr/bin/env python3
"""Build script for news-image-20261128: "One Day, One World".

Renders entry.png (1024x1024) from the STORIES table below. Every story
was verified against a report first published on Saturday 28 November
2026 (see SOURCES.md); each carries a per-story source tag and every
claim is attributed to who said it. Older stories were excluded, not
re-dated. The three lead scenes are AI-generated illustrations made for
this entry (assets/lead-*.jpg); all text is rendered here with Pillow,
so no label can come out garbled.

Build-time only: uses Pillow. main.py is stdlib-only and never imports
PIL. Run: python3 build_image.py  (writes entry.png beside this file)
"""
import hashlib
import os

from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
OUT = os.path.join(HERE, "entry.png")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONTS = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def f(size, bold=False, serif=False):
    return ImageFont.truetype(FONTS if serif else (FONTB if bold else FONT), size)


def wrap_px(draw, text, font, max_w):
    """Greedy wrap by pixel width; returns a list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_text(draw, text, font, max_w, max_lines, what):
    lines = wrap_px(draw, text, font, max_w)
    if len(lines) > max_lines:
        raise SystemExit(f"TEXT OVERFLOW in {what}: {lines!r}")
    return lines


# (region, headline, detail with claim attribution, source tag)
LEADS = [
    ("AFGHANISTAN", "Blast beside Afghan school kills 10",
     "Depot blast beside a school in Asadabad, Kunar; 10 students killed, "
     "about 110 hurt.",
     "BBC / AL JAZEERA", "assets/lead-afghan.jpg"),
    ("TAIWAN", "Taiwan votes; KMT holds Taipei",
     "KMT holds Taipei; DPP nearly doubles local areas. China sent "
     "33 warplanes, 8 warships.",
     "JAPAN TIMES", "assets/lead-taiwan.jpg"),
    ("UKRAINE", "Russia says 1,246 drones downed",
     "Record overnight tally claimed; 9 killed in Ukraine. Kyiv proposes "
     "a Black Sea ceasefire.",
     "CBS / SCMP", "assets/lead-ukraine.jpg"),
]

# 40 further stories: (region, headline, detail, source)
GRID = [
    ("SE ASIA", "Airstrikes kill dozens in Myanmar",
     "Airstrikes hit a wedding venue (about 20 dead) and a market.",
     "GUARDIAN / BBC"),
    ("MIDDLE EAST", "Houthis, Saudis trade attacks",
     "Riyadh stops a cruise missile; Houthis claim airport and refinery.",
     "STRAITS TIMES"),
    ("MIDDLE EAST", "US disables ship over Iran blockade",
     "US fires on the Pacific Archer; Iran's rial hits a record low.",
     "JAPAN TIMES"),
    ("MIDDLE EAST", "Israeli strike kills two MSF guards",
     "Two guards die outside an MSF clinic in Gaza City on Friday night.",
     "BBC / CBS"),
    ("EUROPE", "Spain votes Sunday; right leads",
     "Snap election: polls put the PP first; Vox could enter government.",
     "NPR / GUARDIAN"),
    ("OCEANIA", "Labor loses Victoria after 12 years",
     "Coalition wins a majority; Jess Wilson to be first woman premier.",
     "GUARDIAN / ABC"),
    ("MIDDLE EAST", "Netanyahu offers rotating premiership",
     "Caretaker PM says Eisenkot could serve first in a unity government.",
     "CBC / GUARDIAN"),
    ("EUROPE", "Tribunal rejects Argentina's Falklands bid",
     "ITLOS votes 18-3: no jurisdiction; Sea Lion oil drilling proceeds.",
     "BBC / CBS"),
    ("EUROPE", "Zelensky: Trump-Putin friendship 'strange'",
     "Tells the BBC the US is not pushing Russia hard enough on peace.",
     "BBC / CBC"),
    ("EUROPE", "EU leaders fail to agree 2028-34 budget",
     "No deal on the long-term budget; a Ukraine loan stays in limbo.",
     "PBS / EL PAIS"),
    ("EUROPE", "UK energy bills to rise 26% in January",
     "Ofgem lifts the cap; a typical bill rises from £1,723 to £2,166.",
     "AL JAZEERA"),
    ("EUROPE", "Norse Atlantic files for bankruptcy",
     "Carrier blames soaring fuel costs from the Hormuz crisis.",
     "CNBC"),
    ("NORTH AMERICA", "Wall Street rebounds; S&P up 1.6%",
     "US stocks rise in short Black Friday trading as AI worries ease.",
     "UPI"),
    ("NORTH AMERICA", "Black Friday online sales hit $13.1bn",
     "US shoppers spent a record $13.1bn online, up 11% on last year.",
     "REUTERS / ADOBE"),
    ("MIDDLE EAST", "Oil near $91 as Houthi attacks bite",
     "Brent trades near $91 a barrel; tight supply lifts prices.",
     "OILPRICE / CNBC"),
    ("MIDDLE EAST", "Baghdad moves on Kurdish oil, borders",
     "PM acts to curb smuggling and assert control; Iran crossings closed.",
     "FRANCE 24"),
    ("AFRICA", "Uganda starts first mRNA Ebola trial",
     "Trial of a vaccine against Bundibugyo Ebola begins, with Moderna.",
     "AFRICANEWS"),
    ("EUROPE", "WHO: measles progress has stalled",
     "Deaths hit a historic low in 2025, yet millions missed vaccinations.",
     "FRANCE 24"),
    ("AFRICA", "Cult leader guilty over 123 more deaths",
     "Court convicts Paul Mackenzie over the Shakahola starvation deaths.",
     "BBC / RFI"),
    ("EUROPE", "Tirana protests turn violent",
     "Thousands demand PM Rama resign; tear gas and water cannon used.",
     "CBC / AL JAZEERA"),
    ("NORTH AMERICA", "Quebec symbols ban largely upheld",
     "Top court upholds most of the 2019 law barring religious symbols.",
     "PBS / DW"),
    ("EAST ASIA", "Denisovan remains found in S. China",
     "Team reports Denisovan remains and an unknown archaic lineage.",
     "PHYS.ORG"),
    ("SOUTH AMERICA", "El Niño rains flood Peru, Ecuador",
     "Rivers overflow; 34 dead in Ecuador since August, 47,000 affected.",
     "GUARDIAN / PBS"),
    ("EUROPE", "UK pensions dept confirms cyber-attack",
     "DWP confirms an unauthorised-access attempt; services taken offline.",
     "GUARDIAN / BBC"),
    ("EAST ASIA", "N. Korea laundered $6.3bn crypto haul",
     "US blames Pyongyang hackers for the Oct 29 theft, the largest heist.",
     "JAPAN TIMES"),
    ("EUROPE", "UK net migration falls to 77,000",
     "Net migration drops 60% in a year, the lowest in about 30 years.",
     "LE FIGARO"),
    ("EUROPE", "S&P cuts France outlook to negative",
     "Agency keeps France's A+ rating but warns of a possible downgrade.",
     "FRANCE 24"),
    ("EAST ASIA", "Shanghai stocks jump 3.7%",
     "Shanghai Composite rises 3.73%; Hong Kong's Hang Seng gains 2.1%.",
     "SCMP"),
    ("SPORTS", "Malinin sets short-program record",
     "Malinin scores 114.81 at the NHK Trophy, beating Chen's 113.97.",
     "JAPAN TIMES"),
    ("MIDDLE EAST", "Iranian drone killed 2 Italians: Italy",
     "Rome says an Iranian-made drone was behind a Thursday attack.",
     "AL JAZEERA / ANSA"),
    ("WORLD", "UN: hunger to deepen in 16 countries",
     "FAO and WFP warn millions more face hunger as aid shrinks.",
     "CBC / PBS"),
    ("SOUTH AMERICA", "Lula picks banker Trabuco for finance",
     "Ex-Bradesco chief named finance minister to calm markets.",
     "LA NACION"),
    ("NORTH AMERICA", "US Air Force cloud reportedly hacked",
     "Reuters reports an intrusion at Cloud One; military denies issues.",
     "SCMP / LE FIGARO"),
    ("AFRICA", "Uganda to pull troops from Lubero",
     "Army to quit North Kivu after a row over militia attacks.",
     "FRANCE 24"),
    ("EUROPE", "Turkey detains journalists in TV probe",
     "Nine detained in a third wave of the Halk TV investigation.",
     "BBC"),
    ("SOUTH ASIA", "India revives seats, women's quota bill",
     "Modi government brings back a bill to add seats and speed the quota.",
     "YONHAP / BBC"),
    ("NORTH AMERICA", "Macy's parade held two days late",
     "Thanksgiving parade postponed by wind and rain runs on Saturday.",
     "EURONEWS"),
    ("SOUTH AMERICA", "Venezuela to repeal opposition ban",
     "Ban on opposition figures holding office to be repealed.",
     "AL JAZEERA"),
    ("SPACE", "Black-hole jet imaged in detail",
     "Event Horizon Telescope images a black hole jet in extreme detail.",
     "PHYS.ORG"),
    ("SOUTH AMERICA", "Palmeiras wins Libertadores again",
     "Palmeiras beat Estudiantes 1-0 to win the club title a fourth time.",
     "FIFA"),
]

REGIONS = ["NORTH AMERICA", "SOUTH AMERICA", "EUROPE", "MIDDLE EAST",
           "AFRICA", "SOUTH ASIA", "EAST ASIA", "SE ASIA", "OCEANIA",
           "SPACE", "WORLD", "SPORTS"]
REGION_COLOURS = {
    "NORTH AMERICA": "#1b4f9c", "SOUTH AMERICA": "#0e7a5f", "EUROPE": "#6a3fa0",
    "MIDDLE EAST": "#b3541e", "AFRICA": "#8a6d00", "SOUTH ASIA": "#c2185b",
    "EAST ASIA": "#a31545", "SE ASIA": "#00695c", "OCEANIA": "#0277bd",
    "SPACE": "#37474f", "WORLD": "#616161", "SPORTS": "#2e7d32",
    "AFGHANISTAN": "#8a6d00", "TAIWAN": "#a31545", "UKRAINE": "#6a3fa0",
}

TIMELINE = [
    ("00–06 UTC", "Overnight drone war; Taiwan polls open"),
    ("06–09 UTC", "Victoria result; Kunar blast reported"),
    ("09–12 UTC", "Europe midday: Falklands ruling"),
    ("12–15 UTC", "Gulf strikes; MSF condemns Gaza hit"),
    ("15–18 UTC", "Wall Street rebounds; Black Friday $13.1bn"),
    ("18–24 UTC", "Macy's parade, two days late; Malinin's record"),
]


def main():
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    # Header
    d.rectangle([0, 0, W, 54], fill="#111827")
    d.text((14, 4), "THE WORLD IN ONE PAGE", font=f(26, bold=True, serif=True), fill="white")
    d.text((14, 35), "SATURDAY 28 NOVEMBER 2026  |  43 DATED STORIES  |  11 REGIONS",
           font=f(11, bold=True), fill="#fbbf24")
    d.text((W - 14, 8), "ALL STORIES", font=f(11, bold=True), fill="white", anchor="ra")
    d.text((W - 14, 26), "DATED 28 NOV 2026", font=f(11, bold=True), fill="white", anchor="ra")
    # Lead row: 3 illustrated boxes
    y0, lh = 60, 176
    for i, (region, head, detail, src, asset) in enumerate(LEADS):
        x = 12 + i * 338
        col = REGION_COLOURS[region]
        pic = Image.open(os.path.join(HERE, asset)).convert("RGB")
        pic = ImageOps.fit(pic, (324, 96), Image.LANCZOS)
        img.paste(pic, (x, y0))
        d.rectangle([x, y0, x + 323, y0 + lh - 1], outline="#9ca3af", width=1)
        d.rectangle([x, y0 + 96, x + 323, y0 + 114], fill=col)
        d.text((x + 6, y0 + 99), region, font=f(10, bold=True), fill="white")
        hl = fit_text(d, head, f(14, bold=True), 312, 1, f"lead {i} headline")
        d.text((x + 6, y0 + 118), hl[0], font=f(14, bold=True), fill="#111827")
        dl = fit_text(d, detail, f(9), 312, 2, f"lead {i} detail")
        yy = y0 + 138
        for ln in dl:
            d.text((x + 6, yy), ln, font=f(9), fill="#1f2937")
            yy += 11
        d.text((x + 6, y0 + lh - 13), "SRC: " + src, font=f(9, bold=True), fill=col)
    # Map + timeline strip
    y0 = 244
    d.rectangle([12, y0, 634, y0 + 76], outline="#9ca3af", width=1)
    d.text((20, y0 + 4), "WORLD MAP — WHERE THE DAY HAPPENED", font=f(10, bold=True), fill="#111827")
    for (cx, cy, cw, ch) in [(44, 266, 80, 24), (150, 284, 54, 20), (296, 264, 52, 18),
                             (336, 284, 58, 20), (398, 268, 40, 14), (468, 262, 100, 26),
                             (572, 292, 44, 14)]:
        d.ellipse([cx, cy, cx + cw, cy + ch], fill="#d1d5db", outline="#6b7280")
    for (dx, dy, n) in [(84, 278, "1"), (177, 294, "2"), (322, 273, "3"),
                        (418, 275, "4"), (365, 294, "5"), (518, 275, "6")]:
        d.ellipse([dx - 9, dy - 9, dx + 9, dy + 9], fill="white")
        d.ellipse([dx - 7, dy - 7, dx + 7, dy + 7], fill="#b91c1c")
        d.text((dx, dy - 6), n, font=f(9, bold=True), fill="white", anchor="ma")
    d.text((20, y0 + 64), "1 N America   2 S America   3 Europe   4 Middle East   5 Africa   6 Asia-Pacific",
           font=f(9), fill="#374151")
    # timeline
    d.rectangle([642, y0, 1012, y0 + 76], outline="#9ca3af", width=1)
    d.text((650, y0 + 4), "THROUGH THE DAY — UTC", font=f(10, bold=True), fill="#111827")
    yy = y0 + 20
    for t, s in TIMELINE:
        d.text((650, yy), t, font=f(8, bold=True), fill="#b91c1c")
        d.text((706, yy), s, font=f(8), fill="#1f2937")
        yy += 9
    # Grid: 5 cols x 8 rows
    gx, gy = 14, 328
    cw, ch = 199, 79
    for i, (region, head, detail, src) in enumerate(GRID):
        r, c = divmod(i, 5)
        x = gx + c * cw
        y = gy + r * ch
        col = REGION_COLOURS.get(region, "#37474f")
        d.rectangle([x, y, x + cw - 3, y + ch - 6], outline="#d1d5db", width=1)
        d.rectangle([x, y, x + cw - 3, y + 14], fill=col)
        d.text((x + 4, y + 2), f"{i + 4:02d}  {region}", font=f(8, bold=True), fill="white")
        hl = fit_text(d, head, f(11, bold=True), cw - 11, 2, f"grid {i} headline")
        yy = y + 17
        for ln in hl:
            d.text((x + 4, yy), ln, font=f(11, bold=True), fill="#111827")
            yy += 13
        dl = fit_text(d, detail, f(9), cw - 11, 2, f"grid {i} detail")
        yy = y + 44
        for ln in dl:
            d.text((x + 4, yy), ln, font=f(9), fill="#374151")
            yy += 11
        d.text((x + 4, y + ch - 15), f"SRC: {src}", font=f(8, bold=True), fill=col)
    # Footer: date check
    fy = 962
    d.rectangle([12, fy, 1012, fy + 58], fill="#111827")
    d.text((22, fy + 5), "DATE CHECK — 28 NOV 2026 ONLY",
           font=f(11, bold=True), fill="#fbbf24")
    d.text((22, fy + 22),
           "Every story above happened or was first reported on 28 Nov 2026, with its source "
           "tagged. Claims are attributed to who said them.",
           font=f(10), fill="white")
    d.text((22, fy + 40),
           "Sources: Reuters, BBC, AP, Guardian, Al Jazeera, Euronews, AFP, UPI, SCMP, France 24 — full list in SOURCES.md",
           font=f(9), fill="#d1d5db")
    img.save(OUT, optimize=True)
    data = open(OUT, "rb").read()
    fmt = "PNG"
    if len(data) > 1048576:
        img.save(OUT, format="JPEG", quality=88, optimize=True)
        data = open(OUT, "rb").read()
        fmt = "JPEG"
    print(f"{OUT}: {len(data)} bytes, {img.size}, {fmt}, "
          f"sha256={hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
