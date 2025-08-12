import streamlit as st
import os
from modules.utils import save_uploaded_file
from modules.document_processing import process_document
from modules.bank_analysis import (
    analyze_bank_statement_simple,
    analyze_date_bank_statement_for_income
)
from ui_display import display_assessment_results

def display_bank_analysis_section():
    st.header("Bank Statement Analysis")

    uploaded_file = st.file_uploader(
        "Upload Bank Statement (PDF or Image)",
        type=['pdf', 'png', 'jpg', 'jpeg'],
    )

    if uploaded_file is not None:
        saved_path = save_uploaded_file(uploaded_file, directory="uploads")
        st.success(f"File uploaded: {uploaded_file.name}")

        if st.button("Analyze Bank Statement"):
            with st.spinner("Processing bank statement..."):
                result = process_document(saved_path)

                if result['success']:
                    st.success("Document processed successfully!")

                    extracted_text = result.get('text', "")
                    df = result['tables'][0] if result.get('tables') else None

                    # Run analysis
                    analysis = analyze_bank_statement_simple(df) if df is not None else {}
                    income_analysis = analyze_date_bank_statement_for_income(extracted_text)

                    # Save in session for comprehensive assessment
                    st.session_state.bank_analysis = {**analysis, **income_analysis}

                    # Show results
                    display_assessment_results({
                        'eligibility_score': 0,
                        'loan_amount': 0,
                        'risk_level': '',
                        'emi': 0,
                        'status': '',
                        'loan_tenure_years': 0,
                        'interest_rate': 0,
                        'experience_years': 0,
                        'experience_category': '',
                        'approval_conditions': {
                            'savings_vs_emi': False,
                            'job_and_experience': False,
                            'family_size': False
                        },
                        'recommendations': [],
                        'tech_stack': {},
                        'average_monthly_income': income_analysis.get("average_monthly_income", 0.0),
                        'savings': income_analysis.get("average_monthly_income", 0.0)
                    })
                else:
                    st.error(f"Processing failed: {result['error']}")
