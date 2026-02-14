#!/bin/bash

echo "=========================================="
echo "Starting AI Accident Prediction System"
echo "=========================================="
echo ""

# Check if model exists
if [ ! -f "models/accident_model.pkl" ]; then
    echo "❌ Model not found. Please run setup first:"
    echo "   ./setup.sh"
    exit 1
fi

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run the application
echo "Starting Flask application..."
echo ""
echo "Access the application at: http://localhost:5000"
echo ""
echo "Press CTRL+C to stop the server"
echo ""
python3 app.py