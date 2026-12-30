# Ports

*[Leer en español](README.es.md)*

Each language has its own folder: `ports/c`, `ports/rust`, `ports/php` and so on.

A port needs:

1. A function that takes a Gregorian date and returns year, kind, month, day and season.
2. A function that does the same for today, using the device's clock and local time zone.
3. The reverse conversion, to Gregorian.
4. A test that checks every entry in `../data/test-vectors.json`.
5. A short README with one example.

Optional: Craig Wright Day by region, from `../data/observances.json`. Take the region as a parameter; the device's language alone does not give it.

Avoid dependencies where the language allows it. Store month numbers and keep the names in one table, since names may change between editions. Do not compute days by dividing seconds by 86,400 in local time: daylight saving time breaks it.

Ports are published under the MIT licence.
