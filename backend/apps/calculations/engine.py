import math
from datetime import date

PREMIUM_RATES = {
    18: {10: 94.50, 15: 62.80, 20: 49.90, 25: 43.50, 30: 40.20},
    20: {10: 95.00, 15: 63.20, 20: 50.30, 25: 43.90, 30: 40.70},
    25: {10: 96.50, 15: 64.50, 20: 51.05, 25: 45.05, 30: 42.05},
    30: {10: 101.90, 15: 68.90, 20: 54.90, 25: 47.90, 30: 44.90},
    35: {10: 109.90, 15: 75.10, 20: 59.90, 25: 52.90, 30: 49.90},
    40: {10: 120.90, 15: 83.90, 20: 66.90, 25: 58.90, 30: 55.90},
    45: {10: 136.90, 15: 96.90, 20: 76.90, 25: 67.90, 30: 64.90},
    50: {10: 160.90, 15: 115.90, 20: 91.90, 25: 80.90},
    55: {10: 195.90, 15: 142.90},
    60: {10: 250.90},
}

BONUS_RATES = {
    'endowment': 45.0,
    'money_back': 40.0,
    'term': 0.0,
}

TERMINAL_BONUS_RATE = 0.25

FREQUENCY_FACTORS = {
    'annual': 1.000,
    'semi_annual': 1.020,
    'quarterly': 1.030,
    'monthly': 1.040,
}

FREQUENCY_COUNT = {
    'annual': 1,
    'semi_annual': 2,
    'quarterly': 4,
    'monthly': 12,
}

GSV_FACTORS = {
    1: 0.00, 2: 0.00, 3: 0.30, 4: 0.50, 5: 0.50,
    6: 0.55, 7: 0.60, 8: 0.65, 9: 0.70, 10: 0.75,
    11: 0.80, 12: 0.85, 13: 0.90, 14: 0.90, 15: 0.90,
    16: 0.90, 17: 0.90, 18: 0.90, 19: 0.90, 20: 0.90,
    25: 0.90, 30: 0.90,
}

class BenefitIllustrationEngine:

    def calculate_age(self, dob, reference_date):
        age = reference_date.year - dob.year
        if (reference_date.month, reference_date.day) < (dob.month, dob.day):
            age -= 1
        return age

    def get_gsv_factor(self, year):
        if year in GSV_FACTORS:
            return GSV_FACTORS[year]
        max_defined = max(GSV_FACTORS.keys())
        if year > max_defined:
            return GSV_FACTORS[max_defined]
        
        # Simple floor if exact not found
        lower = max(k for k in GSV_FACTORS if k <= year)
        return GSV_FACTORS[lower]

    def lookup_rate(self, age, term):
        defined_ages = sorted(PREMIUM_RATES.keys())
        defined_terms = sorted({t for rates in PREMIUM_RATES.values() for t in rates})

        age_band = max((a for a in defined_ages if a <= age), default=defined_ages[0])
        term_key = max((t for t in defined_terms if t <= term), default=defined_terms[0])

        age_rates = PREMIUM_RATES.get(age_band, {})
        rate = age_rates.get(term_key)

        if rate is None:
            raise ValueError(f'No premium rate for age={age}, term={term}')
        return rate

    def calculate_annual_premium(self, sum_assured, entry_age, policy_term, frequency):
        rate = self.lookup_rate(entry_age, policy_term)
        frequency_factor = FREQUENCY_FACTORS.get(frequency, 1.0)
        premium = (sum_assured / 1000.0) * rate * frequency_factor
        return round(premium, 2)

    def generate_illustration(self, data):
        dob = data['dob']
        start_date = data['policy_start_date']
        sum_assured = float(data['sum_assured'])
        policy_term = data['policy_term']
        ppt = data['premium_paying_term']
        frequency = data['frequency']
        policy_type = data['policy_type']

        entry_age = self.calculate_age(dob, start_date)
        annual_premium = self.calculate_annual_premium(sum_assured, entry_age, policy_term, frequency)
        
        freq_count = FREQUENCY_COUNT.get(frequency, 1)
        installment = round(annual_premium / freq_count, 2)
        bonus_rate = BONUS_RATES.get(policy_type, 0.0)

        rows = []
        cumulative_premium = 0.0
        cumulative_bonus = 0.0

        for year in range(1, policy_term + 1):
            age = entry_age + year - 1
            paying = year <= ppt

            yr_premium = annual_premium if paying else 0.0
            cumulative_premium += yr_premium

            srb_this_year = (bonus_rate * sum_assured / 1000.0) if paying else 0.0
            cumulative_bonus += srb_this_year

            death_benefit = max(sum_assured + cumulative_bonus, 10 * annual_premium)

            gsv = round(self.get_gsv_factor(year) * cumulative_premium, 2)

            total_premiums_due = annual_premium * ppt
            paid_up_sa = (sum_assured * (cumulative_premium / total_premiums_due)) if total_premiums_due > 0 else 0.0
            ssv = round(max(gsv, paid_up_sa), 2)

            maturity = None
            if year == policy_term:
                terminal_bonus = round(TERMINAL_BONUS_RATE * cumulative_bonus, 2)
                maturity = round(sum_assured + cumulative_bonus + terminal_bonus, 2)

            rows.append({
                'year': year,
                'age': age,
                'annual_premium': round(yr_premium, 2),
                'installment_premium': round(installment if paying else 0.0, 2),
                'total_premium_paid': round(cumulative_premium, 2),
                'simple_reversionary_bonus': round(srb_this_year, 2),
                'total_bonus_accrued': round(cumulative_bonus, 2),
                'death_benefit': round(death_benefit, 2),
                'guaranteed_surrender_value': gsv,
                'special_surrender_value': ssv,
                'maturity_benefit': maturity,
            })

        return rows
