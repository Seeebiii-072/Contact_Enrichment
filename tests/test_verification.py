import unittest

from enrichment_app.verification import normalize_text, verify_linkedin_name


class VerificationTests(unittest.TestCase):
    def test_normalize_text_matches_existing_behavior(self):
        self.assertEqual(normalize_text("Zane-Talton"), "zane talton")
        self.assertEqual(normalize_text("  Zane Talton!  "), "zane talton")

    def test_exact_linkedin_slug_match(self):
        self.assertTrue(
            verify_linkedin_name(
                "Zane Talton",
                "https://www.linkedin.com/in/zane-talton"
            )
        )

    def test_first_last_match_allows_middle_initial(self):
        self.assertTrue(
            verify_linkedin_name(
                "Ingrid Padilla",
                "https://www.linkedin.com/in/ingrid-y-padilla"
            )
        )

    def test_mismatching_profile_is_rejected(self):
        self.assertFalse(
            verify_linkedin_name(
                "Zane Talton",
                "https://www.linkedin.com/in/xavier-talton"
            )
        )

    def test_invalid_url_is_rejected(self):
        self.assertFalse(
            verify_linkedin_name(
                "Zane Talton",
                "https://example.com/in/zane-talton"
            )
        )


if __name__ == "__main__":
    unittest.main()
