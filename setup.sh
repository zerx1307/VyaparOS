#!/bin/bash
echo "VyaparOS Installation"
echo "====================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Python is not installed."
    echo "Please install Python from https://www.python.org/downloads/"
    exit 1
fi

echo "Creating virtual environment..."
python3 -m venv env
if [ $? -ne 0 ]; then
    echo "Failed to create virtual environment."
    exit 1
fi

echo "Activating virtual environment..."
source env/bin/activate

echo "Installing dependencies..."
python -m pip install --upgrade pip
pip install -r requirements.txt

echo "Creating .env file..."
echo "SECRET_KEY=vyaparos-secret-key-change-in-production" > .env
echo "OPENAI_API_KEY=your-openai-api-key" >> .env
echo "GOOGLE_TRANSLATE_API_KEY=your-google-translate-api-key" >> .env

echo "Creating necessary directories..."
python initialize_app.py

echo "Creating database..."
python -c "from app import app, db; app.app_context().push(); db.create_all()"

echo
echo "VyaparOS has been installed successfully!"
echo
echo "To start the application:"
echo "1. Activate the virtual environment: source env/bin/activate"
echo "2. Run the application: python app.py"
echo "3. Open your browser and go to: http://localhost:5000"
echo
echo "NOTE: For production use, please update the API keys in the .env file."
echo

# Make the script executable
chmod +x setup.sh
