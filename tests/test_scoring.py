import unittest

from signals.detector import detect_from_items
from signals.fetcher import load_fixture_items
from signals.parser import extract_numbers


class ScoringTests(unittest.TestCase):
    def test_extract_numbers_with_hiring_roles(self):
        text = "Plans to hire 600 new financial advisors and create 5,000 skilled trades jobs."
        self.assertEqual(extract_numbers(text), [5000, 600])

    def test_fixture_scores_are_ranked_and_filter_noise(self):
        records = detect_from_items(load_fixture_items("fixtures/sample_items.json"))
        companies = {record.company for record in records}

        self.assertTrue({"Groundworks", "Cognizant", "Thrivent", "TSMC"}.issubset(companies))
        self.assertNotIn("ExampleSoft", companies)
        self.assertEqual(records, sorted(records, key=lambda record: record.signal_score, reverse=True))
        self.assertGreater(len({record.signal_score for record in records}), 1)


if __name__ == "__main__":
    unittest.main()
