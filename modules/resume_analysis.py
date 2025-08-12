import re
import logging
from typing import Dict, Any, List
import json

logger = logging.getLogger(__name__)

def analyze_experience_from_resume(resume_text: str) -> float:
    """Analyze work experience from resume text"""
    try:
        # Look for experience patterns
        experience_patterns = [
            r'(\d+)\s*(?:years?|yrs?)\s*(?:of\s+)?(?:work\s+)?experience',
            r'experience[:\s]*(\d+)\s*(?:years?|yrs?)',
            r'(\d+)\s*(?:years?|yrs?)\s*in\s*(?:the\s+)?(?:field|industry|sector)',
            r'worked\s+(?:for\s+)?(\d+)\s*(?:years?|yrs?)',
            r'(\d+)\s*(?:years?|yrs?)\s*(?:professional|work)\s*experience',
            r'(\d+)\s*(?:years?|yrs?)\s*(?:in|of)\s*(?:development|programming|coding)',
            r'(\d+)\s*(?:years?|yrs?)\s*(?:software|web|mobile|full.?stack)',
            r'(\d+)\s*(?:years?|yrs?)\s*(?:frontend|backend|devops|data)'
        ]
        
        total_years = 0
        found_experience = False
        
        for pattern in experience_patterns:
            matches = re.findall(pattern, resume_text, re.IGNORECASE)
            for match in matches:
                try:
                    years = int(match)
                    total_years += years
                    found_experience = True
                    logger.info(f"Found experience: {years} years")
                except ValueError:
                    continue
        
        # If no explicit years found, try to extract from job descriptions
        if not found_experience:
            total_years = extract_experience_from_job_descriptions(resume_text)
            if total_years > 0:
                logger.info(f"Extracted experience from job descriptions: {total_years} years")
        
        return float(total_years)
        
    except Exception as e:
        logger.error(f"Error analyzing experience from resume: {e}")
        return 0.0

def categorize_experience_level(years_of_experience: float) -> Dict[str, Any]:
    """Categorize experience level based on years"""
    try:
        if years_of_experience <= 0:
            category = "Fresher"
            description = "0-2 years of experience"
            score = 1
        elif years_of_experience <= 2:
            category = "Fresher"
            description = "0-2 years of experience"
            score = 2
        elif years_of_experience <= 5:
            category = "Intermediate"
            description = "2-5 years of experience"
            score = 5
        else:
            category = "Highly Experienced"
            description = "5+ years of experience"
            score = 10
        
        return {
            'category': category,
            'description': description,
            'years_of_experience': years_of_experience,
            'score': score
        }
        
    except Exception as e:
        logger.error(f"Error categorizing experience level: {e}")
        return {
            'category': "Unknown",
            'description': "Unable to determine experience level",
            'years_of_experience': 0.0,
            'score': 0
        }

def analyze_tech_stack_from_resume(resume_text: str) -> Dict[str, Any]:
    """Analyze tech stack from resume text"""
    try:
        # Comprehensive tech stack categories
        tech_categories = {
            'programming_languages': [
                'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'php', 'ruby', 'go', 'rust',
                'swift', 'kotlin', 'scala', 'r', 'matlab', 'perl', 'bash', 'shell', 'powershell'
            ],
            'frontend_technologies': [
                'html', 'css', 'sass', 'less', 'react', 'angular', 'vue.js', 'vuejs', 'jquery',
                'bootstrap', 'tailwind', 'material-ui', 'redux', 'next.js', 'nuxt.js', 'gatsby'
            ],
            'backend_technologies': [
                'node.js', 'nodejs', 'express.js', 'expressjs', 'django', 'flask', 'fastapi',
                'spring', 'spring boot', 'laravel', 'rails', 'asp.net', 'dotnet', '.net',
                'graphql', 'rest api', 'microservices'
            ],
            'databases': [
                'mysql', 'postgresql', 'mongodb', 'sqlite', 'oracle', 'sql server', 'redis',
                'elasticsearch', 'dynamodb', 'firebase', 'cassandra', 'neo4j'
            ],
            'cloud_platforms': [
                'aws', 'amazon web services', 'azure', 'google cloud', 'gcp', 'heroku',
                'digitalocean', 'linode', 'vultr', 'firebase', 'vercel', 'netlify'
            ],
            'devops_tools': [
                'docker', 'kubernetes', 'jenkins', 'gitlab', 'github actions', 'terraform',
                'ansible', 'chef', 'puppet', 'vagrant', 'nginx', 'apache'
            ],
            'data_science_ai': [
                'machine learning', 'ml', 'artificial intelligence', 'ai', 'deep learning',
                'tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy', 'matplotlib',
                'seaborn', 'jupyter', 'spark', 'hadoop', 'kafka'
            ],
            'mobile_development': [
                'react native', 'flutter', 'xamarin', 'ionic', 'android studio', 'xcode',
                'swift', 'kotlin', 'objective-c'
            ]
        }
        
        found_tech_stack = {category: [] for category in tech_categories}
        total_skills = 0
        
        for category, technologies in tech_categories.items():
            for tech in technologies:
                # Use word boundary to avoid partial matches
                pattern = rf'\b{re.escape(tech)}\b'
                if re.search(pattern, resume_text, re.IGNORECASE):
                    found_tech_stack[category].append(tech)
                    total_skills += 1
        
        # Calculate tech stack score based on variety and depth
        tech_stack_score = min(total_skills * 2, 20)  # Max score of 20
        
        return {
            'tech_stack': found_tech_stack,
            'total_skills': total_skills,
            'tech_stack_score': tech_stack_score,
            'primary_technologies': get_primary_technologies(found_tech_stack)
        }
        
    except Exception as e:
        logger.error(f"Error analyzing tech stack from resume: {e}")
        return {
            'tech_stack': {},
            'total_skills': 0,
            'tech_stack_score': 0,
            'primary_technologies': []
        }

def get_primary_technologies(tech_stack: Dict[str, List[str]]) -> List[str]:
    """Get primary technologies from tech stack"""
    primary_tech = []
    
    # Get top technologies from each category
    for category, technologies in tech_stack.items():
        if technologies:
            # Take up to 3 technologies from each category
            primary_tech.extend(technologies[:3])
    
    # Return unique technologies, limited to top 10
    return list(set(primary_tech))[:10]

def analyze_resume_comprehensive(resume_text: str) -> Dict[str, Any]:
    """Comprehensive resume analysis"""
    try:
        # Analyze experience
        years_of_experience = analyze_experience_from_resume(resume_text)
        experience_category = categorize_experience_level(years_of_experience)
        
        # Analyze tech stack
        tech_stack_analysis = analyze_tech_stack_from_resume(resume_text)
        
        # Calculate overall score
        overall_score = (experience_category['score'] + tech_stack_analysis['tech_stack_score']) / 2
        
        return {
            'experience_analysis': experience_category,
            'tech_stack_analysis': tech_stack_analysis,
            'overall_score': overall_score,
            'summary': generate_resume_summary(experience_category, tech_stack_analysis)
        }
        
    except Exception as e:
        logger.error(f"Error in comprehensive resume analysis: {e}")
        return {
            'experience_analysis': categorize_experience_level(0.0),
            'tech_stack_analysis': analyze_tech_stack_from_resume(""),
            'overall_score': 0,
            'summary': "Unable to analyze resume"
        }

def generate_resume_summary(experience_category: Dict[str, Any], tech_stack_analysis: Dict[str, Any]) -> str:
    """Generate a summary of the resume analysis"""
    try:
        category = experience_category['category']
        years = experience_category['years_of_experience']
        total_skills = tech_stack_analysis['total_skills']
        primary_tech = tech_stack_analysis['primary_technologies']
        
        summary = f"This candidate is a {category.lower()} with {years:.1f} years of experience. "
        summary += f"They have {total_skills} technical skills across various domains. "
        
        if primary_tech:
            summary += f"Primary technologies include: {', '.join(primary_tech[:5])}."
        
        return summary
        
    except Exception as e:
        logger.error(f"Error generating resume summary: {e}")
        return "Unable to generate summary"

def extract_experience_from_job_descriptions(resume_text: str) -> int:
    """Extract experience from job descriptions and dates"""
    try:
        # Look for date ranges in job descriptions
        date_patterns = [
            r'(\d{4})\s*[-–]\s*(\d{4}|\bpresent\b)',
            r'(\d{2}/\d{4})\s*[-–]\s*(\d{2}/\d{4}|\bpresent\b)',
            r'(\w+\s+\d{4})\s*[-–]\s*(\w+\s+\d{4}|\bpresent\b)'
        ]
        
        total_years = 0
        
        for pattern in date_patterns:
            matches = re.findall(pattern, resume_text, re.IGNORECASE)
            for match in matches:
                try:
                    start_date, end_date = match
                    
                    # Parse start year
                    start_year = extract_year_from_date(start_date)
                    
                    # Parse end year
                    if end_date.lower() == 'present':
                        end_year = 2024  # Current year as fallback
                    else:
                        end_year = extract_year_from_date(end_date)
                    
                    if start_year and end_year:
                        years = end_year - start_year
                        if 0 <= years <= 50:  # Reasonable range
                            total_years += years
                            
                except (ValueError, TypeError):
                    continue
        
        return total_years
        
    except Exception as e:
        logger.error(f"Error extracting experience from job descriptions: {e}")
        return 0

def extract_year_from_date(date_str: str) -> int:
    """Extract year from various date formats"""
    try:
        # Remove extra spaces and clean
        date_str = date_str.strip()
        
        # Try to extract 4-digit year
        year_match = re.search(r'(\d{4})', date_str)
        if year_match:
            return int(year_match.group(1))
        
        # Try 2-digit year (assuming 20xx)
        year_match = re.search(r'(\d{2})', date_str)
        if year_match:
            year = int(year_match.group(1))
            if year < 50:  # Assume 20xx
                return 2000 + year
            else:  # Assume 19xx
                return 1900 + year
                
        return None
        
    except Exception as e:
        logger.error(f"Error extracting year from date {date_str}: {e}")
        return None

def analyze_skills_from_resume(resume_text: str) -> Dict[str, Any]:
    """Analyze skills from resume text"""
    try:
        # Common skill categories
        skill_categories = {
            'technical': [
                'python', 'java', 'javascript', 'html', 'css', 'sql', 'react', 'angular',
                'node.js', 'django', 'flask', 'aws', 'azure', 'docker', 'kubernetes',
                'machine learning', 'ai', 'data analysis', 'excel', 'powerpoint'
            ],
            'soft_skills': [
                'leadership', 'communication', 'teamwork', 'problem solving',
                'project management', 'customer service', 'sales', 'marketing'
            ],

        }
        
        found_skills = {category: [] for category in skill_categories}
        
        for category, skills in skill_categories.items():
            for skill in skills:
                if re.search(rf'\b{skill}\b', resume_text, re.IGNORECASE):
                    found_skills[category].append(skill)
        
        return {
            'technical_skills': found_skills['technical'],
            'soft_skills': found_skills['soft_skills'],
        }
        
    except Exception as e:
        logger.error(f"Error analyzing skills from resume: {e}")
        return {
            'technical_skills': [],
            'soft_skills': [],

        }

def analyze_education_from_resume(resume_text: str) -> Dict[str, Any]:
    """Analyze education from resume text"""
    try:
        # Education patterns
        education_patterns = [
            r'(bachelor|master|phd|doctorate|associate|diploma|certificate)',
            r'(university|college|institute|school)',
            r'(degree|graduation|graduated)'
        ]
        
        education_level = 'None'
        has_degree = False
        
        for pattern in education_patterns:
            matches = re.findall(pattern, resume_text, re.IGNORECASE)
            if matches:
                has_degree = True
                # Determine highest level
                for match in matches:
                    match_lower = match.lower()
                    if 'phd' in match_lower or 'doctorate' in match_lower:
                        education_level = 'PhD'
                        break
                    elif 'master' in match_lower:
                        education_level = 'Masters'
                    elif 'bachelor' in match_lower:
                        education_level = 'Bachelors'
                    elif 'associate' in match_lower:
                        education_level = 'Associate'
                    elif 'diploma' in match_lower:
                        education_level = 'Diploma'
                    elif 'certificate' in match_lower:
                        education_level = 'Certificate'
        
        return {
            'has_degree': has_degree,
            'education_level': education_level,
            'education_score': get_education_score(education_level)
        }
        
    except Exception as e:
        logger.error(f"Error analyzing education from resume: {e}")
        return {
            'has_degree': False,
            'education_level': 'None',
            'education_score': 0
        }

def get_education_score(education_level: str) -> int:
    """Get numerical score for education level"""
    education_scores = {
        'PhD': 10,
        'Masters': 8,
        'Bachelors': 6,
        'Associate': 4,
        'Diploma': 3,
        'Certificate': 2,
        'None': 0
    }
    return education_scores.get(education_level, 0) 