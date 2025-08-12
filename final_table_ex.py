import re
import json
import time
import logging
import pandas as pd
from groq import Groq
from dotenv import load_dotenv
load_dotenv()
import os 

logger = logging.getLogger(__name__)

HEADERS = ['Date', 'Description', 'Withdrawals', 'Deposits', 'Balance']
client = Groq(api_key=os.getenv("GROQ_API_KEY"))  # replace with env var in production

# -------------------- Helper Functions -------------------- #
def chunk_text_for_llm(text: str, max_chars=8000):
    """Yield chunks small enough for LLM processing to avoid token/TPM limits."""
    for i in range(0, len(text), max_chars):
        yield text[i:i+max_chars]

def _clean_extracted_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure DataFrame has proper columns and cleans null/empty values."""
    for col in HEADERS:
        if col not in df.columns:
            df[col] = ""
    df = df[HEADERS]
    df = df.fillna("")
    return df

def _safe_json_loads(raw: str):
    """Clean and load JSON safely from LLM output."""
    cleaned = re.sub(r'[\x00-\x1F\x7F]', ' ', raw)  # remove control chars
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        logger.error(f"JSON parsing failed after cleaning: {e}")
        return []

# -------------------- Extraction Methods -------------------- #
def extract_table_with_regex(text: str) -> pd.DataFrame:
    """Example regex-based extraction (can be replaced with actual logic)."""
    # Basic example pattern — customize for your bank formats
    pattern = re.compile(r'(\d{2}/\d{2}/\d{4})\s+(.*?)\s+([\d,]+\.\d{2})?\s+([\d,]+\.\d{2})?\s+([\d,]+\.\d{2})')
    matches = pattern.findall(text)
    if matches:
        df = pd.DataFrame(matches, columns=HEADERS)
        return _clean_extracted_dataframe(df)
    return pd.DataFrame(columns=HEADERS)

def extract_table_with_groq(text: str, source_file: str) -> pd.DataFrame:
    """
    Extract bank statement table from text using Groq's LLM.
    Cleans and formats the DataFrame before returning.
    """
    try:
        prompt = f"""
        You are an expert at parsing bank statements.

        Output rules:
        - Return ONLY a valid JSON array of objects with exactly these keys: {HEADERS}
        - Escape all quotes and special characters properly.
        - Do not include explanations or extra text.
        - Do not add trailing commas.

        Bank statement text:
        {text}
        """

        response = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=3000
        )

        raw_json = response.choices[0].message.content.strip()
        match = re.search(r'\[.*\]', raw_json, re.DOTALL)
        if match:
            data = _safe_json_loads(match.group())
            df = pd.DataFrame(data, columns=HEADERS)
            return _clean_extracted_dataframe(df)
        else:
            logger.warning("No JSON array found in Groq output.")
            return pd.DataFrame(columns=HEADERS)

    except Exception as e:
        logger.error(f"Error extracting table with Groq: {e}")
        return pd.DataFrame(columns=HEADERS)

def extract_table_with_groq_safe(text: str, source_file: str) -> pd.DataFrame:
    """
    Chunk text to avoid token/TPM limits and merge partial DataFrames.
    Adds small delay to prevent hitting rate limits.
    """
    df = pd.DataFrame(columns=HEADERS)
    for chunk in chunk_text_for_llm(text, max_chars=8000):
        partial_df = extract_table_with_groq(chunk, source_file)
        if not partial_df.empty and not partial_df.dropna(how='all').empty:
            df = pd.concat([df, partial_df], ignore_index=True)
        else:
            print("Skipping empty or all-NA DataFrame")
        time.sleep(1.2)  # delay to avoid 429 errors
    return _clean_extracted_dataframe(df) if not df.empty else df

def extract_table_with_gemini(text: str) -> pd.DataFrame:
    """Stub for Gemini-based extraction."""
    # Add your Gemini API call here
    return pd.DataFrame(columns=HEADERS)


