from flask import session
from flask_babel import _
import os
import json
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Try to import Google Cloud Translation if available
try:
    from google.cloud import translate_v2 as translate
    from google.oauth2 import service_account
    GOOGLE_TRANSLATE_AVAILABLE = True
except ImportError:
    logger.warning("Google Cloud Translation libraries not installed. Will use fallback translation.")
    GOOGLE_TRANSLATE_AVAILABLE = False

# Dictionary of supported languages - only English and Hindi
SUPPORTED_LANGUAGES = {
    'en': 'English',
    'hi': 'Hindi'
}

# Dictionary for storing translations
translation_cache = {}

# Initialize Google Translate API client
translate_client = None
if GOOGLE_TRANSLATE_AVAILABLE:
    try:
        # Try to initialize with service account credentials if available
        credentials_path = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
        if credentials_path and os.path.exists(credentials_path):
            credentials = service_account.Credentials.from_service_account_file(credentials_path)
            translate_client = translate.Client(credentials=credentials)
            logger.info("Google Translate API client initialized with service account")
        else:
            # Try with just API key
            api_key = os.getenv('GOOGLE_TRANSLATE_API_KEY')
            if api_key:
                translate_client = translate.Client(api_key=api_key)
                logger.info("Google Translate API client initialized with API key")
    except Exception as e:
        logger.error(f"Error initializing Google Translate API client: {e}")

def get_translations():
    """Get translations dictionary for current language"""
    language = session.get('language', 'en')
    
    # Return English if it's the selected language
    if language == 'en':
        return {}
    
    # Check if we already have this language cached
    if language in translation_cache:
        return translation_cache[language]
    
    # Try to load translations from file
    try:
        file_path = os.path.join('translations', f"{language}.json")
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                translations = json.load(f)
                translation_cache[language] = translations
                return translations
    except Exception as e:
        logger.error(f"Error loading translations for {language}: {e}")
    
    # Return empty dict if we couldn't get translations
    return {}

def translate_text(text, target_language):
    """Translate text to target language using Google Translate API"""
    if not text or target_language == 'en':
        return text
    
    # Check if we have the translation cached
    cache_key = f"{text}_{target_language}"
    if cache_key in translation_cache:
        return translation_cache[cache_key]
    
    # Use Google Translate API if available
    if GOOGLE_TRANSLATE_AVAILABLE and translate_client:
        try:
            result = translate_client.translate(text, target_language=target_language)
            translated_text = result['translatedText']
            # Cache the result
            translation_cache[cache_key] = translated_text
            return translated_text
        except Exception as e:
            logger.error(f"Error translating text: {e}")
    
    # If translation failed or Google Translate not available, check if we have local translations
    try:
        file_path = os.path.join('translations', f"{target_language}.json")
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                translations = json.load(f)
                if text in translations:
                    return translations[text]
    except Exception as e:
        logger.error(f"Error loading local translation: {e}")
    
    # If all else fails, return original text
    return text

def get_supported_languages():
    """Return a list of supported languages"""
    return SUPPORTED_LANGUAGES
