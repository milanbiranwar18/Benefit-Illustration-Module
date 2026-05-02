from django.test import TestCase
from datetime import date
from apps.calculations.engine import BenefitIllustrationEngine

class CalculationEngineTests(TestCase):
    def setUp(self):
        self.engine = BenefitIllustrationEngine()
        self.base_data = {
            'dob': date(1990, 1, 1),
            'policy_start_date': date(2024, 5, 2),
            'sum_assured': 500000.0,
            'policy_term': 20,
            'premium_paying_term': 10,
            'frequency': 'annual',
            'policy_type': 'endowment',
        }

    def test_calculate_age_before_birthday(self):
        age = self.engine.calculate_age(date(1990, 6, 15), date(2024, 6, 14))
        self.assertEqual(age, 33)

    def test_calculate_age_after_birthday(self):
        age = self.engine.calculate_age(date(1990, 3, 1), date(2024, 5, 2))
        self.assertEqual(age, 34)

    def test_row_count_equals_policy_term(self):
        data = self.base_data.copy()
        data['policy_term'] = 15
        rows = self.engine.generate_illustration(data)
        self.assertEqual(len(rows), 15)

    def test_gsv_is_zero_in_first_two_years(self):
        rows = self.engine.generate_illustration(self.base_data)
        self.assertEqual(rows[0]['guaranteed_surrender_value'], 0.0)
        self.assertEqual(rows[1]['guaranteed_surrender_value'], 0.0)
