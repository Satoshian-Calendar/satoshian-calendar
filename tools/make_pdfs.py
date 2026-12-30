"""Build the two PDFs of the Satoshian Calendar.

    python3 tools/make_pdfs.py 19

writes dist/satoshian-calendar-19.pdf and dist/satoshian-calendar-guide.pdf.
Needs reportlab and the fonts described in tools/README.md. Licence: MIT.
"""
import argparse
import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (BaseDocTemplate, Flowable, Frame, KeepTogether,
                                PageBreak, PageTemplate, Paragraph, Spacer, Table)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
import satoshian as s  # noqa: E402

R, B = "Sans", "Sans-Bold"
INK, GREY, HAIR = HexColor("#1d1d1f"), HexColor("#6e6e73"), HexColor("#d2d2d7")
ORANGE, TINT, PANEL = HexColor("#c2570c"), HexColor("#fff1e5"), HexColor("#f5f5f7")
W, H = A4
MARGIN = 40
VERSION = "0.1"
LOCALE = {}  # filled from tools/locales/ when --lang is given; empty means English


def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


MONTHS, MILESTONES = load("months.json"), load("milestones.json")
SEASONS, CRAIG = load("seasons.json"), load("observances.json")[0]


def tr(t, **k):
    t = LOCALE.get("text", {}).get(t, t)
    return t.format(**k) if k else t


def wday(d):
    return LOCALE["weekdays"][d.weekday()] if LOCALE else f"{d:%a}"


def long_date(d):
    if LOCALE:
        t = LOCALE["long_date"].format(wd=LOCALE["weekdays_long"][d.weekday()], d=d.day, m=LOCALE["months_long"][d.month - 1], y=d.year)
        return t[0].upper() + t[1:]
    return f"{d:%A} {d.day} {d:%B %Y}"


def key(x):
    """Position in the year, the same in common and leap years."""
    return x.code.split("-", 1)[1]


def events_on(x):
    """[(name, is_holiday)] for a SatoshianDate."""
    out = [(m["name"], m["status"] == "holiday") for m in MILESTONES
           if m["satoshian"].split("-", 1)[1] == key(x) and date.fromisoformat(m["gregorian"]) <= x.to_gregorian()]
    if x == s.craig_wright_day(x.year, LOCALE.get("craig_region", "")):
        out.append((CRAIG["name"], False))
    if x.kind == "nonce":
        out.append(("Nonce Day", True))
    return [(tr(n), h) for n, h in out]


def gd(d, year=False):
    return f"{d.day} " + (LOCALE["months"][d.month - 1] if LOCALE else f"{d:%b}") + (f" {d.year}" if year else "")


def text(c, x, y, t, font=R, size=9, color=INK, align="l", track=0):
    c.setFillColor(color)
    w = pdfmetrics.stringWidth(t, font, size) + track * (len(t) - 1)
    x -= {"l": 0, "c": w / 2, "r": w}[align]
    o = c.beginText(x, y)
    o.setFont(font, size)
    o.setCharSpace(track)
    o.textOut(t)
    o.setCharSpace(0)
    c.drawText(o)
    return w


def wrap(t, font, size, width):
    lines, cur = [], ""
    for word in t.split():
        trial = f"{cur} {word}".strip()
        if cur and pdfmetrics.stringWidth(trial, font, size) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


def season_start(x):
    d = x.to_gregorian()
    return x.kind == "whitepaper" or s.from_gregorian(d - timedelta(1)).season != x.season


def cell(c, x0, y0, w, h, x):
    """One day. (x0, y0) is the bottom left corner."""
    ev, d = events_on(x), x.to_gregorian()
    hol = any(e[1] for e in ev)
    if ev:
        c.setFillColor(TINT if hol else PANEL)
        c.roundRect(x0 + 2, y0 + 2, w - 4, h - 4, 7, stroke=0, fill=1)
    color = ORANGE if hol else INK
    text(c, x0 + 8, y0 + h - 23, str(x.day), B, 19, color, track=-0.6)
    text(c, x0 + w - 8, y0 + h - 16, gd(d), R, 7, GREY, "r")
    y = y0 + 8
    for line in reversed([l for n, _ in ev for l in wrap(n, B if hol else R, 7.4, w - 15)]):
        text(c, x0 + 8, y, line, B if hol else R, 7.4, color)
        y += 8.8
    if season_start(x):
        text(c, x0 + 8, y0 + h - 34, tr("Season {n}: {name}", n=x.season, name=x.season_name), B, 6.4, GREY)


def weekdays(c, y, first):
    w = (W - 2 * MARGIN) / 7
    for i in range(7):
        text(c, MARGIN + i * w + 8, y, wday(first + timedelta(i)), R, 8, GREY)


def grid(c, top, h, days):
    """Rows of seven days under a weekday header. Returns the bottom."""
    w = (W - 2 * MARGIN) / 7
    weekdays(c, top - 9, days[0].to_gregorian())
    top -= 15
    c.setStrokeColor(HAIR)
    c.setLineWidth(0.5)
    for i, x in enumerate(days):
        r, k = divmod(i, 7)
        if k == 0:
            c.line(MARGIN, top - r * h, W - MARGIN, top - r * h)
        cell(c, MARGIN + k * w, top - (r + 1) * h, w, h, x)
    return top - (len(days) // 7) * h


def month(c, top, h, year, m):
    days = [s.SatoshianDate(year, "month", m, d) for d in range(1, 22)]
    a, z = days[0].to_gregorian(), days[-1].to_gregorian()
    w = text(c, MARGIN, top - 25, s.MONTHS[m - 1], B, 30, track=-1)
    text(c, MARGIN + w + 9, top - 25, tr("Month {n}", n=m), R, 11, GREY)
    text(c, W - MARGIN, top - 25, tr("{a} to {z}", a=gd(a), z=gd(z, True)), R, 9, GREY, "r")
    text(c, MARGIN, top - 41, tr("For {name}", name=MONTHS[m - 1]["honours"]), R, 8.5, GREY)
    return grid(c, top - 53, h, days)


def banner(c, top, x, note):
    """A day outside the months."""
    d = x.to_gregorian()
    c.setFillColor(TINT)
    c.roundRect(MARGIN, top - 62, W - 2 * MARGIN, 62, 12, stroke=0, fill=1)
    text(c, MARGIN + 16, top - 29, tr(s.SPECIAL[x.kind]), B, 20, ORANGE, track=-0.6)
    text(c, MARGIN + 16, top - 46, note, R, 9, INK)
    text(c, W - MARGIN - 16, top - 29, long_date(d), R, 9, INK, "r")
    if x.kind == "whitepaper":
        text(c, W - MARGIN - 16, top - 46, tr("Season {n}: {name}", n=1, name="Satoshi"), B, 8, GREY, "r")
    return top - 62


def footer(c, year):
    text(c, MARGIN, 22, tr("Satoshian Calendar"), B, 7.5, GREY)
    text(c, W - MARGIN, 22, f"{year} A.S.", R, 7.5, GREY, "r")


TOP = H - 38


def page_two_months(c, year, m, special=None):
    top, h = TOP, 96
    if special:
        note = ("New Year. The day the white paper was published. It belongs to no month."
                if special.kind == "whitepaper" else "The leap day. It belongs to no month and keeps the year in step with the Sun.")
        top, h = banner(c, top, special, tr(note)) - 20, 82
    y = month(c, top, h, year, m)
    month(c, y - 24, h, year, m + 1)
    footer(c, year)
    c.showPage()


def page_genesis(c, year):
    y = month(c, TOP, 96, year, 3) - 24
    days = [s.SatoshianDate(year, "genesis", day=d) for d in range(1, 8)]
    text(c, MARGIN, y - 25, tr("Genesis Week"), B, 30, ORANGE, track=-1)
    text(c, W - MARGIN, y - 25, tr("{a} to {z}", a=gd(days[0].to_gregorian()), z=gd(days[-1].to_gregorian(), True)), R, 9, GREY, "r")
    text(c, MARGIN, y - 41, tr("Seven days outside the months"), R, 8.5, GREY)
    y = grid(c, y - 53, 96, days) - 24
    note = ("Block 0 was mined on 3 January 2009. Block 1 followed on 9 January, six days later. "
            "This week marks that silence, from the first block to the second.")
    for i, line in enumerate(wrap(tr(note), B, 15, W - 2 * MARGIN - 60)):
        text(c, MARGIN, y - 18 - i * 21, line, B, 15, INK, track=-0.2)
    footer(c, year)
    c.showPage()


def polar(cx, cy, r, day, total):
    a = math.pi / 2 - 2 * math.pi * day / total
    return cx + r * math.cos(a), cy + r * math.sin(a)


def ring(c, cx, cy, r, width, a, z, total, color):
    """Arc from day a to day z, clockwise from the top."""
    c.setStrokeColor(color)
    c.setLineWidth(width)
    c.setLineCap(0)
    start = 90 - 360 * z / total
    c.arc(cx - r, cy - r, cx + r, cy + r, start, 360 * (z - a) / total)


def wheel(c, cx, cy, r, year):
    """The year as a dial: 365 days, 17 months, 5 seasons."""
    total = 366 if s.is_leap(year) else 365
    k = r / 235
    d = s.SatoshianDate(year, "whitepaper").to_gregorian()
    for n in range(total):
        x = s.from_gregorian(d + timedelta(n))
        ev = events_on(x)
        hol = any(e[1] for e in ev)
        c.setStrokeColor(ORANGE if hol else INK if ev else HAIR)
        c.setLineWidth((2.6 if hol else 1.6 if ev else 0.8) * k)
        c.line(*polar(cx, cy, r - (24 if ev else 12) * k, n + .5, total), *polar(cx, cy, r, n + .5, total))
    gap = 0.9
    for m in range(1, 18):
        a = s.SatoshianDate(year, "month", m, 1).day_of_year - 1
        ring(c, cx, cy, r - 46 * k, 27 * k, a + gap, a + 21 - gap, total, PANEL)
        px, py = polar(cx, cy, r - 46 * k, a + 10.5, total)
        text(c, px, py - 4 * k, str(m), B, 11.5 * k, INK, "c")
    ring(c, cx, cy, r - 46 * k, 27 * k, 64 + gap / 2, 71 - gap / 2, total, ORANGE)
    a = 0
    for i, name in enumerate(s.SEASONS):
        z = a + 73 + (1 if i == 1 and total == 366 else 0)
        ring(c, cx, cy, r - 74 * k, 9 * k, a + gap, z - gap, total, INK if i % 2 == 0 else GREY)
        px, py = polar(cx, cy, r - 108 * k, (a + z) / 2, total)
        text(c, px, py - 3 * k, name, B, 10.5 * k, GREY, "c")
        a = z


def cover(c, year):
    a = s.SatoshianDate(year, "whitepaper").to_gregorian()
    z = s.SatoshianDate(year + 1, "genesis", day=7).to_gregorian()
    text(c, W / 2, H - 104, tr("Satoshian Calendar"), B, 44, INK, "c", -1.6)
    text(c, W / 2, H - 130, tr("17 months of 21 days. 5 seasons of 73."), R, 15, GREY, "c")
    cy = H / 2 - 28
    wheel(c, W / 2, cy, 240, year)
    text(c, W / 2, cy - 14, str(year), B, 92, ORANGE, "c", -4)
    text(c, W / 2, cy - 38, "Anno Satoshi", R, 13, INK, "c")
    text(c, W / 2, 62, tr("{a} to {z}", a=gd(a, True), z=gd(z, True)), R, 11, INK, "c")
    text(c, W / 2, 45, tr("Draft {v}. Public domain (CC0). Print it, share it, sell it.", v=VERSION), R, 8.5, GREY, "c")
    c.showPage()


def glance(c, year):
    text(c, MARGIN, H - 72, tr("The year at a glance"), B, 30, INK, track=-1)
    y = H - 108

    def head(cols):
        nonlocal y
        for x, t in cols:
            text(c, x, y, tr(t), R, 8, GREY)
        y -= 7

    def row(cols, color=INK, bold=False):
        nonlocal y
        c.setStrokeColor(HAIR)
        c.setLineWidth(0.5)
        c.line(MARGIN, y, W - MARGIN, y)
        y -= 16
        for i, (x, t) in enumerate(cols):
            text(c, x, y, tr(t), B if bold or i == 1 else R, 9.5, color)
        y -= 6.5

    X = (MARGIN, 82, 250, 420)
    head(zip(X, ("", "Month", "Named after", "Gregorian dates")))

    def span(a, z):
        return gd(a) if a == z else tr("{a} to {z}", a=gd(a), z=gd(z))

    wp = s.SatoshianDate(year, "whitepaper").to_gregorian()
    row(zip(X, ("", "Whitepaper Day", "", gd(wp, True))), ORANGE)
    for m in range(1, 18):
        if m == 4:
            row(zip(X, ("", "Genesis Week", "", span(*[s.SatoshianDate(year, "genesis", day=i).to_gregorian() for i in (1, 7)]))), ORANGE)
        if m == 6 and s.is_leap(year):
            row(zip(X, ("", "Nonce Day", "", gd(s.SatoshianDate(year, "nonce").to_gregorian()))), ORANGE)
        a, z = (s.SatoshianDate(year, "month", m, i).to_gregorian() for i in (1, 21))
        row(zip(X, (str(m), s.MONTHS[m - 1], MONTHS[m - 1]["honours"], span(a, z))))
    y -= 26
    head(zip(X, ("", "Season", "Named after", "Gregorian dates")))
    for i, x in enumerate(SEASONS):
        ends = [date(2000, *map(int, x[k].split("-"))) for k in ("gregorian_start", "gregorian_end")]
        row(zip(X, (str(i + 1), x["name"], x["honours"], span(*ends))))
    footer(c, year)
    c.showPage()


def special_days(year):
    """[(SatoshianDate, name, is_holiday)] in order for one year."""
    d, out = s.SatoshianDate(year, "whitepaper").to_gregorian(), []
    for n in range(366 if s.is_leap(year) else 365):
        x = s.from_gregorian(d + timedelta(n))
        out += [(x, name, hol) for name, hol in events_on(x)]
    return out


def short(x):
    t = str(x).rsplit(" ", 2)[0]
    return t.replace("Genesis Week", tr("Genesis Week"))


def day_list(c, year):
    text(c, MARGIN, H - 72, tr("Special days"), B, 30, INK, track=-1)
    text(c, MARGIN, H - 91, tr("Holidays in orange. The guide tells the story of each one."), R, 10, GREY)
    y = H - 116
    for x, name, hol in special_days(year):
        d = x.to_gregorian()
        c.setStrokeColor(HAIR)
        c.setLineWidth(0.5)
        c.line(MARGIN, y, W - MARGIN, y)
        y -= 15
        col = ORANGE if hol else INK
        text(c, MARGIN, y, tr("New Year") if x.kind == "whitepaper" else short(x), R, 9.5, col)
        text(c, 180, y, name, B, 9.5, col)
        text(c, W - MARGIN, y, f"{wday(d)} {gd(d, True)}", R, 9.5, GREY, "r")
        y -= 6.5
    y -= 14
    notes = ["In Spain and Spanish-speaking America, Craig Wright Day is 16 Szabo (28 December).",
             "A new halving is a holiday on the day it happens."]
    if year == 19:
        notes.append("Block 1,000,000 is expected around April or May 2027. Leave room for a party.")
    for n in notes:
        text(c, MARGIN, y, tr(n), R, 9, GREY)
        y -= 13
    footer(c, year)
    c.showPage()


def make_calendar(path, year):
    c = canvas.Canvas(str(path), pagesize=A4)
    c.setTitle(f"{tr('Satoshian Calendar')} {year} A.S.")
    c.setAuthor("The Satoshian Calendar contributors")
    c.setSubject("17 months of 21 days, 5 seasons of 73")
    cover(c, year)
    page_two_months(c, year, 1, s.SatoshianDate(year, "whitepaper"))
    page_genesis(c, year)
    for m in range(4, 18, 2):
        page_two_months(c, year, m, s.SatoshianDate(year, "nonce") if m == 6 and s.is_leap(year) else None)
    page_two_months(c, year + 1, 1, s.SatoshianDate(year + 1, "whitepaper"))
    page_genesis(c, year + 1)
    glance(c, year)
    day_list(c, year)
    c.save()


# ---- guide ----

def st(name, **k):
    base = dict(fontName=R, fontSize=10.5, leading=15.5, textColor=INK, spaceAfter=8)
    return ParagraphStyle(name, **{**base, **k})


BODY, LEAD = st("body"), st("lead", fontSize=14, leading=20, textColor=GREY, spaceAfter=14)
H1 = st("h1", fontName=B, fontSize=28, leading=32, spaceAfter=10)
H2 = st("h2", fontName=B, fontSize=15, leading=19, spaceBefore=12, spaceAfter=5)
SMALL = st("small", fontSize=8.5, leading=12, textColor=GREY, spaceAfter=0)
CELL = st("cell", fontSize=9.5, leading=13, spaceAfter=0)
CELLB = st("cellb", fontName=B, fontSize=9.5, leading=13, spaceAfter=0)


class Dial(Flowable):
    def __init__(self, r):
        super().__init__()
        self.r, self.width, self.height = r, W - 2 * 56, 2 * r + 8

    def draw(self):
        wheel(self.canv, self.width / 2, self.r + 4, self.r, 19)
        text(self.canv, self.width / 2, self.r - 2, "365", B, 34, ORANGE, "c", -1.2)
        text(self.canv, self.width / 2, self.r - 16, tr("days"), R, 10, GREY, "c")


def table(rows, widths, head=True):
    data = [[c if not isinstance(c, str) else Paragraph(escape(tr(c)), (SMALL if head and i == 0 else CELLB if j == 0 else CELL))
             for j, c in enumerate(r)] for i, r in enumerate(rows)]
    return Table(data, colWidths=widths, repeatRows=1 if head else 0, hAlign="LEFT", style=[
        ("LINEBELOW", (0, 0), (-1, -1), 0.5, HAIR), ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)])


def domain(u):
    return u.split("/")[2].removeprefix("www.")


def day_entry(when, name, gregorian, about, source=None, hol=False):
    col = "#c2570c" if hol else "#1d1d1f"
    tag = " · " + tr("Holiday") if hol else ""
    parts = [Paragraph(f'<font name="{B}" size="13" color="{col}">{escape(tr(name))}</font>', st("n", leading=17, spaceAfter=1)),
             Paragraph(f"{escape(tr(when))} · {escape(tr(gregorian))}{tag}", st("w", fontSize=9, leading=12, textColor=GREY, spaceAfter=3)),
             Paragraph(escape(tr(about)), st("a", fontSize=10, leading=14.2, spaceAfter=2))]
    if source:
        parts.append(Paragraph(tr("Source") + f': <a href="{escape(source)}"><u>{domain(source)}</u></a>', SMALL))
    return KeepTogether(parts + [Spacer(1, 13)])


def make_guide(path):
    doc = BaseDocTemplate(str(path), pagesize=A4, title=tr("The Satoshian Calendar: a guide"),
                          author="The Satoshian Calendar contributors", subject=tr("How the calendar works and what each special day means"))

    def deco(c, d):
        text(c, 56, 28, tr("The Satoshian Calendar: a guide"), R, 7.5, GREY)
        text(c, W - 56, 28, str(d.page), R, 7.5, GREY, "r")

    def first(c, d):
        text(c, W / 2, H - 150, tr("The Satoshian"), B, 50, INK, "c", -1.8)
        text(c, W / 2, H - 202, tr("Calendar"), B, 50, INK, "c", -1.8)
        text(c, W / 2, H - 234, tr("A guide to the year and its special days"), R, 16, GREY, "c")
        wheel(c, W / 2, 330, 190, 19)
        text(c, W / 2, 320, "A.S.", B, 44, ORANGE, "c", -1.5)
        text(c, W / 2, 300, "Anno Satoshi", R, 11, INK, "c")
        text(c, W / 2, 62, tr("Draft {v}. Public domain (CC0).", v=VERSION), R, 9.5, GREY, "c")

    fr = Frame(56, 52, W - 112, H - 108, 0, 0, 0, 0)
    doc.addPageTemplates([PageTemplate("first", [fr], onPage=first, autoNextPageTemplate="rest"),
                          PageTemplate("rest", [fr], onPage=deco)])
    def P(t, style):
        return Paragraph(tr(t), style)

    f = [Spacer(1, 1), PageBreak()]
    f += [P("How the year works", H1),
          P("The Gregorian calendar is named after a pope. This one is named after Satoshi.", LEAD),
          P("Bitcoin has its own money, its own clock and its own history. The Satoshian Calendar gives it a year. "
            "Every year begins on 31 October, the day the white paper was published in 2008, and years are counted from that day: "
            "A.S. means Anno Satoshi. 28 December 2026 is 16 Szabo 19 A.S.", BODY),
          Dial(128), Spacer(1, 10),
          table([["Part", "Length", "What it is"],
                 ["Whitepaper Day", "1 day", "New Year, 31 October. It belongs to no month."],
                 ["17 months", "21 days each", "Exactly three weeks, for the 21 million bitcoin that will ever exist."],
                 ["Genesis Week", "7 days", "3 to 9 January, from block 0 to block 1. It sits between months 3 and 4."],
                 ["Nonce Day", "1 day", "Leap years only, between months 5 and 6."],
                 ["5 seasons", "73 days each", "They run alongside the months. 73 is the 21st prime number."]], (100, 80, 303)),
          Spacer(1, 10),
          P("1 + 17 × 21 + 7 = 365, and 5 × 73 = 365. Exactly three months fit between the white paper and the genesis block, "
            "so Genesis Week falls on its true dates without forcing anything.", BODY), PageBreak()]
    f += [P("Reading a date", H1),
          P("A date has a day, a month and a year: 16 Szabo 19 A.S. In the special week you say 3 Genesis Week 19 A.S. "
            "Whitepaper Day and Nonce Day need only the year.", BODY),
          P("Weekdays", H2),
          P("Nothing changes. Weeks have seven days with their usual names, and a Monday here is a Monday everywhere. "
            "In a common year every month begins on the same weekday.", BODY),
          P("Leap years", H2),
          P("Every four years the Gregorian calendar adds 29 February. The Satoshian Calendar adds Nonce Day in the same year: "
            "4, 8, 12, 16, 20 A.S. and so on. It is 21 February. A miner changes the nonce until the block fits; "
            "this day is changed so that the year fits the Sun. Year 92 (2100) is an exception, as in the Gregorian calendar.", BODY),
          P("Anniversaries never move", H2),
          P("Each Satoshian date falls on the same Gregorian date every year. The only exceptions are the eight days from "
            "21 to 28 February, which shift by one in leap years.", BODY),
          P("Converting a date", H2),
          P("Count the days since the last 31 October and call that number n.", BODY),
          table([["If n is", "The date is"],
                 ["0", "Whitepaper Day"],
                 ["1 to 63", "Months 1 to 3. Divide n - 1 by 21: the quotient plus 1 is the month, the remainder plus 1 is the day."],
                 ["64 to 70", "Genesis Week, day n - 63"],
                 ["71 or more", "Subtract 7 and divide as above. In leap years 113 is Nonce Day; after it, subtract 1 more."]], (90, 393)),
          Spacer(1, 10),
          P("The repository has a small library that does this from your device's clock.", BODY), PageBreak()]
    f += [P("The 17 months", H1),
          P("Each month honours someone who built Bitcoin or opened the way to it. The names are a tribute. "
            "They do not mean that the people named endorse this calendar.", BODY)]
    rows = [["Month", "Gregorian dates", "Named after"]]
    for i, m in enumerate(MONTHS):
        a, z = (s.SatoshianDate(19, "month", i + 1, k).to_gregorian() for k in (1, 21))
        rows.append([f"{i + 1}. {m['name']}", tr("{a} to {z}", a=gd(a), z=gd(z)),
                     Paragraph(f'<font name="{B}">{escape(m["honours"])}.</font> {escape(tr(m["about"]))}', CELL)])
    f += [table(rows, (104, 98, 281)), PageBreak()]
    f += [P("The 5 seasons", H1),
          P("The seasons do not follow the months or the weather. Once the first one starts with the white paper, "
            "the other four dates follow. The second lands exactly on the day of the first transaction.", BODY),
          table([["Season", "Gregorian dates", "Named after"],
                 ["1. Satoshi", "31 Oct to 11 Jan", "Satoshi Nakamoto. The origin: white paper, genesis block and first software."],
                 ["2. Finney", "12 Jan to 25 Mar", "Hal Finney. It begins on the day he received the first transaction. It has 74 days in leap years."],
                 ["3. Laszlo", "26 Mar to 6 Jun", "Laszlo Hanyecz, who bought the pizzas. The third and fourth halvings also fell here."],
                 ["4. Sassaman", "7 Jun to 18 Aug", "Len Sassaman, cypherpunk and defender of anonymity. He died on 3 July 2011."],
                 ["5. Malmi", "19 Aug to 30 Oct", "Martti Malmi, who worked with Satoshi and made the first known sale for dollars."]], (90, 105, 288)),
          Spacer(1, 16), P("Eras", H2),
          P("Above the years run the eras. Each goes from one halving to the next, about four years. "
            "We live in Era 5, which began on 20 April 2024. Era 6 is expected in the spring of 2028. "
            "The day of a new halving is a holiday when it happens.", BODY), PageBreak()]
    f += [P("The special days", H1),
          P("There are five fixed holidays. Leap years add a sixth, Nonce Day. The rest are marked days, "
            "kept to remember. They appear here in the order of the year.", BODY), Spacer(1, 6)]

    def order(m):
        return s.from_gregorian(date(2026 if m["gregorian"][5:] >= "10-31" else 2027, *map(int, m["gregorian"][5:].split("-")))).day_of_year

    items = [(order(m), day_entry(short(s.from_gregorian(date.fromisoformat(m["gregorian"]))).replace("Whitepaper Day", tr("New Year")), m["name"],
                                  gd(date.fromisoformat(m["gregorian"]), True), m["about"], m["source"], m["status"] == "holiday"))
             for m in MILESTONES]
    items.append((113.5, day_entry("Between Merkle and Hughes", "Nonce Day", "21 Feb, leap years only",
                                   "The leap day. The next one is in 2028, year 20 A.S. A day outside the months, for whatever does not fit in the rest of the year.", hol=True)))
    x = s.craig_wright_day(19)
    items.append((x.day_of_year, day_entry("19 Back, or 16 Szabo", CRAIG["name"], "1 Apr, or 28 Dec in Spain and Spanish-speaking America",
                                           CRAIG["about"], CRAIG["source"])))
    f += [e for _, e in sorted(items, key=lambda t: t[0])]
    f += [PageBreak(), P("It belongs to nobody", H1),
          P("The rules, names and texts are in the public domain. Anyone can print this calendar, translate it, change it or sell it "
            "without asking for permission.", LEAD),
          P("The structure will be fixed in version 1.0. Names, holidays and marked days remain open. If you miss a day or would "
            "honour someone else, propose it in the repository. All of them will be considered, with no fixed "
            "deadline, and each yearly edition is frozen before it is printed.", BODY),
          P('<a href="https://github.com/Satoshian-Calendar/satoshian-calendar"><u>github.com/Satoshian-Calendar/satoshian-calendar</u></a>', BODY)]
    doc.build(f)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("year", type=int, nargs="?", default=s.today().year, help="A.S. year (default: the current one)")
    p.add_argument("--out", type=Path, default=ROOT / "dist")
    p.add_argument("--lang", choices=["en"] + sorted(f.stem for f in (ROOT / "tools" / "locales").glob("*.json")), default="en",
                   help="language of the calendar and the guide")
    a = p.parse_args()
    fonts = ROOT / "tools" / "fonts"
    for name, file in ((R, "NimbusSans-Regular.ttf"), (B, "NimbusSans-Bold.ttf")):
        if not (fonts / file).exists():
            p.error(f"missing {file}: see tools/README.md")
        pdfmetrics.registerFont(TTFont(name, str(fonts / file)))
    rl_config.canvas_basefontname = R  # so that every font in the file is embedded
    a.out.mkdir(parents=True, exist_ok=True)
    if a.lang == "en":
        make_calendar(a.out / f"satoshian-calendar-{a.year}.pdf", a.year)
        make_guide(a.out / "satoshian-calendar-guide.pdf")
    else:
        LOCALE.update(json.loads((ROOT / "tools" / "locales" / f"{a.lang}.json").read_text(encoding="utf-8")))
        make_calendar(a.out / f"satoshian-calendar-{a.year}-{a.lang}.pdf", a.year)
        make_guide(a.out / f"satoshian-calendar-guide-{a.lang}.pdf")
    print("written to", a.out)


if __name__ == "__main__":
    main()
