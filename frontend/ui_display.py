import streamlit as st

def get_savings_display_value(results):
    """Return the value to display for 'Savings Considered'"""
    if "average_monthly_income" in results:
        return results["average_monthly_income"]
    return results.get("savings", 0.0)


def display_assessment_results(results):
    """Display assessment results in the UI"""
    st.subheader("Assessment Results")

    # Main metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Eligibility Score", f"{results['eligibility_score']}%")
        st.metric("Loan Amount", f"{results['loan_amount']}")
    with col2:
        st.metric("Risk Level", results['risk_level'])
        st.metric("EMI (Monthly)", f"{results['emi']}")
    with col3:
        st.metric("Status", results['status'])
        st.metric("Tenure (Years)", f"{results['loan_tenure_years']}")

    # Additional metrics
    col4, col5 = st.columns(2)
    with col4:
        st.metric("Interest Rate (%)", f"{results['interest_rate']}")
        st.metric("Savings Considered", f"{get_savings_display_value(results)}")
    with col5:
        st.metric("Experience Years", f"{results['experience_years']:.1f}")
        st.metric("Experience Level", results['experience_category'])

    # Approval conditions
    st.subheader("Approval Conditions")
    st.write(f"1. Savings >= EMI: {'✅' if results['approval_conditions']['savings_vs_emi'] else '❌'}")
    st.write(f"2. Job & 3+ Years Experience: {'✅' if results['approval_conditions']['job_and_experience'] else '❌'}")
    st.write(f"3. Family Size < 3: {'✅' if results['approval_conditions']['family_size'] else '❌'}")

    # Resume analysis summary if available
    if results.get('tech_stack') and results['tech_stack'].get('total_skills', 0) > 0:
        st.subheader("📊 Resume Analysis Summary")
        tech_stack = results['tech_stack']

        col6, col7 = st.columns(2)
        with col6:
            st.metric("Total Tech Skills", tech_stack.get('total_skills', 0))
        with col7:
            st.metric("Tech Stack Score", f"{tech_stack.get('tech_stack_score', 0)}/20")

        # Show primary technologies
        primary_tech = tech_stack.get('primary_technologies', [])
        if primary_tech:
            st.markdown("**Primary Technologies:**")
            tech_tags = " ".join([f"`{tech}`" for tech in primary_tech[:8]])
            st.markdown(tech_tags)

    # Recommendations
    st.subheader("📋 Recommendations")

    # Show base recommendations
    base_recommendations = [
        rec for rec in results['recommendations']
        if not rec.startswith(('🎯', '📚', '💰', '📈', '✅', '⚠️'))
    ]
    if base_recommendations:
        st.markdown("**Loan Eligibility:**")
        for rec in base_recommendations:
            st.write(f"• {rec}")

    # Show personalized recommendations
    personalized_recommendations = [
        rec for rec in results['recommendations']
        if rec.startswith(('🎯', '📚', '💰', '📈', '✅', '⚠️'))
    ]
    if personalized_recommendations:
        st.markdown("**Personalized Career & Financial Advice:**")
        for rec in personalized_recommendations:
            st.write(f"• {rec}")

    # Detailed analysis
    with st.expander("🔍 Detailed Analysis"):
        st.json(results)


def display_comprehensive_results():
    """Display comprehensive results section"""
    st.header("Results & Recommendations")

    if hasattr(st.session_state, 'assessment_results'):
        display_assessment_results(st.session_state.assessment_results)
    else:
        st.info("Please run the comprehensive assessment first.")
