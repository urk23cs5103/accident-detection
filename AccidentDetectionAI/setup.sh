#!/bin/bash

echo "=========================================="
echo "AI Accident Prediction System Setup"
echo "=========================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"
echo ""

# Create virtual environment (optional but recommended)
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt
echo "✓ Dependencies installed"

# Create models directory
mkdir -p models
echo "✓ Models directory created"

# Train the model
echo ""
echo "=========================================="
echo "Training Machine Learning Model"
echo "=========================================="
echo ""
python3 train_model.py

# Check if model was created
if [ -f "models/accident_model.pkl" ]; then
    echo ""
    echo "=========================================="
    echo "✓ Setup Complete!"
    echo "=========================================="
    echo ""
    echo "To start the application, run:"
    echo "  python3 app.py"
    echo ""
    echo "Or simply run:"
    echo "  ./run.sh"
    echo ""
    echo "The application will be available at:"
    echo "  http://localhost:5000"
    echo ""
else
    echo ""
    echo "❌ Model training failed. Please check the errors above."
    exit 1
fi