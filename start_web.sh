#!/bin/bash
# Start the PDF Translation Agent web server

echo "🚀 Starting PDF Translation Agent Web Server"
echo ""

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate venv
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -q -r requirements.txt

# Check API key
if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo ""
    echo "⚠️  Warning: ANTHROPIC_API_KEY not set"
    echo "   Please set your API key:"
    echo "   export ANTHROPIC_API_KEY=sk-ant-v0-..."
    echo ""
fi

# Create necessary directories
mkdir -p uploads output templates

echo ""
echo "✓ Setup complete!"
echo ""
echo "Starting web server..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📖 Web Interface: http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

python web_server.py
