from ui_display import get_savings_display_value

def run_comprehensive_assessment(user_data, bank_data):
    """Run full loan eligibility assessment"""
    results = {}

    # Extract savings from monthly income if available
    avg_monthly_income = bank_data.get("average_monthly_income")
    if avg_monthly_income is not None:
        savings = avg_monthly_income
    else:
        income = user_data.get('monthly_income', 0)
        expense = user_data.get('monthly_expenses', 0)
        savings = income - expense

    results['average_monthly_income'] = avg_monthly_income if avg_monthly_income is not None else savings
    results['savings'] = savings

    # Example approval condition
    results['approval_conditions'] = {
        'savings_vs_emi': savings >= results.get('emi', 0.0),
        'job_and_experience': True,  # Placeholder
        'family_size': True  # Placeholder
    }

    return results
