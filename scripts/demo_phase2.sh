#!/bin/bash

# Phase 2 Demo - Basic Text Generation
set -e

echo "🎯 Phase 2 Demo - Basic Text Generation"
echo "====================================="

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
curl -s http://127.0.0.1:8080/health | python3 -c "
import json, sys
data = json.load(sys.stdin)
print(f'  Phase: {data.get(\"phase\", \"unknown\")}')
print(f'  Components: {list(data.get(\"components\", {}).keys())}')
"

# Test basic completion
echo -e "\n🔤 Basic Text Completion:"
curl -s -X POST -H "Content-Type: application/json" \
     -d '{
         \"model\": \"stable-code-3b\",
         \"prompt\": \"Write a simple function to add two numbers\",
         \"max_tokens\": 50,
         \"temperature\": 0.7
     }' \
     http://127.0.0.1:8080/v1/completions | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    if 'error' in data:
        print(f'  ❌ Error: {data[\"error\"]}')
    else:
        text = data.get('choices', [{}])[0].get('text', '')
        tokens = data.get('usage', {}).get('completion_tokens', 0)
        finish = data.get('choices', [{}])[0].get('finish_reason', 'unknown')
        print(f'  ✅ Generated: {tokens} tokens')
        print(f'  📝 Text: {text[:100]}{\"...\" if len(text) > 100 else \"\"}')
        print(f'  🏁 Finish reason: {finish}')
except Exception as e:
    print(f'  ❌ Parse error: {e}')
"

# Test GGUF analysis (should still work)
echo -e "\n🔍 GGUF Analysis (Phase 1 still working):"
curl -s -X POST -H "Content-Type: application/json" \
     -d '{\"file_path\":\"models/test.gguf\"}' \
     http://127.0.0.1:8080/v1/gguf/info | python3 -c "
import json, sys
data = json.load(sys.stdin)
valid = data.get('valid', False)
print(f'  Validation: {\"✅\" if valid else \"❌\"}')
"

# Test model listing
echo -e "\n📋 Model Listing:"
curl -s http://127.0.0.1:8080/v1/models | python3 -c "
import json, sys
data = json.load(sys.stdin)
models = data.get('data', [])
print(f'  Available models: {len(models)}')
for model in models:
    print(f'    - {model.get(\"id\", \"unknown\")}')
"

echo -e "\n🎯 Phase 2 Capabilities:"
echo "  ✅ Basic text generation"
echo "  ✅ OpenAI completions endpoint"
echo "  ✅ Temperature and sampling"
echo "  ✅ Token counting"
echo "  ✅ Error handling"
echo "  ✅ Integration with Phase 1 GGUF"

echo -e "\n📊 Current Implementation:"
echo "  🔤 Generation: Placeholder/Random tokens"
echo "  📝 Context: Simple prompt handling"
echo "  🎚 Sampling: Temperature, top-p, top-k"
echo "  🏁 Stop handling: Basic stop tokens"

echo -e "\n🚀 Phase 2 Status:"
echo "  ✅ API endpoints implemented"
echo "  ✅ Basic generation framework"
echo "  ✅ Phase 1 GGUF support maintained"
echo "  ⚠️  Note: Actual model weights not yet used"
echo "  ⚠️  Note: Advanced features in Phase 3"

echo -e "\n🔄 Next Phase - Phase 3:"
echo "  Next: Real model weight usage"
echo "  Next: Advanced context management"
echo "  Next: Chat completions endpoint"
echo "  Next: GPU optimization"
echo "  Next: CPU fallback"

echo -e "\n✨ Phase 2 Implementation Complete!"