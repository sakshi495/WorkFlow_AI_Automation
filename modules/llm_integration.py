import logging
import json
from typing import Dict, Any, List
import os
import google.generativeai as genai
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

class LLMProcessor:
    """Class to handle LLM processing operations"""
    
    def __init__(self):
        self.api_key = os.getenv('GOOGLE_API_KEY')
        if not self.api_key:
            logger.warning("GOOGLE_API_KEY not found in environment variables")
    
    def call_llm_api(self, prompt: str, model: str = "gemini-1.5-flash") -> str:
        """Call LLM API with given prompt using Google Generative AI"""
        try:
            if not self.api_key:
                logger.error("GOOGLE_API_KEY not found in environment variables")
                raise ValueError("API key not configured")
            
            # Configure Google Generative AI
            genai.configure(api_key=self.api_key)
            
            # Create model instance
            model_instance = genai.GenerativeModel(model)
            
            # Create chat session
            chat = model_instance.start_chat(history=[])
            
            # Send the prompt
            response = chat.send_message(prompt)
            return response.text.strip()
            
        except Exception as e:
            logger.error(f"LLM API call failed: {e}")
            raise
    
    def categorize_transactions(self, transactions: List[Dict[str, Any]], bank_text: str) -> List[Dict[str, Any]]:
        """Categorize transactions using LLM"""
        if not transactions:
            return []
        
        # Prepare transaction data for LLM
        transaction_text = "\n".join([
            f"Date: {t['date']}, Description: {t['description']}, Amount: {t['amount']}"
            for t in transactions
        ])
        
        prompt = f"""
        Analyze the following bank transactions and categorize each one as either:
        - INCOME (salary, refunds, deposits)
        - EXPENSE (purchases, bills, fees)
        - SAVINGS (savings deposits, investments)
        - TRANSFER (transfers between accounts)
        
        Bank statement context: {bank_text[:500]}...
        
        Transactions to categorize:
        {transaction_text}
        
        Return only a JSON array with objects containing: date, description, amount, category
        """
        
        try:
            response = self.call_llm_api(prompt)
            # Parse JSON response
            categorized = json.loads(response)
            return categorized
        except Exception as e:
            logger.error(f"LLM categorization failed: {e}")
            # Return original transactions with fallback categorization
            return self.fallback_categorization(transactions)
    
    def fallback_categorization(self, transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Simple fallback categorization based on keywords"""
        categorized = []
        
        for transaction in transactions:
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
            
            categorized.append(transaction)
        
        return categorized
    
    def analyze_resume_with_llm(self, resume_text: str) -> Dict[str, Any]:
        """Analyze resume using LLM"""
        prompt = f"""
        Analyze the following resume and extract:
        1. Years of work experience
        2. Technical skills
        3. Soft skills
        4. Education level
        5. Languages known
        
        Resume text:
        {resume_text[:2000]}...
        
        Return a JSON object with the following structure:
        {{
            "experience_years": <number>,
            "technical_skills": ["skill1", "skill2", ...],
            "soft_skills": ["skill1", "skill2", ...],
            "education_level": "<level>",
            "languages": ["lang1", "lang2", ...]
        }}
        """
        
        try:
            response = self.call_llm_api(prompt)
            analysis = json.loads(response)
            return analysis
        except Exception as e:
            logger.error(f"LLM resume analysis failed: {e}")
            return self.fallback_resume_analysis(resume_text)
    
    def fallback_resume_analysis(self, resume_text: str) -> Dict[str, Any]:
        """Fallback resume analysis using regex patterns"""
        # This would use the regex-based analysis from resume_analysis.py
        # For now, return a simple structure
        return {
            "experience_years": 0,
            "technical_skills": [],
            "soft_skills": [],
            "education_level": "None",
            "languages": []
        }
    
    def generate_assessment_recommendations(self, assessment_data: Dict[str, Any]) -> List[str]:
        """Generate recommendations using LLM"""
        prompt = f"""
        Based on the following assessment data, provide 3-5 specific recommendations:
        
        Basic Information: {assessment_data.get('basic_info', {})}
        Bank Analysis: {assessment_data.get('bank_analysis', {})}
        Resume Analysis: {assessment_data.get('resume_analysis', {})}
        
        Provide actionable recommendations for improving eligibility for social support.
        """
        
        try:
            response = self.call_llm_api(prompt)
            # Parse recommendations from response
            recommendations = [rec.strip() for rec in response.split('\n') if rec.strip()]
            return recommendations[:5]  # Limit to 5 recommendations
        except Exception as e:
            logger.error(f"LLM recommendation generation failed: {e}")
            return ["Consider increasing savings", "Improve credit score", "Update resume"]
    
    def calculate_eligibility_score(self, assessment_data: Dict[str, Any]) -> float:
        """Calculate eligibility score using LLM"""
        prompt = f"""
        Calculate an eligibility score (0-100) for social support based on:
        
        Basic Information: {assessment_data.get('basic_info', {})}
        Bank Analysis: {assessment_data.get('bank_analysis', {})}
        Resume Analysis: {assessment_data.get('resume_analysis', {})}
        
        Consider factors like:
        - Income level vs expenses
        - Savings rate
        - Employment status
        - Family size
        - Experience and skills
        
        Return only a number between 0 and 100.
        """
        
        try:
            response = self.call_llm_api(prompt)
            score = float(response.strip())
            return max(0, min(100, score))  # Ensure score is between 0-100
        except Exception as e:
            logger.error(f"LLM score calculation failed: {e}")
            return 50.0  # Default score 