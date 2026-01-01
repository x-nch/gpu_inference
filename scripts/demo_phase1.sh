#!/bin/bash

# Model Loading Demo Script for Phase 1
set -e

echo "🚀 Phase 1 Model Loading Demo"
echo "=============================="

# Check if server is running
echo "🔍 Checking server status..."
if curl -s http://127.0.0.1:8080/health > /dev/null; then
    echo "✅ Server is running"
else
    echo "❌ Server not running. Starting server..."
    PYTHONPATH=. python3 src/main.py &
    sleep 5
fi

# Test health endpoint
echo -e "\n📊 Health Check:"
curl -s http://127.0.0.1:8080/health | python3 -m json.tool

# List available models
echo -e "\n📋 Available Models:"
curl -s http://127.0.0.1:8080/v1/models | python3 -m json.tool

# Check Stable Code 3B specifically
echo -e "\n🏗️ Stable Code 3B Model:"
curl -s http://127.0.0.1:8080/v1/models/stable-code-3b.Q4_K_M | python3 -m json.tool

# Analyze test GGUF file
echo -e "\n🔍 Analyzing Test GGUF:"
curl -s -X POST -H "Content-Type: application/json" \
     -d '{"file_path":"models/test.gguf"}' \
     http://127.0.0.1:8080/v1/gguf/info | python3 -m json.tool

echo -e "\n🎯 Phase 1 Capabilities:"
echo "  ✅ GGUF file format parsing"
echo "  ✅ Model metadata extraction"
echo "  ✅ HTTP API for model management"
echo "  ✅ File validation and analysis"
echo "  ✅ Model listing and status"
echo "  ✅ Development tool integration"

echo -e "\n📁 Model Storage:"
ls -lh models/stable-code-3b/

echo -e "\n🔄 Ready for Phase 2:"
echo "  Next: Basic text generation"
echo "  Next: Tokenization improvements"
echo "  Next: Context management"
echo "  Next: Chat completions API"

echo -e "\n✨ Phase 1 Implementation Complete!"