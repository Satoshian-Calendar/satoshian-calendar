"""Satoshian Calendar: reference implementation. No dependencies, Python 3.9+.

    >>> from datetime import date
    >>> str(from_gregorian(date(2026, 12, 28)))
    '16 Szabo 19 A.S.'

Rules: ../SPEC.md. Licence: MIT (../LICENSE-CODE).
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Optional

__version__ = "0.1.0"

MONTHS = (
    "Wuille", "Dai", "Szabo", "Chaum", "Merkle", "Hughes", "Back", "Kaminsky",
    "Haber", "Zimmermann", "Stornetta", "Van der Laan", "Maxwell", "Poon",
    "Dryja", "Stark", "Antonopoulos",
)
SEASONS = ("Satoshi", "Finney", "Laszlo", "Sassaman", "Malmi")
SPECIAL = {"whitepaper": "Whitepaper Day", "genesis": "Genesis Week", "nonce": "Nonce Day"}
EPOCH = date(2008, 10, 31)
# Regions (ISO 3166-1) whose day of jokes is 28 December instead of 1 April.
INNOCENTS_REGIONS = frozenset(
    "AR BO CL CO CR CU DO EC ES GT HN MX NI PA PE PR PY SV UY VE".split())


def is_leap(year: int) -> bool:
    """True if this A.S. year contains a Gregorian 29 February."""
    g = year + 2008
    return g % 4 == 0 and (g % 100 != 0 or g % 400 == 0)


def _new_year(year: int) -> date:
    return date(year + 2007, 10, 31)


@dataclass(frozen=True)
class SatoshianDate:
    """kind is 'month', 'genesis', 'whitepaper' or 'nonce'.

    month is 1-17 only when kind is 'month'. day is 1-21 in a month, 1-7 in
    Genesis Week and 1 on the two single days.
    """
    year: int
    kind: str
    month: Optional[int] = None
    day: int = 1

    def __post_init__(self) -> None:
        if self.year < 1:
            raise ValueError("the calendar starts in year 1 A.S.")
        limits = {"month": 21, "genesis": 7, "whitepaper": 1, "nonce": 1}
        if self.kind not in limits:
            raise ValueError(f"unknown kind: {self.kind!r}")
        if not 1 <= self.day <= limits[self.kind]:
            raise ValueError(f"day out of range for {self.kind}: {self.day}")
        if self.kind == "month":
            if self.month is None or not 1 <= self.month <= 17:
                raise ValueError(f"month out of range: {self.month}")
        elif self.month is not None:
            raise ValueError(f"{self.kind} has no month number")
        if self.kind == "nonce" and not is_leap(self.year):
            raise ValueError(f"year {self.year} A.S. has no Nonce Day")

    @property
    def day_of_year(self) -> int:
        """1 on Whitepaper Day, up to 365 (366 in a leap year)."""
        if self.kind == "whitepaper":
            return 1
        if self.kind == "genesis":
            return 64 + self.day
        if self.kind == "nonce":
            return 114
        n = 1 + (self.month - 1) * 21 + self.day
        if self.month > 3:
            n += 7
        if self.month > 5 and is_leap(self.year):
            n += 1
        return n

    @property
    def season(self) -> int:
        """1-5. Season 2 has 74 days in leap years, the others always 73."""
        n = self.day_of_year
        if is_leap(self.year) and n > 114:
            n -= 1
        return (n - 1) // 73 + 1

    @property
    def season_name(self) -> str:
        return SEASONS[self.season - 1]

    @property
    def code(self) -> str:
        """Machine form (not sortable as text): AS0019-M03-16, AS0019-G-3, AS0019-W, AS0019-N."""
        y = f"AS{self.year:04d}"
        if self.kind == "month":
            return f"{y}-M{self.month:02d}-{self.day:02d}"
        return {"genesis": f"{y}-G-{self.day}", "whitepaper": f"{y}-W", "nonce": f"{y}-N"}[self.kind]

    def __str__(self) -> str:
        if self.kind == "month":
            return f"{self.day} {MONTHS[self.month - 1]} {self.year} A.S."
        prefix = f"{self.day} " if self.kind == "genesis" else ""
        return f"{prefix}{SPECIAL[self.kind]} {self.year} A.S."

    def to_gregorian(self) -> date:
        return _new_year(self.year) + timedelta(days=self.day_of_year - 1)


def from_gregorian(d: date) -> SatoshianDate:
    """Convert a civil (Gregorian) date. Dates before 2008-10-31 raise ValueError."""
    d = date(d.year, d.month, d.day)  # drops the time if given a datetime
    if d < EPOCH:
        raise ValueError("the Satoshian Calendar starts on 2008-10-31")
    year = d.year - 2007 if (d.month, d.day) >= (10, 31) else d.year - 2008
    n = (d - _new_year(year)).days  # 0 on Whitepaper Day
    if n == 0:
        return SatoshianDate(year, "whitepaper")
    if 64 <= n <= 70:
        return SatoshianDate(year, "genesis", day=n - 63)
    if is_leap(year):
        if n == 113:
            return SatoshianDate(year, "nonce")
        if n > 113:
            n -= 1
    if n > 70:
        n -= 7
    return SatoshianDate(year, "month", (n - 1) // 21 + 1, (n - 1) % 21 + 1)


def today() -> SatoshianDate:
    """Today's date from this device's clock and local time zone."""
    return from_gregorian(date.today())


def craig_wright_day(year: int, region: str = "") -> SatoshianDate:
    """Craig Wright Day of an A.S. year: 16 Szabo in Spain and Spanish-speaking
    America, 19 Back everywhere else. region is an ISO 3166-1 code, like "ES".
    """
    if region.upper() in INNOCENTS_REGIONS:
        return SatoshianDate(year, "month", 3, 16)
    return SatoshianDate(year, "month", 7, 19)


def main() -> None:
    p = argparse.ArgumentParser(description="Print a date in the Satoshian Calendar")
    p.add_argument("date", nargs="?", help="Gregorian date YYYY-MM-DD (default: today)")
    p.add_argument("--code", action="store_true", help="print the machine form")
    a = p.parse_args()
    try:
        s = from_gregorian(date.fromisoformat(a.date)) if a.date else today()
    except ValueError as e:
        p.error(str(e))
    print(s.code if a.code else s)


if __name__ == "__main__":
    main()
