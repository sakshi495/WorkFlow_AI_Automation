import logging
import os
from pathlib import Path
from typing import Dict, Any, List
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def setup_environment():
    """Setup environment variables and configurations"""
    # Check required environment variables
    required_vars = ['TOGETHER_API_KEY']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        logger.warning(f"Missing environment variables: {missing_vars}")
    
    return len(missing_vars) == 0

def create_directories():
    """Create necessary directories"""
    directories = [
        "extracted_text",
        "uploads",
        "temp"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        logger.info(f"Created directory: {directory}")

def validate_file_upload(file, allowed_types: List[str]) -> Dict[str, Any]:
    """Validate uploaded file"""
    if file is None:
        return {'valid': False, 'error': 'No file uploaded'}
    
    # Check file type
    file_extension = Path(file.name).suffix.lower()
    if file_extension not in allowed_types:
        return {
            'valid': False, 
            'error': f'File type {file_extension} not allowed. Allowed types: {allowed_types}'
        }
    
    # Check file size (max 10MB)
    max_size = 10 * 1024 * 1024  # 10MB
    if file.size > max_size:
        return {
            'valid': False,
            'error': f'File too large. Maximum size: 10MB'
        }
    
    return {'valid': True, 'error': None}

def save_uploaded_file(uploaded_file, directory: str = "uploads") -> str:
    """Save uploaded file to directory"""
    try:
        # Create directory if it doesn't exist
        Path(directory).mkdir(exist_ok=True)
        
        # Save file
        file_path = Path(directory) / uploaded_file.name
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        logger.info(f"File saved: {file_path}")
        return str(file_path)
        
    except Exception as e:
        logger.error(f"Error saving file: {e}")
        raise

def cleanup_temp_files(directory: str = "temp", max_age_hours: int = 24):
    """Clean up temporary files older than specified hours"""
    try:
        import time
        from datetime import datetime, timedelta
        
        temp_dir = Path(directory)
        if not temp_dir.exists():
            return
        
        cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
        
        for file_path in temp_dir.iterdir():
            if file_path.is_file():
                file_time = datetime.fromtimestamp(file_path.stat().st_mtime)
                if file_time < cutoff_time:
                    file_path.unlink()
                    logger.info(f"Cleaned up old file: {file_path}")
                    
    except Exception as e:
        logger.error(f"Error cleaning up temp files: {e}")

def format_currency(amount: float, currency: str = "USD") -> str:
    """Format amount as currency"""
    return f"{currency} {amount:,.2f}"

def format_percentage(value: float) -> str:
    """Format value as percentage"""
    return f"{value:.1f}%"

def calculate_savings_rate(income: float, savings: float) -> float:
    """Calculate savings rate percentage"""
    if income <= 0:
        return 0.0
    return (savings / income) * 100

def calculate_debt_to_income_ratio(monthly_debt: float, monthly_income: float) -> float:
    """Calculate debt-to-income ratio"""
    if monthly_income <= 0:
        return 0.0
    return (monthly_debt / monthly_income) * 100

def get_risk_level(score: float) -> str:
    """Get risk level based on score"""
    if score >= 80:
        return "Low"
    elif score >= 60:
        return "Medium"
    elif score >= 40:
        return "High"
    else:
        return "Very High"

def get_eligibility_status(score: float) -> str:
    """Get eligibility status based on score"""
    if score >= 75:
        return "Eligible"
    elif score >= 50:
        return "Under Review"
    else:
        return "Not Eligible"

def validate_application_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate application data"""
    errors = []
    warnings = []
    
    # Required fields
    required_fields = ['name', 'age', 'family_size', 'employment_status', 'monthly_income']
    for field in required_fields:
        if not data.get(field):
            errors.append(f"Missing required field: {field}")
    
    # Validation rules
    if data.get('age', 0) < 18:
        errors.append("Age must be 18 or older")
    
    if data.get('family_size', 0) < 1:
        errors.append("Family size must be at least 1")
    
    if data.get('monthly_income', 0) < 0:
        errors.append("Monthly income cannot be negative")
    
    # Warnings
    if data.get('monthly_income', 0) < 2000:
        warnings.append("Low monthly income may affect eligibility")
    
    if data.get('family_size', 0) > 8:
        warnings.append("Large family size may require additional documentation")
    
    return {
        'valid': len(errors) == 0,
        'errors': errors,
        'warnings': warnings
    }

def get_config():
    """Get application configuration"""
    return {
        'max_file_size': 10 * 1024 * 1024,  # 10MB
        'allowed_file_types': ['.pdf', '.png', '.jpg', '.jpeg'],
        'temp_file_age_hours': 24,
        'min_eligibility_score': 50,
        'max_family_size': 20,
        'min_age': 18,
        'max_age': 100
    } 