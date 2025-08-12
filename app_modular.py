import streamlit as st
import logging
from typing import Dict, Any

# Import modules
from modules.utils import setup_environment, create_directories, cleanup_temp_files
from modules.ui_components import (
    display_basic_information_section,
    display_bank_analysis_section,
    display_resume_analysis_section,
    display_additional_documents_section,
    display_comprehensive_assessment,
    display_comprehensive_results
)

from modules.llm_integration import LLMProcessor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def initialize_components() -> Dict[str, Any]:
    """Initialize application components"""
    components = {}
    
    # Initialize LLM processor
    try:
        components['llm_processor'] = LLMProcessor()
        logger.info(" LLMProcessor initialized")
    except Exception as e:
        logger.warning(f" LLMProcessor initialization failed: {e}")
    
    return components

def display_navigation_buttons():
    """Display navigation buttons at the bottom of the page"""
    st.markdown("---")
    st.subheader("Navigation")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Show current section with different styling
        if st.session_state.current_section == "basic_info":
            st.success(" Basic Information (Current)")
        else:
            if st.button(" Basic Information"):
                st.session_state.current_section = "basic_info"
                st.rerun()
        
        if st.session_state.current_section == "bank_analysis":
            st.success(" Bank Statement Analysis (Current)")
        else:
            if st.button(" Bank Statement Analysis"):
                st.session_state.current_section = "bank_analysis"
                st.rerun()
    
    with col2:
        if st.session_state.current_section == "resume_analysis":
            st.success(" Resume Analysis (Current)")
        else:
            if st.button(" Resume Analysis"):
                st.session_state.current_section = "resume_analysis"
                st.rerun()
        
        if st.session_state.current_section == "additional_docs":
            st.success(" Additional Documents (Current)")
        else:
            if st.button(" Additional Documents"):
                st.session_state.current_section = "additional_docs"
                st.rerun()
    
    with col3:
        if st.session_state.current_section == "comprehensive_assessment":
            st.success(" Comprehensive Assessment (Current)")
        else:
            if st.button(" Comprehensive Assessment"):
                st.session_state.current_section = "comprehensive_assessment"
                st.rerun()
        
        if st.session_state.current_section == "results":
            st.success(" Results & Recommendations (Current)")
        else:
            if st.button(" Results & Recommendations"):
                st.session_state.current_section = "results"
                st.rerun()

def main():
    """Main application function"""
    # Setup environment
    setup_environment()
    create_directories()
    
    # Configure Streamlit page
    st.set_page_config(
        page_title="Social Support Application System - Modular",
        page_icon="💸",
        layout="wide"
    )
    
    st.title("Social Support Application System")
    
    # Initialize components
    components = initialize_components()
    
    # Initialize session state
    if 'application_data' not in st.session_state:
        st.session_state.application_data = {}
    
    if 'assessment_results' not in st.session_state:
        st.session_state.assessment_results = {}
    
    if 'current_section' not in st.session_state:
        st.session_state.current_section = "basic_info"
    
    # Handle navigation from other sections
    if hasattr(st.session_state, 'navigate_to_bank_analysis') and st.session_state.navigate_to_bank_analysis:
        st.session_state.current_section = "bank_analysis"
        st.session_state.navigate_to_bank_analysis = False
        st.rerun()
    
    # Display current section
    if st.session_state.current_section == "basic_info":
        display_basic_information_section()
    
    elif st.session_state.current_section == "bank_analysis":
        display_bank_analysis_section(components)
    
    elif st.session_state.current_section == "resume_analysis":
        display_resume_analysis_section(components)
    
    elif st.session_state.current_section == "additional_docs":
        display_additional_documents_section(components)
    
    elif st.session_state.current_section == "comprehensive_assessment":
        display_comprehensive_assessment(components)
    
    elif st.session_state.current_section == "results":
        display_comprehensive_results()
    
    # Display navigation buttons at the bottom
    display_navigation_buttons()
    
    # Cleanup temp files periodically
    if st.button("🧹 Cleanup Temporary Files"):
        cleanup_temp_files()
        st.success("✅ Temporary files cleaned up!")

if __name__ == "__main__":
    main() 