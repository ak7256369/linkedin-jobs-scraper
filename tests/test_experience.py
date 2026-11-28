import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from resolve_ats_links import MIN_YEARS, years_required


class YearsRequiredTests(unittest.TestCase):
    def test_reads_required_years(self):
        cases = {
            "5+ years of experience in software engineering": 5,
            "Requirements: 6 years of professional experience building APIs": 6,
            "At least five (5) years of experience with Python": 5,
            "3-5 years in backend development": 3,
            "2+ years with Kubernetes. 7+ years building distributed systems.": 7,
            "Minimum 8 yrs experience": 8,
            "5 or more years of relevant experience": 5,
            "You have 4 years of hands-on ML experience": 4,
        }
        for text, want in cases.items():
            self.assertEqual(years_required(text), want, text)

    def test_ignores_non_experience_years(self):
        for text in [
            "We were founded 25 years ago and serve 3 million customers.",
            "This is a 2 year contract position.",
            "Build great software with a friendly team.",
            "",
        ]:
            self.assertIsNone(years_required(text), text)

    def test_threshold(self):
        self.assertEqual(MIN_YEARS, 5)
        self.assertGreaterEqual(years_required("Junior title, but 5+ years of experience required"), MIN_YEARS)


if __name__ == "__main__":
    unittest.main()
