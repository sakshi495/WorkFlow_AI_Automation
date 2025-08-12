import streamlit as st
import pandas as pd
import logging
from typing import Dict, Any
import os 
from dotenv import load_dotenv
load_dotenv()
logger = logging.getLogger(__name__)

# Add at the very top of ui_components.py
import streamlit as st
api_key=os.getenv("GOOGLE_API_KEY")


if 'application_data' not in st.session_state:
    st.session_state.application_data = {}
if 'bank_analysis' not in st.session_state:
    st.session_state.bank_analysis = {}

def display_basic_information_section():
    """Display the basic information section"""
    st.header("Basic Information")
        
    st.session_state.application_data['name'] = st.text_input(
        "Full Name",
        value=st.session_state.application_data.get('name', ''),
        placeholder="Enter your full name (e.g., Sakshi Parashar)"
    )
    st.session_state.application_data['age'] = st.number_input(
        "Age", 
        min_value=18, 
        max_value=100, 
        value=st.session_state.application_data.get('age', 30)
    )
    st.session_state.application_data['family_size'] = st.number_input(
        "Family Size", 
        min_value=1, 
        max_value=20, 
        value=st.session_state.application_data.get('family_size', 4),
        help="Number of family members,if larger than 4, and you are the sole responsible for the family, please enter 5"
    )
    
    st.session_state.application_data['employment_status'] = st.selectbox(
        "Employment Status",
        ["Employed", "Unemployed", "Self-employed", "Student", "Retired"],
        index=["Employed", "Unemployed", "Self-employed", "Student", "Retired"].index(
            st.session_state.application_data.get('employment_status', 'Employed')
        )
    )
    # Currency selection
    st.session_state.application_data['currency'] = st.selectbox(
        "Select Currency",
        ["$", "€", "£", "₹", "¥"],
        index=0,
        help="Choose your preferred currency"
    )
    
    # Financial information section with options
    st.subheader(" Financial Information")
    
    # Option selection
    financial_option = st.radio(
        "How would you like to provide your financial information?",
        ["Enter manually", "Use bank statement analysis", "Skip for now"],
    )
    
    if financial_option == "Enter manually":
        st.info(" Please enter your financial information manually")
        
        st.session_state.application_data['monthly_income'] = st.number_input(
            f"Monthly Income ({st.session_state.application_data['currency']})",
            min_value=0,
            max_value=100000,
            value=st.session_state.application_data.get('monthly_income', 0),
            step=100,
            help="Enter your monthly income"
        )
        st.session_state.application_data['monthly_expenses'] = st.number_input(
            f"Monthly Expenses ({st.session_state.application_data['currency']})",
            min_value=0,
            max_value=1000000,
            value=st.session_state.application_data.get('monthly_expenses', 0),
            step=100,
            help="Enter your monthly expenses"
        )
        st.session_state.application_data['emergency_savings'] = st.number_input(
            f"Emergency Savings ({st.session_state.application_data['currency']})",
            min_value=0,
            max_value=10000000,
            value=st.session_state.application_data.get('emergency_savings', 0),
            step=100,
            help="Enter your emergency savings amount"
        )
        
    elif financial_option == "Use bank statement analysis":
        st.info(" You can upload your bank statement in the next section for automated analysis")
        
        # Create a button that will trigger navigation
        if st.button(" Go to Bank Statement Analysis", type="primary"):
            st.session_state.navigate_to_bank_analysis = True
            st.rerun()
        
        # Set default values to 0 when using bank statement analysis
        st.session_state.application_data['monthly_income'] = 0
        st.session_state.application_data['monthly_expenses'] = 0
        st.session_state.application_data['emergency_savings'] = 0
        
    else:  # Skip for now
        st.info(" You can provide financial information later or use bank statement analysis")
        # Set default values to 0 when skipping
        st.session_state.application_data['monthly_income'] = 0
        st.session_state.application_data['monthly_expenses'] = 0
        st.session_state.application_data['emergency_savings'] = 0

def display_bank_analysis_section(components):
    import logging
    import os
    logger = logging.getLogger(__name__)

    st.header(" Bank Statement Analysis")

    uploaded_file = st.file_uploader(
        "Upload Bank Statement (PDF or Image)",
        type=['pdf', 'png', 'jpg', 'jpeg'],
    )

    if uploaded_file is not None:
        # Save uploaded file to 'uploads' directory
        from modules.utils import save_uploaded_file
        saved_path = save_uploaded_file(uploaded_file, directory="uploads")
        st.success(f" File uploaded: {uploaded_file.name}")

        if st.button(" Analyze Bank Statement"):
            with st.spinner("Processing bank statement..."):
                try:
                    from modules.document_processing import process_document
                    result = process_document(saved_path)

                    if result['success']:
                        st.success(" Document processed successfully!")

                        # Display method info
                        method = result.get('method', 'unknown')
                        extraction_method = result.get('extraction_method', 'unknown')
                        st.info(f"📋 Processing Method: {method.upper()}")
                        if extraction_method != 'none':
                            st.info(f" Table Extraction Method: {extraction_method.upper()}")

                        # Show extracted tables if available
                        if result.get('has_tables', True):
                            st.subheader(" Extracted Tables")
                            tables = result['tables']
                            if tables and hasattr(tables[0], 'to_dict'):
                                for i, df in enumerate(tables):
                                    st.write(f"Table {i+1}")
                                    st.dataframe(df, use_container_width=True, hide_index=True)
                            else:
                                from modules.table_extraction_simple import display_extracted_tables
                                display_extracted_tables(tables)

                        # View extracted text
                        with st.expander("📄 View Extracted Text"):
                            st.text(result['text'])

                        # Import analysis functions
                        from modules.bank_analysis import (
                            analyze_bank_statement_simple,
                            analyze_date_bank_statement_for_income
                        )

                        # Get first table for numeric analysis
                        if result.get('has_tables') and result.get('tables'):
                            df = result['tables'][0]
                        else:
                            st.warning("No tables found for analysis")
                            return

                        # Extract text from this processed file
                        extracted_text = result.get('text', "")

                        # Run basic deposits/withdrawals analysis
                        analysis = analyze_bank_statement_simple(df)

                        # Run our income/day calculation
                        api_key = os.getenv("GOOGLE_API_KEY")
                        income_analysis = analyze_date_bank_statement_for_income(extracted_text, api_key)

                        # Store results in session state
                        st.session_state.bank_analysis = analysis

                        # Display both sets of results
                        display_bank_analysis_results(analysis)

                        if "error" not in income_analysis:
                            st.subheader("📊 Income Analysis")
                            st.metric("Number of Days", income_analysis["number_of_days"])
                            st.metric("Average Monthly Income", f"{st.session_state.application_data.get('currency', '$')} {income_analysis['average_monthly_income']:.2f}")
                        else:
                            st.error(f"Income Analysis Error: {income_analysis['error']}")

                    else:
                        st.error(f" Processing failed: {result['error']}")

                except Exception as e:
                    st.error(f" Analysis failed: {str(e)}")
                    logger.error(f"Bank analysis error: {e}")

# def display_bank_analysis_section(components):
#     import logging

#     logger = logging.getLogger(__name__)

#     """Display the bank statement analysis section"""
#     st.header(" Bank Statement Analysis")
    
#     # File upload
#     uploaded_file = st.file_uploader(
#         "Upload Bank Statement (PDF or Image)",
#         type=['pdf', 'png', 'jpg', 'jpeg'],
#     )
    
#     if uploaded_file is not None:
#         # Save uploaded file to uploads directory
#         from modules.utils import save_uploaded_file
#         saved_path = save_uploaded_file(uploaded_file, directory="uploads")
#         st.success(f" File uploaded: {uploaded_file.name}")
        
#         # Process document
#         if st.button(" Analyze Bank Statement"):
#             with st.spinner("Processing bank statement..."):
#                 try:
#                     from modules.document_processing import process_document
#                     result = process_document(saved_path)
                    
#                     if result['success']:
#                         st.success(" Document processed successfully!")
                        
#                         # Display processing method used
#                         method = result.get('method', 'unknown')
#                         extraction_method = result.get('extraction_method', 'unknown')
#                         st.info(f"📋 Processing Method: {method.upper()}")
#                         if extraction_method != 'none':
#                             st.info(f" Table Extraction Method: {extraction_method.upper()}")
                        
#                         # Display extracted tables if any
#                         if result.get('has_tables', True):
#                             st.subheader(" Extracted Tables")
#                             tables = result['tables']
#                             # Debug: Log the contents and type of tables
#                             import logging
#                             logger = logging.getLogger(__name__)
#                             logger.info(f"Extracted tables: {tables}")
#                             logger.info(f"Type of tables: {type(tables)}; Type of first table: {type(tables[0]) if tables else 'None'}")
#                             # If tables are DataFrames (from direct PDF extraction), display them directly
#                             if tables and hasattr(tables[0], 'to_dict'):
#                                 for i, df in enumerate(tables):
#                                     st.write(f"Table {i+1}")
#                                     st.dataframe(df, use_container_width=True, hide_index=True)
#                             else:
#                                 from modules.table_extraction_simple import display_extracted_tables
#                                 display_extracted_tables(tables)
                        
#                         # Show extracted text
#                         with st.expander("📄 View Extracted Text"):
#                             st.text(result['text'])
                        
#                         # Analyze bank statement using simplified approach
#                         from modules.bank_analysis import (
#                             analyze_bank_statement_simple,
#                             analyze_date_bank_statement_for_income
#                         )
                        
#                         # Use the already extracted table from processing
#                         if result.get('has_tables') and result.get('tables'):
#                             df = result['tables'][0]
#                         else:
#                             st.warning("No tables found for analysis")
#                             return

#                         # Use simple analysis - no LLM involved
#                         analysis = analyze_bank_statement_simple(df)
                        
#                         # Get income analysis
#                         income_analysis = analyze_date_bank_statement_for_income(extracted_text, api_key)
                        
#                         # Store results
#                         st.session_state.bank_analysis = analysis
                        
#                         # Display results
#                         display_bank_analysis_results(analysis, income_analysis)
                        
#                     else:
#                         st.error(f" Processing failed: {result['error']}")
                        
#                 except Exception as e:
#                     st.error(f" Analysis failed: {str(e)}")
#                     logger.error(f"Bank analysis error: {e}")

def display_bank_analysis_results(analysis):
    """Display bank analysis results"""
    st.subheader(" Bank Statement Analysis Results")
    
    # Get currency from session state, default to USD if not set
    currency = st.session_state.application_data.get('currency', 'USD')
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("Total Income", f"{currency} {analysis['total_income']:,.2f}")
        st.metric("Total Expenses", f"{currency} {analysis['total_expense']:,.2f}")
        
    
    with col2:
        st.metric("Net Balance", f"{currency} {analysis['estimated_remaining_balance']:,.2f}")
        st.metric("Transaction Count", f"{analysis.get('transaction_count', 0)}")
    
    
    # Show analysis method info
    if analysis.get('method') == 'dataframe_direct':
        st.info(" Analysis based on deposits and withdrawals columns - no LLM involved")
    
    # Display transactions if available
    if analysis.get('transactions'):
        st.subheader("📋 Transaction Details")
        df = pd.DataFrame(analysis['transactions'])
        st.dataframe(df)
    

def display_resume_analysis_section(components):
    """Display the resume analysis section"""
    st.header(" Resume Analysis")
    
    # File upload
    uploaded_file = st.file_uploader(
        "Upload Resume (PDF or Image)",
        type=['pdf', 'png', 'jpg', 'jpeg'],
        help="Upload your resume for automated analysis"
    )
    
    if uploaded_file is not None:
        # Save uploaded file to uploads directory
        from modules.utils import save_uploaded_file
        saved_path = save_uploaded_file(uploaded_file, directory="uploads")
        st.success(f" File uploaded: {uploaded_file.name}")
        
        # Process document
        if st.button(" Analyze Resume"):
            with st.spinner("Processing resume..."):
                try:
                    # Process the document
                    from modules.document_processing import process_document
                    result = process_document(saved_path)
                    
                    if result['success']:
                        st.success(" Document processed successfully!")
                        
                        # Display processing method used
                        method = result.get('method', 'unknown')
                        st.info(f"📋 Processing Method: {method.upper()}")
                        
                        # Show extracted text
                        with st.expander("📄 View Extracted Text"):
                            st.text(result['text'])
                        
                        # Analyze resume using comprehensive analysis
                        from modules.resume_analysis import analyze_resume_comprehensive
                        
                        resume_analysis = analyze_resume_comprehensive(result['text'])
                        
                        # Store results
                        st.session_state.resume_analysis = resume_analysis
                        
                        # Display results
                        display_resume_analysis_results(resume_analysis)
                        
                    else:
                        st.error(f" Processing failed: {result['error']}")
                        
                except Exception as e:
                    st.error(f" Analysis failed: {str(e)}")
                    logger.error(f"Resume analysis error: {e}")

def display_resume_analysis_results(analysis):
    """Display resume analysis results"""
    st.subheader(" Resume Analysis Results")
    
    # Experience Analysis
    experience = analysis['experience_analysis']
    tech_stack = analysis['tech_stack_analysis']
    
    # Display experience category prominently
    st.markdown("###  Experience Level")
    
    # Color-coded experience category
    category = experience['category']
    years = experience['years_of_experience']
    
    if category == "Fresher":
        st.success(f"**{category}** - {years:.1f} years of experience")
        st.info("💡 This candidate is suitable for entry-level positions")
    elif category == "Intermediate":
        st.warning(f"**{category}** - {years:.1f} years of experience")
        st.info("💡 This candidate is suitable for mid-level positions")
    else:  # Highly Experienced
        st.error(f"**{category}** - {years:.1f} years of experience")
        st.info("💡 This candidate is suitable for senior-level positions")
    
    # Display metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Years of Experience", f"{years:.1f}")
    
    with col2:
        st.metric("Total Tech Skills", tech_stack['total_skills'])
    
    with col3:
        st.metric("Overall Score", f"{analysis['overall_score']:.1f}/15")
    
    # Tech Stack Analysis
    st.markdown("### 🛠️ Tech Stack Analysis")
    
    if tech_stack['total_skills'] > 0:
        # Display primary technologies
        st.markdown("**Primary Technologies:**")
        primary_tech = tech_stack['primary_technologies']
        if primary_tech:
            tech_tags = " ".join([f"`{tech}`" for tech in primary_tech[:8]])
            st.markdown(tech_tags)
        
        # Display tech stack by category
        with st.expander("📊 Detailed Tech Stack by Category"):
            for category, technologies in tech_stack['tech_stack'].items():
                if technologies:
                    st.markdown(f"**{category.replace('_', ' ').title()}:**")
                    tech_list = ", ".join(technologies)
                    st.markdown(f"`{tech_list}`")
                    st.markdown("---")
    else:
        st.warning("⚠️ No technical skills detected in the resume")
    
    # Summary
    st.markdown("### 📝 Summary")
    st.info(analysis['summary'])
    
    # Show detailed experience analysis
    with st.expander("🔍 Detailed Experience Analysis"):
        st.json(experience)
    
    # Show detailed tech stack analysis
    with st.expander("🔍 Detailed Tech Stack Analysis"):
        st.json(tech_stack)

def display_additional_documents_section(components):
    """Display the additional documents section"""
    st.header("🟡 Additional Documents")
    
    # File upload for additional documents
    uploaded_files = st.file_uploader(
        "Upload Additional Documents (PDF or Image)",
        type=['pdf', 'png', 'jpg', 'jpeg'],
        accept_multiple_files=True,
        help="Upload any additional supporting documents"
    )
    
    if uploaded_files:
        st.success(f" {len(uploaded_files)} files uploaded")
        
        # Process documents
        if st.button(" Process Documents"):
            with st.spinner("Processing documents..."):
                processed_docs = []
                from modules.utils import save_uploaded_file
                for uploaded_file in uploaded_files:
                    try:
                        # Save uploaded file to uploads directory
                        saved_path = save_uploaded_file(uploaded_file, directory="uploads")
                        # Process the document
                        from modules.document_processing import process_document
                        result = process_document(saved_path)
                        processed_docs.append({
                            'filename': uploaded_file.name,
                            'success': result['success'],
                            'text': result['text'] if result['success'] else '',
                            'error': result['error'],
                            'tables': result.get('tables', []),
                            'has_tables': result.get('has_tables', False),
                            'table_count': result.get('table_count', 0),
                            'method': result.get('method', 'unknown'),
                            'extraction_method': result.get('extraction_method', 'none')
                        })
                    except Exception as e:
                        processed_docs.append({
                            'filename': uploaded_file.name,
                            'success': False,
                            'text': '',
                            'error': str(e),
                            'tables': [],
                            'has_tables': False,
                            'table_count': 0,
                            'method': 'error',
                            'extraction_method': 'none'
                        })
                # Store results
                st.session_state.additional_documents = processed_docs
                # Display results
                display_additional_documents_results(processed_docs)

def display_additional_documents_results(documents):
    """Display additional documents processing results"""
    st.subheader("📋 Document Processing Results")
    
    for doc in documents:
        if doc['success']:
            st.success(f" {doc['filename']} - Processed successfully")
            
            # Display processing method
            method = doc.get('method', 'unknown')
            extraction_method = doc.get('extraction_method', 'none')
            st.info(f"📋 Processing Method: {method.upper()}")
            if extraction_method != 'none':
                st.info(f"📊 Table Extraction Method: {extraction_method.upper()}")
            
            # Display extracted tables if any
            if doc.get('has_tables', False):
                st.write(f" Found {doc.get('table_count', 0)} table(s) in {doc['filename']}")
                
                # Convert DataFrame to table format for display
                tables_for_display = []
                for i, df in enumerate(doc['tables']):
                    if not df.empty:
                        table_dict = {
                            'data': df.values.tolist(),
                            'headers': df.columns.tolist(),
                            'type': doc.get('extraction_method', 'unknown'),
                            'has_header': True,
                            'raw_lines': [df.columns.tolist()] + df.values.tolist()
                        }
                        tables_for_display.append(table_dict)
                
                # Display tables using the enhanced display function
                from final_table_ex import display_extracted_tables
                display_extracted_tables(tables_for_display)
            
            with st.expander(f"View text from {doc['filename']}"):
                st.text(doc['text'][:500] + "..." if len(doc['text']) > 500 else doc['text'])
        else:
            st.error(f" {doc['filename']} - {doc['error']}")

def display_comprehensive_assessment(components):
    """Display the comprehensive assessment section"""
    st.header("🟡 Comprehensive Assessment")

    # Loan input sliders
    st.subheader("Loan Application Details")
    loan_amount = st.number_input(
        "Select Loan Amount",
        min_value=10000,
        max_value=10000000,
        value=st.session_state.get('loan_amount', 500000),
        step=10000,
        help="Choose the loan amount you wish to apply for."
    )
    loan_tenure_years = st.slider(
        "Select Loan Tenure (Years)",
        min_value=1,
        max_value=30,
        value=st.session_state.get('loan_tenure_years', 5),
        help="Choose the number of years for the loan."
    )
    interest_rate = st.slider(
        "Select Interest Rate (%)",
        min_value=5.0,
        max_value=20.0,
        value=st.session_state.get('interest_rate', 10.0),
        step=0.1,
        help="Choose the annual interest rate for the loan."
    )
    st.session_state['loan_amount'] = loan_amount
    st.session_state['loan_tenure_years'] = loan_tenure_years
    st.session_state['interest_rate'] = interest_rate

    if st.button(" Run Comprehensive Assessment"):
        with st.spinner("Running comprehensive assessment..."):
            try:
                # Gather all available data
                assessment_data = gather_assessment_data()
                # Add loan details to assessment data
                assessment_data['loan_amount'] = loan_amount
                assessment_data['loan_tenure_years'] = loan_tenure_years
                assessment_data['interest_rate'] = interest_rate
                # Run assessment
                assessment_results = run_comprehensive_assessment(assessment_data)
                # Store results
                st.session_state.assessment_results = assessment_results
                # Display results
                display_assessment_results(assessment_results)
            except Exception as e:
                st.error(f" Assessment failed: {str(e)}")
                logger.error(f"Assessment error: {e}")

def gather_assessment_data():
    """Gather all available data for assessment"""
    data = {
        'basic_info': st.session_state.application_data,
        'bank_analysis': getattr(st.session_state, 'bank_analysis', None),
        'resume_analysis': getattr(st.session_state, 'resume_analysis', None),
        'additional_documents': getattr(st.session_state, 'additional_documents', [])
    }
    return data

def run_comprehensive_assessment(data):
    """Run comprehensive assessment based on available data"""
    # Extract loan details
    loan_amount = data.get('loan_amount', 0)
    loan_tenure_years = data.get('loan_tenure_years', 1)
    interest_rate = data.get('interest_rate', 10.0)
    n_months = loan_tenure_years * 12
    r_monthly = interest_rate / 12 / 100
    # EMI formula
    if r_monthly > 0:
        emi = loan_amount * r_monthly * (1 + r_monthly) ** n_months / ((1 + r_monthly) ** n_months - 1)
    else:
        emi = loan_amount / n_months
    emi = round(emi, 2)

    # Get user/bank data
    bank = data.get('bank_analysis') or {}
    user = data.get('basic_info', {})
    resume = data.get('resume_analysis', {})
    
    # Use bank statement savings if available, else use user input (monthly_income - monthly_expense)
    savings = bank.get('estimated_remaining_balance')
    if savings is None:
        income = user.get('monthly_income', 0)
        expense = user.get('monthly_expenses', 0) # Corrected from monthly_expense to monthly_expenses
        savings = income - expense
    
    # Employment and experience - prioritize resume analysis over form data
    employment_status = user.get('employment_status', 'Unemployed')
    
    # Use resume analysis experience if available, otherwise use form data
    if resume and resume.get('experience_analysis'):
        experience_years = resume['experience_analysis'].get('years_of_experience', 0)
        experience_category = resume['experience_analysis'].get('category', 'Unknown')
        tech_stack = resume.get('tech_stack_analysis', {})
    else:
        experience_years = user.get('experience_years', 0)
        experience_category = 'Unknown'
        tech_stack = {}
    
    # Family size
    family_size = user.get('family_size', 0)

    # Approval conditions
    cond_savings = savings >= emi
    cond_job = employment_status in ['Employed', 'Self-employed'] and experience_years >= 3
    cond_family = family_size < 3
    approved = cond_savings and cond_job and cond_family
    
    reasons = []
    if not cond_savings:
        reasons.append(f"Savings ({savings}) less than EMI ({emi})")
    if not cond_job:
        reasons.append(f"Job status/experience not sufficient (Status: {employment_status}, Years: {experience_years})")
    if not cond_family:
        reasons.append(f"Family size ({family_size}) is not less than 3")
    
    if approved:
        status = "APPROVED"
        base_recommendations = ["Congratulations! You are eligible for the loan."]
    else:
        status = "REJECTED"
        base_recommendations = ["Improve your eligibility:"] + reasons
    
    # Generate personalized recommendations based on experience and tech stack
    personalized_recommendations = generate_personalized_recommendations(
        experience_category, experience_years, tech_stack, approved
    )
    
    # Combine base and personalized recommendations
    all_recommendations = base_recommendations + personalized_recommendations
    
    # Score (simple)
    score = 100 if approved else max(0, 100 - 30 * len(reasons))
    
    return {
        'emi': emi,
        'loan_amount': loan_amount,
        'loan_tenure_years': loan_tenure_years,
        'interest_rate': interest_rate,
        'savings': savings,
        'experience_years': experience_years,
        'experience_category': experience_category,
        'tech_stack': tech_stack,
        'approval_conditions': {
            'savings_vs_emi': cond_savings,
            'job_and_experience': cond_job,
            'family_size': cond_family
        },
        'eligibility_score': score,
        'risk_level': 'Low' if approved else 'High',
        'recommendations': all_recommendations,
        'status': status,
        'reasons': reasons
    }

def generate_personalized_recommendations(experience_category, experience_years, tech_stack, approved):
    """Generate 5 personalized recommendations based on experience and tech stack"""
    recommendations = []
    
    # Recommendation 1: Experience-based career advice
    if experience_category == "Fresher":
        recommendations.append("🎯 **Career Growth**: Focus on building a strong foundation with your current tech stack and seek mentorship opportunities.")
    elif experience_category == "Intermediate":
        recommendations.append("🚀 **Career Growth**: Consider specializing in emerging technologies like AI/ML or cloud architecture to advance your career.")
    else:  # Highly Experienced
        recommendations.append("👑 **Career Growth**: Leverage your extensive experience to mentor junior developers and lead technical initiatives.")
    
    # Recommendation 2: Tech stack optimization
    total_skills = tech_stack.get('total_skills', 0)
    primary_tech = tech_stack.get('primary_technologies', [])
    
    if total_skills < 5:
        recommendations.append("📚 **Skill Development**: Expand your technical skills by learning complementary technologies to increase your market value.")
    elif total_skills < 15:
        recommendations.append("🔧 **Skill Enhancement**: Deepen your expertise in your primary technologies while exploring adjacent skill areas.")
    else:
        recommendations.append("🎯 **Skill Focus**: Consider specializing in high-demand areas like cloud computing or data science to maximize your earning potential.")
    
    # Recommendation 3: Financial planning based on experience
    if experience_category == "Fresher":
        recommendations.append("💰 **Financial Planning**: Start building an emergency fund and consider investing in skill development courses.")
    elif experience_category == "Intermediate":
        recommendations.append("💰 **Financial Planning**: Consider diversifying your income through freelancing or side projects in your tech expertise.")
    else:  # Highly Experienced
        recommendations.append("💰 **Financial Planning**: Explore consulting opportunities or technical leadership roles to maximize your earning potential.")
    
    # Recommendation 4: Market positioning
    if 'python' in primary_tech or 'javascript' in primary_tech:
        recommendations.append("📈 **Market Position**: Your Python/JavaScript skills are in high demand - consider upskilling in AI/ML or full-stack development.")
    elif 'aws' in primary_tech or 'azure' in primary_tech:
        recommendations.append("☁️ **Market Position**: Your cloud expertise is valuable - consider obtaining advanced cloud certifications.")
    else:
        recommendations.append("📈 **Market Position**: Stay updated with industry trends and consider learning in-demand technologies like cloud computing or DevOps.")
    
    # Recommendation 5: Loan-specific advice
    if approved:
        if experience_category == "Fresher":
            recommendations.append("✅ **Loan Management**: Use this loan opportunity to invest in career development and skill-building programs.")
        elif experience_category == "Intermediate":
            recommendations.append("✅ **Loan Management**: Consider using this loan for professional certifications or advanced training programs.")
        else:  # Highly Experienced
            recommendations.append("✅ **Loan Management**: This loan can support your transition to leadership roles or entrepreneurial ventures.")
    else:
        recommendations.append("⚠️ **Loan Readiness**: Focus on building your experience and skills to improve future loan eligibility.")
    
    return recommendations

def display_assessment_results(results):
    """Display assessment results"""
    st.subheader(" Assessment Results")
    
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
        st.metric("Savings Considered", f"{results['savings']}")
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
    
    # Show base recommendations first
    base_recommendations = [rec for rec in results['recommendations'] if not rec.startswith('🎯') and not rec.startswith('📚') and not rec.startswith('💰') and not rec.startswith('📈') and not rec.startswith('✅') and not rec.startswith('⚠️')]
    if base_recommendations:
        st.markdown("**Loan Eligibility:**")
        for rec in base_recommendations:
            st.write(f"• {rec}")
    
    # Show personalized recommendations
    personalized_recommendations = [rec for rec in results['recommendations'] if rec.startswith('🎯') or rec.startswith('📚') or rec.startswith('💰') or rec.startswith('📈') or rec.startswith('✅') or rec.startswith('⚠️')]
    if personalized_recommendations:
        st.markdown("**Personalized Career & Financial Advice:**")
        for rec in personalized_recommendations:
            st.write(f"• {rec}")
    
    # Detailed analysis
    with st.expander("🔍 Detailed Analysis"):
        st.json(results)

def display_comprehensive_results():
    """Display comprehensive results section"""
    st.header(" Results & Recommendations")
    
    if hasattr(st.session_state, 'assessment_results'):
        display_assessment_results(st.session_state.assessment_results)
    else:
        st.info("Please run the comprehensive assessment first.") 