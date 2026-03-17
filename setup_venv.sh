#!/bin/bash

ENV_DIR=".venv"

if [ ! -d "$ENV_DIR" ]; then
    echo "Creating virtual environment in $ENV_DIR..."
    uv venv "$ENV_DIR"
else
    echo "Virtual environment already exists in $ENV_DIR."
fi

echo "Activating virtual environment..."
source "$ENV_DIR"/bin/activate

if [ -f "requirements.txt" ]; then
    echo "Installing dependencies from requirements.txt..."
    uv pip install -r requirements.txt
else
    echo "requirements.txt not found. Skipping dependency installation."
fi

echo "Setup complete."
