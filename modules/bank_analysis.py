import re
import logging
from typing import Dict, Any, List
import json
import os
import pandas as pd
import google.generativeai as genai
from dotenv import load_dotenv

try:
    import groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False

load_dotenv()
logger = logging.getLogger(__name__)



# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

def analyze_bank_statement_with_llm(bank_text: str, monthly_income: float) -> Dict[str, Any]:
    """Analyze bank statement text using LLM to categorize transactions and calculate financial metrics"""
    try:
        # Extract transaction data from bank statement
        transactions = extract_transactions_from_text(bank_text)
        
        if not transactions:
            return {
                'total_income': 0.0,
                'total_expense': 0.0,
                'total_savings': 0.0,
                'estimated_remaining_balance': 0.0,
                'savings_rate': 0.0,
                'transactions': [],
                'error': 'No transactions found in bank statement'
            }
        
        # Use LLM to categorize transactions
        categorized_transactions = categorize_transactions_with_llm(transactions, bank_text)
        
        # Calculate financial metrics
        total_income = sum(t['amount'] for t in categorized_transactions if t['category'] == 'INCOME')
        total_expense = sum(t['amount'] for t in categorized_transactions if t['category'] == 'EXPENSE')
        total_savings = sum(t['amount'] for t in categorized_transactions if t['category'] == 'SAVINGS')
        total_transfers = sum(t['amount'] for t in categorized_transactions if t['category'] == 'TRANSFER')
        
        # Calculate estimated remaining balance
        estimated_remaining_balance = total_income - total_expense - total_savings
        
        # Calculate savings rate
        savings_rate = (total_savings / total_income * 100) if total_income > 0 else 0.0
        
        return {
            'total_income': total_income,
            'total_expense': total_expense,
            'total_savings': total_savings,
            'total_transfers': total_transfers,
            'estimated_remaining_balance': estimated_remaining_balance,
            'savings_rate': savings_rate,
            'transactions': categorized_transactions,
            'error': None
        }
        
    except Exception as e:
        logger.error(f"Error analyzing bank statement with LLM: {e}")
        return {
            'total_income': 0.0,
            'total_expense': 0.0,
            'total_savings': 0.0,
            'estimated_remaining_balance': 0.0,
            'savings_rate': 0.0,
            'transactions': [],
            'error': f'Analysis failed: {str(e)}'
        }

def extract_transactions_from_text(bank_text: str) -> List[Dict[str, Any]]:
    """Extract transaction data from bank statement text"""
    transactions = []
    
    # Common patterns for bank statement transactions
    patterns = [
        r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\s+([^0-9]+?)\s+([+-]?[\d,]+\.?\d*)',
        r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\s+([^0-9]+?)\s+([+-]?[\d,]+\.?\d*)\s+([+-]?[\d,]+\.?\d*)',
        r'([^0-9]+?)\s+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\s+([+-]?[\d,]+\.?\d*)',
        r'([^0-9]+?)\s+([+-]?[\d,]+\.?\d*)\s+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})'
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, bank_text, re.IGNORECASE)
        for match in matches:
            try:
                if len(match) == 3:
                    date, description, amount = match
                elif len(match) == 4:
                    date, description, amount, balance = match
                else:
                    continue
                
                # Clean and parse amount
                amount_str = amount.replace(',', '').replace('+', '')
                if amount_str.replace('.', '').replace('-', '').isdigit():
                    amount_float = float(amount_str)
                    
                    # Clean description
                    description = description.strip()
                    
                    transactions.append({
                        'date': date.strip(),
                        'description': description,
                        'amount': amount_float,
                        'category': None
                    })
            except (ValueError, IndexError) as e:
                logger.warning(f"Failed to parse transaction: {match}, error: {e}")
                continue
    
    return transactions

def categorize_transactions_with_llm(transactions: List[Dict[str, Any]], bank_text: str) -> List[Dict[str, Any]]:
    """Categorize transactions using LLM"""
    if not transactions:
        return []
    
    # Prepare transaction data for LLM
    transaction_text = "\n".join([
        f"Date: {t['date']}, Description: {t['description']}, Amount: {t['amount']}"
        for t in transactions
    ])
    
    

    prompt = f"""
    You are a financial statement analyst. Your task is to analyze and categorize each bank transaction using the following rules and definitions.

    ### CATEGORIES AND RULES:

    1. **INCOME**
    - Includes: salary credits, regular incoming transfers of the same amount, government credits, refunds, or any consistent monthly credit.
    - Pattern: repeated credit entries with the same amount or known salary descriptors (e.g., SALARY, NEFT from employer).

    2. **EXPENSE**
    - Includes: UPI transfers (e.g., to individuals or merchants), online/offline shopping, food/restaurants, EMIs, loan payments, and miscellaneous debits.
    - Clues: keywords like "UPI", "Swiggy", "Zomato", "Amazon", "Flipkart", "EMI", "loan", "IRCTC", "debit", etc.

    3. **SAVINGS**
    - Includes: transfers to investment accounts like Zerodha, mutual funds, fixed deposits (FD), recurring deposits (RD), or savings instruments.
    - Clues: "Zerodha", "FD", "SBI MF", "HDFC Mutual", "Recurring", "Investment", "RD", etc.

    4. **TRANSFER**
    - Includes: money moved between the user’s own accounts (e.g., savings to current or vice versa), wallets, or inter-bank accounts.
    - Clues: "transfer to own account", "to wallet", "from savings", or internal account references.

    ---
     If you are not able to categorize a given transaction ,then categorise it as income if it is in the credit column and expense if it is in the debit column.
    Do not leave any transaction uncategorised.
   
    ### CONTEXT:

    Bank Statement Excerpt:
    {bank_text[:500]}...

    ---

    ### TRANSACTIONS TO CATEGORIZE:

    {transaction_text}

    ---

    ### INSTRUCTIONS:

    Analyze each transaction and assign it a category from one of: **INCOME**, **EXPENSE**, **SAVINGS**, or **TRANSFER** based on the above rules. Return the output strictly in the following JSON format:

    ```json
    [
    {{
        "date": "YYYY-MM-DD",
        "description": "transaction description here",
        "amount": float,
        "category": "INCOME | EXPENSE | SAVINGS | TRANSFER"
    }},
    ...
    ]
    """
        
    try:
        categorized = call_llm_for_categorization(prompt)
        return categorized
    except Exception as e:
        logger.error(f"LLM categorization failed: {e}")
        # Fallback to simple categorization
        return [categorize_transaction_fallback(t) for t in transactions]

def call_llm_for_categorization(prompt: str) -> List[Dict[str, Any]]:
    """Call LLM for transaction categorization using Google Generative AI"""
    try:
        api_key = os.getenv('GROQ_API_KEY')
        if not api_key:
            logger.warning("GROQ_API_KEY not found, falling back to Gemini")
            # return extract_table_with_gemini(text, source_name)
        
        client = groq.Groq(api_key=api_key)
        # api_key = os.getenv('GOOGLE_API_KEY')
        # if not api_key:
        #     logger.error("GOOGLE_API_KEY not found in environment variables")
        #     raise ValueError("API key not configured")
        
        # Configure Google Generative AI
        # genai.configure(api_key=api_key)
        
        # Create model instance
        # model = genai.GenerativeModel('gemini-1.5-flash')
        
        # # Create chat session
        # chat = model.start_chat(history=[])


        response = client.chat.completions.create(
                    model="llama3-8b-8192",
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.1,
                    max_tokens=4000
                )
        
        # Send the prompt
        # response = chat.send_message(prompt)
        llm_response = response.text.strip()
        
        # Try to extract JSON from the response
        try:
            # Look for JSON array in the response
            start_idx = llm_response.find('[')
            end_idx = llm_response.rfind(']') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = llm_response[start_idx:end_idx]
                categorized = json.loads(json_str)
                
                # Validate the structure
                if isinstance(categorized, list):
                    return categorized
                else:
                    logger.warning("LLM response is not a list, using fallback")
                    return []
            else:
                logger.warning("No JSON array found in LLM response, using fallback")
                return []
                
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            logger.debug(f"LLM response: {llm_response}")
            return []
            
    except Exception as e:
        logger.error(f"LLM API call failed: {e}")
        raise

def categorize_transaction_fallback(transaction: Dict[str, Any]) -> Dict[str, Any]:
    """Simple fallback categorization based on keywords"""
    description = transaction['description'].lower()
    amount = transaction['amount']
    
    # Income keywords
    income_keywords = ['salary', 'deposit', 'refund', 'credit', 'payment received']
    if any(keyword in description for keyword in income_keywords):
        transaction['category'] = 'INCOME'
    # Savings keywords
    elif 'savings' in description or 'investment' in description:
        transaction['category'] = 'SAVINGS'
    # Transfer keywords
    elif 'transfer' in description or 'ach' in description:
        transaction['category'] = 'TRANSFER'
    # Default to expense
    else:
        transaction['category'] = 'EXPENSE'
    
    return transaction

def analyze_savings_from_bank_statement(bank_text: str, monthly_income: float) -> float:
    """Analyze savings rate from bank statement"""
    try:
        analysis = analyze_bank_statement_with_llm(bank_text, monthly_income)
        return analysis.get('savings_rate', 0.0)
    except Exception as e:
        logger.error(f"Error analyzing savings: {e}")
        return 0.0

def analyze_bank_statement_from_dataframe(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Simple bank statement analysis using dataframe.
    Calculates total income from deposits and total expense from withdrawals.
    
    Args:
        df: DataFrame with columns ['Date', 'Value Date', 'Description', 'Withdrawals', 'Deposits', 'Balance']
    
    Returns:
        Dict containing financial analysis results
    """
    try:
        if df.empty:
            logger.warning("Empty dataframe provided for analysis")
            return {
                'total_income': 0.0,
                'total_expense': 0.0,
                'estimated_remaining_balance': 0.0,
                'error': 'Empty dataframe provided',
                'method': 'dataframe_direct'
            }
        
        # Validate required columns
        required_columns = ['Withdrawals', 'Deposits']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            logger.error(f"Missing required columns: {missing_columns}")
            return {
                'total_income': 0.0,
                'total_expense': 0.0,
                'estimated_remaining_balance': 0.0,
                'error': f'Missing required columns: {missing_columns}',
                'method': 'dataframe_direct'
            }
        
        # Clean and convert amount columns
        def clean_amount(amount):
            """Clean amount string and convert to float"""
            if pd.isna(amount) or amount == '' or str(amount).strip() == '':
                return 0.0
            
            # Remove commas and convert to string
            amount_str = str(amount).replace(',', '').strip()
            
            # Remove currency symbols and other non-numeric characters except decimal point and minus
            amount_str = re.sub(r'[^\d.-]', '', amount_str)
            
            try:
                return float(amount_str) if amount_str else 0.0
            except ValueError:
                logger.warning(f"Could not convert amount: {amount}")
                return 0.0
        
        # Calculate totals directly from dataframe
        df['Withdrawals_Clean'] = df['Withdrawals'].apply(clean_amount)
        df['Deposits_Clean'] = df['Deposits'].apply(clean_amount)
        
        # Simple calculation: income = sum of deposits, expense = sum of withdrawals
        total_income = df['Deposits_Clean'].sum()
        total_expense = abs(df['Withdrawals_Clean'].sum())  # Use absolute value for withdrawals
        
        # Calculate estimated remaining balance
        estimated_remaining_balance = total_income - total_expense
        
        logger.info(f"Direct dataframe analysis - Income: {total_income}, Expense: {total_expense}")
        
        return {
            'total_income': total_income,
            'total_expense': total_expense,
            'estimated_remaining_balance': estimated_remaining_balance,
            'error': None,
            'method': 'dataframe_direct',
            'transaction_count': len(df)
        }
        
    except Exception as e:
        logger.error(f"Error analyzing bank statement from dataframe: {e}")
        return {
            'total_income': 0.0,
            'total_expense': 0.0,
            'estimated_remaining_balance': 0.0,
            'error': f'Dataframe analysis failed: {str(e)}',
            'method': 'dataframe_direct'
        }

def analyze_bank_statement_hybrid(bank_text: str, df: pd.DataFrame, monthly_income: float) -> Dict[str, Any]:
    """
    Hybrid analysis that combines LLM categorization with dataframe fallback.
    Uses LLM for categorization but falls back to dataframe totals if LLM misses transactions.
    
    Args:
        bank_text: Raw bank statement text
        df: Extracted dataframe with transaction data
        monthly_income: Monthly income for calculations
    
    Returns:
        Dict containing comprehensive financial analysis
    """
    try:
        # First, try LLM analysis
        llm_analysis = analyze_bank_statement_with_llm(bank_text, monthly_income)
        
        # Then, get dataframe analysis as fallback
        df_analysis = analyze_bank_statement_from_dataframe(df)
        
        # Compare transaction counts
        llm_transaction_count = len(llm_analysis.get('transactions', []))
        df_transaction_count = df_analysis.get('transaction_count', 0)
        
        logger.info(f"LLM found {llm_transaction_count} transactions, DataFrame has {df_transaction_count} transactions")
        
        # If LLM missed significant transactions, use hybrid approach
        if df_transaction_count > llm_transaction_count * 1.5:  # LLM missed more than 50% of transactions
            logger.warning("LLM missed significant transactions, using hybrid approach")
            
            # Use dataframe totals but keep LLM categorization where available
            hybrid_result = {
                'total_income': df_analysis['total_income'],
                'total_expense': df_analysis['total_expense'],
                'total_savings': df_analysis['total_savings'],
                'total_transfers': df_analysis['total_transfers'],
                'estimated_remaining_balance': df_analysis['estimated_remaining_balance'],
                'savings_rate': df_analysis['savings_rate'],
                'transactions': llm_analysis.get('transactions', []) + df_analysis.get('transactions', []),
                'error': None,
                'method': 'hybrid',
                'llm_transactions': llm_transaction_count,
                'df_transactions': df_transaction_count,
                'note': 'Used dataframe totals due to LLM missing transactions'
            }
            
            return hybrid_result
        else:
            # LLM analysis is sufficient
            llm_analysis['method'] = 'llm_only'
            return llm_analysis
            
    except Exception as e:
        logger.error(f"Error in hybrid analysis: {e}")
        # Fallback to dataframe analysis
        return analyze_bank_statement_from_dataframe(df)

def test_dataframe_analysis():
    """
    Test function to demonstrate simple dataframe analysis.
    This can be used to test the new functionality.
    """
    # Create a sample dataframe for testing based on the image data
    sample_data = {
        'Date': ['15-04-2025', '04-04-2025', '03-04-2025', '29-03-2025', '14-03-2025', '01-03-2025', '26-02-2025'],
        'Value Date': ['', '', '', '', '', '', ''],
        'Description': [
            'NEFT- CR HSBCN52025041535628293- STATUSNEO TECHNOLOGY CONSULTING PRI-/ACC/NEF',
            'MMT/IMPS/509422059164/Rent DR april/Sakshi Par/KKBK0000811',
            'CAM/00202SRY/CASH DEP- CR Other/03-04-25/1623',
            '195601001538:Int.Pd:31-12-2024 CR to 28-03-2025',
            'NEFT- CR HSBCN52025031428053654-STATUSNEO TECHNOLOGY CONSULTING PRI-/ACC/NEF',
            'UPI/sakshivanita@ok/UPI/Kotak Mahindra /506083122746/AXI1978ae67ec494187a2b4f61ed7',
            'MMT/IMPS/505718397049/Sakshi Par/KKBK0000811'
        ],
        'Withdrawals': ['', '-10000.00', '', '', '', '', '-10000.00'],
        'Deposits': ['13500.00', '', '15000.00', '265.00', '7714.00', '10000.00', ''],
        'Balance': ['', '', '', '', '', '', '']
    }
    
    df = pd.DataFrame(sample_data)
    
    # Test the simple dataframe analysis
    result = analyze_bank_statement_simple(df)
    
    print("=== Simple Dataframe Analysis Test ===")
    print(f"Total Income (from Deposits): ₹{result['total_income']:,.2f}")
    print(f"Total Expense (from Withdrawals): ₹{result['total_expense']:,.2f}")
    print(f"Net Balance: ₹{result['estimated_remaining_balance']:,.2f}")
    print(f"Transaction Count: {result['transaction_count']}")
    print(f"Method Used: {result['method']}")
    
    # Show breakdown
    print("\n=== Breakdown ===")
    deposits = df['Deposits'].apply(lambda x: float(str(x).replace(',', '')) if str(x).strip() and str(x) != '' else 0)
    withdrawals = df['Withdrawals'].apply(lambda x: abs(float(str(x).replace(',', ''))) if str(x).strip() and str(x) != '' else 0)
    
    print(f"Deposits found: {deposits.sum():,.2f}")
    print(f"Withdrawals found: {withdrawals.sum():,.2f}")
    
    return result

def analyze_bank_statement_simple(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Simple bank statement analysis using only dataframe.
    No LLM involved - just calculates totals from deposits and withdrawals columns.
    
    Args:
        df: DataFrame with columns ['Date', 'Value Date', 'Description', 'Withdrawals', 'Deposits', 'Balance']
    
    Returns:
        Dict containing financial analysis results
    """
    return analyze_bank_statement_from_dataframe(df) 

def analyze_date_bank_statement_with_gemini(extracted_text: str, api_key: str = None) -> dict:
    """
    Uses Gemini LLM to analyze a bank statement and extract:
    - Number of days covered
    - Average saving per day
    - Average withdrawal per day
    - Average deposit per day

    Returns a dictionary with the results.
    """
    if api_key is None:
        api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("Gemini API key not provided or set in environment variable GOOGLE_API_KEY.")

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-1.5-flash")

    prompt = f"""
You are a financial assistant. Given the following bank statement data, answer the following:

1. Over how many days was this bank statement calculated? (Return only the number of days as an integer.)
2. What is the average saving per day?
3. What is the average withdrawal per day?
4. What is the average deposit per day?

Bank statement data:
{extracted_text}

Return your answer in the following JSON format:
{{
  "number_of_days": <integer>,
  "average_saving": <float>,
  "average_withdrawal": <float>,
  "average_deposit": <float>
}}
"""

    response = model.generate_content(prompt)
    # Try to extract the JSON from the response
    import re, json
    match = re.search(r'\{.*\}', response.text, re.DOTALL)
    if match:
        try:
            result = json.loads(match.group(0))
            return result
        except Exception as e:
            return {"error": f"Failed to parse JSON: {e}", "raw_response": response.text}
    else:
        return {"error": "No JSON found in response", "raw_response": response.text}
    
    
def analyze_date_bank_statement_for_income(extracted_text: str, api_key: str = None) -> dict:
    """
    Uses Gemini LLM to analyze a bank statement and extract:
    - Number of days covered
    - Average income per month (calculated from: (ending balance - starting balance) + total withdrawals)

    Returns a dictionary with the results.
    """
    import os, re, json
    import google.generativeai as genai

    if api_key is None:
        api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("Gemini API key not provided or set in environment variable GOOGLE_API_KEY.")

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-1.5-flash")

    prompt = f"""
    You are a financial assistant. Given the following bank statement data, perform the following:

    1. Determine the number of days covered in this bank statement.
    2. Calculate the total income using:
       (Ending Balance - Starting Balance) + Total Withdrawals
    3. Convert the total income into an **average monthly income**:
       average_monthly_income = total_income / (number_of_days / 30)

Bank statement data:
{extracted_text}

Return your answer in JSON format as:
{{
  "number_of_days": <integer>,
  "average_monthly_income": <float>
}}
"""

    response = model.generate_content(prompt)

    match = re.search(r'\{.*\}', response.text, re.DOTALL)
    if match:
        try:
            result = json.loads(match.group(0))
            return result
        except Exception as e:
            return {"error": f"Failed to parse JSON: {e}", "raw_response": response.text}
    else:
        return {"error": "No JSON found in response", "raw_response": response.text}

# def analyze_date_bank_statement_for_income(extracted_text: str, api_key: str = None) -> dict:
#     """
#     Uses Gemini LLM to analyze a bank statement and extract:
#     - Number of days covered
#     - Average income per day (calculated as: (ending balance - starting balance) + total withdrawals) / number of days

#     Returns a dictionary with the results.
#     """
#     import os, re, json
#     import google.generativeai as genai

#     if api_key is None:
#         api_key = os.getenv("GOOGLE_API_KEY")
#     if not api_key:
#         raise ValueError("Gemini API key not provided or set in environment variable GOOGLE_API_KEY.")

#     genai.configure(api_key=api_key)
#     model = genai.GenerativeModel("gemini-1.5-flash")

#     prompt = f"""
#     You are a financial assistant. Given the following bank statement data, perform the following:

#     1. Determine the number of days covered in this bank statement.
#     2. Calculate the average income per day using the formula:
#     (Ending Balance - Starting Balance) + Total Withdrawals
#     Then divide the result by the number of days.

# Bank statement data:
# {extracted_text}

# Return your answer in JSON format as:
# {{
#   "number_of_days": <integer>,
#   "average_income": <float>
# }}
# """

#     response = model.generate_content(prompt)

#     # Try to extract the JSON from the response
#     match = re.search(r'\{.*\}', response.text, re.DOTALL)
#     if match:
#         try:
#             result = json.loads(match.group(0))
#             return result
#         except Exception as e:
#             return {"error": f"Failed to parse JSON: {e}", "raw_response": response.text}
#     else:
#         return {"error": "No JSON found in response", "raw_response": response.text}
