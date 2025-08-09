# Getting Started with VyaparOS

This document provides instructions on how to set up and run the VyaparOS application.

## Prerequisites

- Python 3.8 or higher
- Web browser (Chrome, Firefox, Edge, or Safari)
- Internet connection for initial setup
- Terminal or command prompt

## Installation

### Windows

1. Open a command prompt in the project directory
2. Run the setup script:
   ```
   setup.bat
   ```
3. Update the `.env` file with your API keys:
   - `OPENAI_API_KEY`: Required for AI business advisor
   - `GOOGLE_TRANSLATE_API_KEY`: Required for language translation

4. Activate the virtual environment:
   ```
   env\Scripts\activate
   ```
5. Run the application:
   ```
   python app.py
   ```
6. Open your browser and navigate to:
   ```
   http://localhost:5000
   ```

### Linux/Mac

1. Open a terminal in the project directory
2. Make the setup script executable:
   ```
   chmod +x setup.sh
   ```
3. Run the setup script:
   ```
   ./setup.sh
   ```
4. Update the `.env` file with your API keys:
   - `OPENAI_API_KEY`: Required for AI business advisor
   - `GOOGLE_TRANSLATE_API_KEY`: Required for language translation

5. Activate the virtual environment:
   ```
   source env/bin/activate
   ```
6. Run the application:
   ```
   python app.py
   ```
7. Open your browser and navigate to:
   ```
   http://localhost:5000
   ```

## Initial Configuration

1. Register a new account
2. Set up your business profile
3. Add your initial inventory and customers
4. Configure GST settings if applicable

## Project Structure

- `app.py`: Main application file
- `models.py`: Database models
- `business_advisor.py`: AI-powered business insights
- `translations.py`: Multilingual support
- `templates/`: HTML templates
- `static/`: CSS, JavaScript, and other static assets

## Implemented Features

- User authentication (login/register)
- Business dashboard with key metrics
- Invoice creation
- AI business advisor
- Voice assistant (basic commands)
- Multilingual support
- Offline mode infrastructure

## Features In Development

For more details on upcoming features and development plans, please refer to the `NEXT_STEPS.md` file.

## Troubleshooting

### Database Issues

If you encounter database errors:
```
python -c "from app import app, db; app.app_context().push(); db.drop_all(); db.create_all()"
```

### API Key Issues

If the AI features aren't working:
1. Make sure your OpenAI API key is valid
2. Ensure it's correctly added to the `.env` file

### Installation Problems

If setup fails:
1. Ensure you have Python 3.8+ installed
2. Check that pip is working correctly
3. Try creating the virtual environment manually:
   ```
   python -m venv env
   ```

## Support

For assistance, please:
1. Check the README.md and NEXT_STEPS.md files
2. Refer to the documentation
3. Contact the development team
