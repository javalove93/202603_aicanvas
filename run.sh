#!/bin/bash

ENV_DIR=".venv"

if [ -d "$ENV_DIR" ]; then
    echo "Activating virtual environment from $ENV_DIR..."
    source "$ENV_DIR"/bin/activate
else
    echo "Virtual environment not found in $ENV_DIR. Please run setup_venv.sh first."
    exit 1
fi

echo "Running Python backend..."
echo "Service Account Key: $GOOGLE_APPLICATION_CREDENTIALS"
echo "Double check its expiration date"
python app.py
