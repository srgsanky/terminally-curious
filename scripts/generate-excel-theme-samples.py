#!/usr/bin/env python3
"""Regenerate the original worksheet mockups from the post's theme palettes."""

import json
from html import escape
from pathlib import Path


BUNDLE = Path(__file__).resolve().parents[1] / "content/posts/excel-themes-for-ai-spreadsheets"
ROWS = [
    ("Research", "$12,000", "$10,800", "On track"),
    ("Design", "$8,000", "$8,400", "Review"),
    ("Operations", "$10,000", "$9,000", "On track"),
]


def render(theme):
    colors = theme["colors"]
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="720" height="400" viewBox="0 0 720 400" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(theme["name"])} worksheet preview</title>',
        '<desc id="desc">Fictional Q1 team budget in US dollars. Research: budget 12,000, actual 10,800, On track. Design: budget 8,000, actual 8,400, Review. Operations: budget 10,000, actual 9,000, On track. Total budget 30,000; actual 28,200.</desc>',
        '<g font-family="Aptos, Calibri, Arial, sans-serif">',
    ]

    def rect(x, y, width, height, fill):
        parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{fill}"/>')

    def text(x, y, value, *, fill=None, size=22, weight=400, anchor="start"):
        parts.append(f'<text x="{x}" y="{y}" fill="{fill or colors["ink"]}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(value)}</text>')

    def line(x1, y1, x2, y2, fill, width=1):
        parts.append(f'<path d="M{x1} {y1}H{x2}" stroke="{fill}" stroke-width="{width}"/>' if y1 == y2 else f'<path d="M{x1} {y1}V{y2}" stroke="{fill}" stroke-width="{width}"/>')

    rect(0, 0, 720, 400, colors["paper"])
    rect(0, 0, 720, 29, "#F0F2F4")
    line(0, 29, 720, 29, "#D6DBDF")
    for column, center in zip("ABCD", [136, 328, 473, 627]):
        text(center, 21, column, fill="#52606D", size=17, anchor="middle")
    rect(0, 29, 36, 337, "#F0F2F4")
    for number, baseline in enumerate([76, 111, 158, 207, 256, 305, 354], 1):
        text(18, baseline, str(number), fill="#52606D", size=16, anchor="middle")

    text(52, 77, "Q1 team budget", size=30, weight=700)
    text(52, 110, "USD · Illustrative data", size=19)
    starts = [36, 236, 381, 526]
    widths = [200, 145, 145, 178]
    headers = ["Team", "Budget", "Actual", "Status"]
    for index, (x, width, label) in enumerate(zip(starts, widths, headers)):
        fill = colors.get("headerCells", [colors["header"]] * 4)[index]
        rect(x, 128, width, 48, fill)
        text(x + 16 if index in (0, 3) else x + width - 16, 159, label, fill=colors["headerText"], weight=700, anchor="end" if index in (1, 2) else "start")

    for index, values in enumerate(ROWS):
        top = 176 + index * 49
        rect(36, top, 668, 49, colors["band"] if index % 2 == 0 else colors["paper"])
        if values[3] == "Review":
            rect(526, top, 178, 49, colors["review"])
        text(52, top + 32, values[0])
        text(365, top + 32, values[1], anchor="end")
        text(510, top + 32, values[2], anchor="end")
        text(542, top + 32, values[3], weight=700 if values[3] == "Review" else 400)
        line(36, top + 49, 704, top + 49, colors["grid"])

    rect(36, 323, 668, 43, colors["total"])
    line(36, 323, 704, 323, colors["accent"], 2)
    for x in [36, 236, 381, 526, 704]:
        line(x, 176, x, 366, colors["grid"])
    text(52, 353, "Total", weight=700)
    text(365, 353, "$30,000", weight=700, anchor="end")
    text(510, 353, "$28,200", weight=700, anchor="end")
    if theme["slug"] == "financial-classic":
        line(236, 360, 526, 360, colors["accent"])
        line(236, 364, 526, 364, colors["accent"])

    rect(0, 367, 720, 33, "#F0F2F4")
    line(0, 367, 720, 367, "#D6DBDF")
    rect(36, 368, 120, 30, colors["paper"])
    line(36, 398, 156, 398, colors["accent"], 3)
    text(96, 390, "Budget", size=17, weight=700, anchor="middle")
    parts.extend(["</g>", "</svg>"])
    return "\n".join(parts) + "\n"


def main():
    themes = json.loads((BUNDLE / "themes.json").read_text())
    samples = BUNDLE / "samples"
    samples.mkdir(exist_ok=True)
    for theme in themes:
        (samples / f'{theme["slug"]}.svg').write_text(render(theme))
    print(f"Generated {len(themes)} worksheet previews in {samples}")


if __name__ == "__main__":
    main()
