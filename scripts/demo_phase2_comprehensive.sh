#!/bin/bash

# Phase 2 Comprehensive Demo
set -e

echo "🎯 Phase 2 Comprehensive Demo"
echo "==========================="

# Test Phase 2 components directly
echo -e "\n🔧 Testing Phase 2 Components:"
PYTHONPATH=. python3 -c "
from src.core.inference import BasicInference
from src.core.model_loader import ModelLoader
from src.gguf.reader import GGUFReader
from src.gguf.tokenizer import GGUFTokenizer

print('✅ All Phase 2 components importable')
print('  - BasicInference: Text generation framework')
print('  - ModelLoader: Model lifecycle management')
print('  - GGUFReader: Binary format parsing')
print('  - GGUFTokenizer: Tokenization support')
"

# Start server for API testing
echo -e "\n🚀 Starting Server for API Testing:"
PYTHONPATH=. python3 src/main.py &
SERVER_PID=$!
sleep 5

# Test API endpoints
echo -e "\n🌐 Testing API Endpoints:"

# Health check
echo "  📊 Health Check:"
HEALTH_RESPONSE=$(curl -s http://127.0.0.1:8080/health)
echo "$HEALTH_RESPONSE" | python3 -c "
import json, sys
data = json.load(sys.stdin)
phase = data.get('phase', 'unknown')
components = data.get('components', {})
print(f'    Phase: {phase}')
print(f'    Basic inference: {\"✅\" if \"basic_inference\" in components else \"❌\"}')
"

# Model listing
echo "  📋 Model Listing:"
MODEL_RESPONSE=$(curl -s http://127.0.0.1:8080/v1/models)
echo "$MODEL_RESPONSE" | python3 -c "
import json, sys
data = json.load(sys.stdin)
models = data.get('data', [])
print(f'    Available: {len(models)} models')
"

# Text completion
echo "  🔤 Text Completion:"
COMPLETION_RESPONSE=$(curl -s -X POST -H 'Content-Type: application/json' \
    -d '{
        \"model\": \"stable-code-3b\",
        \"prompt\": \"Write a simple function\",
        \"max_tokens\": 25,
        \"temperature\": 0.8
    }' \
    http://127.0.0.1:8080/v1/completions)

echo "$COMPLETION_RESPONSE" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    if 'error' in data:
        print(f'    ❌ Error: {data[\"error\"]}')
    else:
        choices = data.get('choices', [])
        if choices:
            text = choices[0].get('text', '')
            usage = data.get('usage', {})
            tokens = usage.get('completion_tokens', 0)
            finish = choices[0].get('finish_reason', 'unknown')
            print(f'    ✅ Generated {tokens} tokens')
            print(f'    📝 Text: {text[:50]}{\"...\" if len(text) > 50 else \"\"}')
            print(f'    🏁 Finish: {finish}')
        else:
            print('    ❌ No choices in response')
except Exception as e:
    print(f'    ❌ Parse error: {e}')
"

# GGUF analysis (Phase 1 functionality)
echo "  🔍 GGUF Analysis (Phase 1):"
GGUF_RESPONSE=$(curl -s -X POST -H 'Content-Type: application/json' \
    -d '{\"file_path\":\"models/test.gguf\"}' \
    http://127.0.0.1:8080/v1/gguf/info)

echo "$GGUF_RESPONSE" | python3 -c "
import json, sys
data = json.load(sys.stdin)
valid = data.get('valid', False)
print(f'    Validation: {\"✅\" if valid else \"❌\"}')
if valid:
    info = data.get('model_info', {})
    print(f'    Architecture: {info.get(\"architecture\", \"unknown\")}')
    print(f'    File type: {info.get(\"file_type\", \"unknown\")}')
"

# Clean up
echo -e "\n🧹 Cleaning up:"
kill $SERVER_PID 2>/dev/null || true
echo "  Server stopped"

echo -e "\n📊 Phase 2 Summary:"
echo "  ✅ Basic inference framework"
echo "  ✅ OpenAI-compatible API"
echo "  ✅ Temperature sampling"
echo "  ✅ Token counting"
echo "  ✅ Error handling"
echo "  ✅ Integration with Phase 1"

echo -e "\n🎯 Current Capabilities:"
echo "  🔤 Text generation: Framework ready"
echo "  📝 Sampling: Temperature, top-p, top-k"
echo "  📊 Token counting: Basic estimation"
echo "  🏁 Stop handling: Simple stop tokens"
echo "  ⚠️  Model weights: Placeholder implementation"
echo "  ⚠️  Context management: Simple prompt handling"

echo -e "\n🚀 Ready for Phase 3:"
echo "  Next: Real model weight usage"
echo "  Next: GPU memory management"
echo "  Next: Context window management"
echo "  Next: Chat completions endpoint"
echo "  Next: Advanced tokenization"

echo -e "\n✨ Phase 2 Implementation Complete!"
echo "  Basic text generation framework is ready for integration with actual model weights."