# Satoshian Calendar: specification

*[Leer en español](SPEC.es.md)*

Status: draft 0.1

## Year

1. Year 1 A.S. (Anno Satoshi) starts on Gregorian 31 October 2008, the day the Bitcoin white paper was published. There is no year 0, and dates before the epoch are undefined.
2. Every year starts on Gregorian 31 October. Gregorian year `g` contains the start of year `g - 2007`.
3. Year `n` is a leap year if Gregorian year `n + 2008` is one. So 4, 8, 12, 16, 20 and so on are leap years; 92 (2100) is not.

## Order of the days

| Part | Length | Gregorian dates |
|---|---|---|
| Whitepaper Day | 1 | 31 Oct |
| Months 1 to 3 | 3 × 21 | 1 Nov to 2 Jan |
| Genesis Week | 7 | 3 to 9 Jan |
| Months 4 and 5 | 2 × 21 | 10 Jan to 20 Feb |
| Nonce Day, leap years only | 1 | 21 Feb |
| Months 6 to 17 | 12 × 21 | 21 Feb (22 Feb in leap years) to 30 Oct |

Whitepaper Day, Genesis Week and Nonce Day belong to no month. The seven-day week is never interrupted: every day keeps its Gregorian weekday.

Month names are in [data/months.json](data/months.json). They may change between yearly editions, so software should store month numbers.

## Seasons

There are 5 seasons of 73 days, independent of the months. They start on 31 Oct, 12 Jan, 26 Mar, 7 Jun and 19 Aug. In leap years season 2 has 74 days, because it contains Nonce Day.

## Day boundary

A day starts at local midnight, as in civil time. Software uses the local date of the device. In the data files, on-chain events use UTC dates. Other events use the date by which they are commonly known, usually local.

## Writing dates

| Kind | Text | Machine form |
|---|---|---|
| Month day | 16 Szabo 19 A.S. | `AS0019-M03-16` |
| Genesis Week | 1 Genesis Week 19 A.S. | `AS0019-G-1` |
| Whitepaper Day | Whitepaper Day 19 A.S. | `AS0019-W` |
| Nonce Day | Nonce Day 20 A.S. | `AS0020-N` |

Machine forms do not sort chronologically as text. Sort by Gregorian date or by day of the year.

## Algorithm

Input: a Gregorian date on or after 2008-10-31.

```
year = g.year - 2007 if (g.month, g.day) >= (10, 31) else g.year - 2008
leap = is_gregorian_leap(year + 2008)
n    = days from 31 October (Gregorian year `year + 2007`) to g

if n == 0:            Whitepaper Day
if 64 <= n <= 70:     Genesis Week, day n - 63
if leap and n == 113: Nonce Day
if leap and n > 113:  n = n - 1
if n > 70:            n = n - 7
month = (n - 1) div 21 + 1
day   = (n - 1) mod 21 + 1
```

An implementation is conformant if it reproduces every entry in [data/test-vectors.json](data/test-vectors.json).
