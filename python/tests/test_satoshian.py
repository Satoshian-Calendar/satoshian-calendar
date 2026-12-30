import json
import sys
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))
import satoshian as s  # noqa: E402


def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


class Tests(unittest.TestCase):
    def test_400_years(self):
        """A full Gregorian cycle: every day converts back and none repeats."""
        d, end, seen, starts = date(2008, 10, 31), date(2408, 10, 31), set(), {}
        while d < end:
            x = s.from_gregorian(d)
            self.assertEqual(x.to_gregorian(), d)
            self.assertNotIn(x.code, seen)
            seen.add(x.code)
            starts.setdefault((x.year, x.season), d)
            d += timedelta(days=1)
        expected = {1: (10, 31), 2: (1, 12), 3: (3, 26), 4: (6, 7), 5: (8, 19)}
        for (_, season), g in starts.items():
            self.assertEqual((g.month, g.day), expected[season])

    def test_shared_vectors(self):
        for v in load("test-vectors.json"):
            x = s.from_gregorian(date.fromisoformat(v["gregorian"]))
            self.assertEqual(
                (x.code, str(x), x.day_of_year, x.season),
                (v["code"], v["text"], v["day_of_year"], v["season"]))

    def test_data_files_match(self):
        self.assertEqual([m["name"] for m in load("months.json")], list(s.MONTHS))
        self.assertEqual([m["name"] for m in load("seasons.json")], list(s.SEASONS))
        for m in load("milestones.json"):
            self.assertEqual(s.from_gregorian(date.fromisoformat(m["gregorian"])).code, m["satoshian"])


    def test_craig_wright_day(self):
        o = load("observances.json")[0]
        exc = o["exceptions"][0]
        self.assertEqual(set(exc["regions"]), s.INNOCENTS_REGIONS)
        for year in range(1, 101):
            for region, rule in (("ES", exc), ("mx", exc), ("GB", o["default"]), ("", o["default"])):
                x = s.craig_wright_day(year, region)
                self.assertTrue(x.code.endswith(rule["satoshian"]))
                self.assertEqual(x.to_gregorian().strftime("%m-%d"), rule["gregorian_month_day"])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            s.from_gregorian(date(2008, 10, 30))
        for args in ((19, "nonce"), (92, "nonce"), (19, "month", 18, 1), (19, "month", 1, 22),
                     (19, "genesis", None, 8), (0, "whitepaper"), (19, "month"), (19, "other")):
            with self.assertRaises(ValueError):
                s.SatoshianDate(*args)

    def test_datetime_and_today(self):
        self.assertEqual(str(s.from_gregorian(datetime(2026, 12, 28, 23, 59))), "16 Szabo 19 A.S.")
        self.assertEqual(s.today().to_gregorian(), date.today())


if __name__ == "__main__":
    unittest.main()
