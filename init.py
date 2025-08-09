#!/usr/bin/env python
"""
VyaparOS Initialization Script
This script creates necessary directories and initial files for the application.
"""

import os
import sys
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

def create_directory_if_not_exists(path):
    """Create directory if it doesn't exist."""
    if not os.path.exists(path):
        try:
            os.makedirs(path)
            logger.info(f"Created directory: {path}")
        except Exception as e:
            logger.error(f"Failed to create directory {path}: {e}")
            return False
    return True

def create_file_if_not_exists(path, content=""):
    """Create file with given content if it doesn't exist."""
    if not os.path.exists(path):
        try:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            logger.info(f"Created file: {path}")
        except Exception as e:
            logger.error(f"Failed to create file {path}: {e}")
            return False
    return True

def initialize_project():
    """Initialize the project structure."""
    logger.info("Starting VyaparOS project initialization...")
    
    # List of directories to create
    directories = [
        'static/css',
        'static/js',
        'static/images',
        'static/uploads',
        'static/uploads/receipts',
        'static/uploads/warranties',
        'templates',
        'instance',
        'translations'
    ]
    
    # Create directories
    for directory in directories:
        create_directory_if_not_exists(directory)
    
    # Create sample translation files
    create_file_if_not_exists(
        'translations/hi.json',
        '{"dashboard": "डैशबोर्ड", "invoices": "चालान", "customers": "ग्राहक", "products": "उत्पाद", "expenses": "खर्च"}'
    )
    create_file_if_not_exists(
        'translations/ta.json',
        '{"dashboard": "டாஷ்போர்டு", "invoices": "இன்வாய்ஸ்கள்", "customers": "வாடிக்கையாளர்கள்", "products": "பொருட்கள்", "expenses": "செலவுகள்"}'
    )
    
    # Create empty .env file if it doesn't exist
    env_content = """# VyaparOS Environment Variables
SECRET_KEY=dev-key-for-vyapar-os
OPENAI_API_KEY=your-openai-api-key
GOOGLE_TRANSLATE_API_KEY=your-google-translate-api-key
"""
    create_file_if_not_exists('.env', env_content)
    
    logger.info("VyaparOS project initialization complete!")

if __name__ == "__main__":
    initialize_project()
