import unittest

from src.nlp import extract_requirements
from src.validator import validate_requirements


class NlpAndValidationTests(unittest.TestCase):
    def test_extracts_requirements_from_readme_example(self):
        requirements = extract_requirements(
            "Find me a laptop under ₹65,000 with 16GB RAM and 512GB storage "
            "for programming."
        )

        self.assertEqual(requirements["category"], "laptop")
        self.assertEqual(requirements["budget"], 65000)
        self.assertEqual(requirements["ram_gb"], 16)
        self.assertEqual(requirements["storage_gb"], 512)
        self.assertEqual(requirements["use_case"], "programming")

    def test_extracts_indian_budget_formats(self):
        self.assertEqual(
            extract_requirements("smartphone under 1.5 lakh")["budget"],
            150000,
        )
        self.assertEqual(
            extract_requirements("budget is ₹65k")["budget"],
            65000,
        )
        self.assertEqual(
            extract_requirements("increase my budget to ₹80,000")["budget"],
            80000,
        )

    def test_extracts_features_and_tb_storage(self):
        requirements = extract_requirements(
            "I need headphones with ANC and long battery life, or a 1TB SSD"
        )

        self.assertEqual(
            requirements["features"], ["noise_cancellation", "long_battery"]
        )
        self.assertEqual(requirements["storage_gb"], 1024)

    def test_validation_reports_invalid_values(self):
        errors = validate_requirements(
            {
                "category": "camera",
                "budget": 0,
                "ram_gb": -1,
                "storage_gb": 0,
                "features": ["unsupported_feature"],
                "use_case": "drone_flying",
            }
        )

        self.assertEqual(len(errors), 6)
        self.assertIn("Unsupported category: camera", errors)
        self.assertIn("Budget must be greater than zero.", errors)
        self.assertIn("RAM must be greater than zero.", errors)
        self.assertIn("Storage must be greater than zero.", errors)
        self.assertIn("Unsupported features: unsupported_feature", errors)
        self.assertIn("Unsupported use case: drone_flying", errors)


if __name__ == "__main__":
    unittest.main()
