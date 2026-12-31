import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from analyze import clean_data, counts, tables


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.raw = pd.DataFrame([
            dict(show_id="s1", type=" movie ", title=" A ", director="Not Given",
                 country="India, Canada", date_added="January 2, 2020",
                 release_year=2019, rating="pg", duration="90 min", listed_in="Drama, Comedy"),
            dict(show_id="s2", type="TV Show", title="B", director="Director",
                 country="India", date_added="bad date", release_year=2020,
                 rating="TV-MA", duration="2 Seasons", listed_in="Drama"),
        ])

    def test_clean_and_deduplicate(self):
        data = clean_data(pd.concat([self.raw, self.raw.iloc[[0]]], ignore_index=True))
        self.assertEqual(len(data), 2)
        self.assertTrue(pd.isna(data.loc[0, "director"]))
        self.assertEqual(data.loc[0, "rating"], "PG")
        self.assertEqual(data.loc[1, "duration_unit"], "seasons")
        self.assertTrue(pd.isna(data.loc[1, "date_added"]))

    def test_multicountry_counts(self):
        data = clean_data(self.raw)
        result = counts(data, "country", split=True).set_index("country")
        self.assertEqual(result.loc["India", "titles"], 2)
        self.assertEqual(result.loc["Canada", "titles"], 1)

    def test_summary_totals(self):
        result = tables(clean_data(self.raw))
        self.assertEqual(result["content_type"]["titles"].sum(), 2)
        self.assertEqual(result["ratings"]["total"].sum(), 2)
        self.assertEqual(result["release_years"]["titles"].sum(), 2)

    def test_missing_columns_rejected(self):
        with self.assertRaises(ValueError):
            clean_data(self.raw.drop(columns=["show_id"]))


if __name__ == "__main__":
    unittest.main()

