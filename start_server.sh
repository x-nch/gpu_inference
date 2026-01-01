#!/bin/bash

# Phase 3.1 Production Server Startup Script

echo "🚀 Starting Phase 3.1 Real Inference Server"
echo "============================================"

# Check if model exists
MODEL_FILE="models/stable-code-3b/stable-code-3b.Q4_K_M.gguf"
if [ ! -f "$MODEL_FILE" ]; then
    echo "❌ Model file not found: $MODEL_FILE"
    echo "Please ensure the Stable Code 3B model is in place"
    exit 1
fi

echo "✅ Model file found: $(du -h $MODEL_FILE | cut -f1)"

# Check Python dependencies
echo "🔧 Checking dependencies..."
python3 -c "import llama_cpp" 2>/dev/null || {
    echo "❌ llama-cpp-python not installed"
    echo "Run: pip3 install llama-cpp-python"
    exit 1
}

python3 -c "import flask" 2>/dev/null || {
    echo "❌ Flask not installed"
    echo "Run: pip3 install flask flask-cors"
    exit 1
}

echo "✅ Dependencies OK"

# Start server
echo ""
echo "🎯 Starting server on http://127.0.0.1:8080"
echo "🏥 Health check: http://127.0.0.1:8080/health"
echo "📝 API endpoint: http://127.0.0.1:8080/v1/completions"
echo ""
echo "Press CTRL+C to stop the server"
echo "============================================"

cd "$(dirname "$0")"
python3 src/api/phase3_server.py