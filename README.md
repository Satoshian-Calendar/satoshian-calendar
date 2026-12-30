# Satoshian Calendar: a Bitcoin calendar

*[Leer en español](README.es.md)*

The Satoshian Calendar is an open Bitcoin calendar for bitcoiners. Years count from the white paper, months last 21 days and the year has five seasons of 73 days.

28 December 2026 is **16 Szabo 19 A.S.**

- 17 months × 21 days + Genesis Week (7) + Whitepaper Day (1) = 365
- 5 seasons × 73 days = 365, and 73 is the 21st prime
- Leap years add Nonce Day
- Weekdays stay the same as in the Gregorian calendar

The rules are in [SPEC.md](SPEC.md). This is a draft: names and holidays are open to proposals.

## Download

- [Printable calendar, year 19 A.S.](https://github.com/Satoshian-Calendar/satoshian-calendar/releases/latest/download/satoshian-calendar-19.pdf): 14 A4 pages, from 31 October 2026 to 9 January 2028
- [Guide](https://github.com/Satoshian-Calendar/satoshian-calendar/releases/latest/download/satoshian-calendar-guide.pdf): how the calendar works and the story of each special day
- In Spanish: [calendar](https://github.com/Satoshian-Calendar/satoshian-calendar/releases/latest/download/satoshian-calendar-19-es.pdf) and [guide](https://github.com/Satoshian-Calendar/satoshian-calendar/releases/latest/download/satoshian-calendar-guide-es.pdf)

All are in the [releases](https://github.com/Satoshian-Calendar/satoshian-calendar/releases).

## Use it

The reference implementation is one Python file with no dependencies. It reads the device's clock.

```
$ python3 python/satoshian.py
16 Szabo 19 A.S.
$ python3 python/satoshian.py 2027-01-03
1 Genesis Week 19 A.S.
```

```python
import satoshian
satoshian.today()                 # SatoshianDate(year=19, kind='month', month=3, day=16)
satoshian.today().season_name     # 'Satoshi'
satoshian.SatoshianDate(20, "nonce").to_gregorian()   # datetime.date(2028, 2, 21)
satoshian.craig_wright_day(19, "ES")   # 16 Szabo; 19 Back outside the Spanish-speaking world
```

Run the tests with `python3 python/tests/test_satoshian.py`.

## Other languages wanted

C, Rust, JavaScript, PHP, Go and any other: see [ports/README.md](ports/README.md).

## Contents

| Path | What it holds |
|---|---|
| `SPEC.md` | The rules |
| `data/` | Months, seasons, milestones, yearly observances and shared test vectors, in JSON |
| `DIRECTORY.md` | Bitcoin-only places to buy, sell and store bitcoin, with the date of the last check |
| `python/` | Reference implementation and tests |
| `tools/` | Generator of the PDFs |
| `ports/` | Community implementations |

Every document is also in Spanish, in a file ending in `.es.md`. If the two ever differ, the English one counts until the difference is fixed.

Every milestone has a source. Better sources and corrections are welcome.

## Licence

It belongs to nobody. The specification, texts and data are in the public domain under [CC0 1.0](LICENSE). Code is under the [MIT licence](LICENSE-CODE). Anyone may print and sell calendars based on it. CC0 does not cover trademarks or the rights of the people the months are named after.
