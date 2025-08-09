#!/usr/bin/env python
"""
VyaparOS Initialization Script
This script creates necessary directories and files for the VyaparOS application.
"""

import os
import json
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def create_directory(path):
    """Create directory if it doesn't exist."""
    if not os.path.exists(path):
        try:
            os.makedirs(path)
            logger.info(f"Created directory: {path}")
        except Exception as e:
            logger.error(f"Error creating directory {path}: {e}")
    else:
        logger.info(f"Directory already exists: {path}")

def create_file(path, content):
    """Create file with specified content if it doesn't exist."""
    if not os.path.exists(path):
        try:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            logger.info(f"Created file: {path}")
        except Exception as e:
            logger.error(f"Error creating file {path}: {e}")
    else:
        logger.info(f"File already exists: {path}")

def main():
    """Main initialization function."""
    logger.info("Starting VyaparOS initialization...")
    
    # Create directory structure
    create_directory("instance")  # SQLite database directory
    create_directory("translations")  # Translations directory
    create_directory("static/images")  # Images directory
    create_directory("static/uploads")  # Upload directory
    create_directory("static/uploads/receipts")  # Receipts directory
    
    # Create basic translation files
    hindi_translations = {
        "Dashboard": "डैशबोर्ड",
        "Invoices": "चालान",
        "Customers": "ग्राहकों",
        "Products": "उत्पादों",
        "Expenses": "खर्च",
        "Login": "लॉगिन",
        "Register": "पंजीकरण करें",
        "Logout": "लॉगआउट",
        "Welcome": "स्वागत हे"
    }
    
    create_file("translations/hi.json", json.dumps(hindi_translations, indent=2, ensure_ascii=False))
    
    tamil_translations = {
        "Dashboard": "டாஷ்போர்டு",
        "Invoices": "விலைப்பட்டியல்கள்",
        "Customers": "வாடிக்கையாளர்கள்",
        "Products": "பொருட்கள்",
        "Expenses": "செலவுகள்",
        "Login": "உள்நுழைய",
        "Register": "பதிவு செய்யவும்",
        "Logout": "வெளியேறு",
        "Welcome": "வரவேற்கிறோம்"
    }
    
    create_file("translations/ta.json", json.dumps(tamil_translations, indent=2, ensure_ascii=False))
    
    # Create empty .env file if it doesn't exist
    env_content = """SECRET_KEY=vyaparos-secret-key-change-in-production
OPENAI_API_KEY=your-openai-api-key
GOOGLE_TRANSLATE_API_KEY=your-google-translate-api-key"""
    
    create_file(".env", env_content)
    
    logger.info("VyaparOS initialization completed!")

if __name__ == "__main__":
    main()
