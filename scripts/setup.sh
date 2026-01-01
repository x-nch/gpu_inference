#!/bin/bash

# Environment setup script for Nexi Inference Engine
set -e

echo "🚀 Setting up Nexi Inference Engine Environment"
echo "============================================"

# Check Python version
python_version=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
required_version="3.8"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python $required_version or higher required. Found: $python_version"
    exit 1
fi

echo "✅ Python version: $python_version"

# Check for virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment exists"
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️ Upgrading pip..."
pip install --upgrade pip

# Install base dependencies
echo "📚 Installing base dependencies..."
pip install -r requirements/base.txt

# Install development dependencies
echo "🛠️ Installing development dependencies..."
pip install -r requirements/dev.txt

# Check CUDA availability (optional)
echo "🔍 Checking CUDA availability..."
if command -v nvidia-smi &> /dev/null; then
    echo "✅ NVIDIA driver detected"
    nvidia-smi --query-gpu=name,memory.total --format=csv,noheader,nounits
else
    echo "⚠️  NVIDIA driver not found - CPU only mode"
fi

# Test Python CUDA support
echo "🐍 Testing Python CUDA support..."
python3 -c "
try:
    import torch
    if torch.cuda.is_available():
        print(f'✅ CUDA available: {torch.cuda.get_device_name(0)}')
        print(f'📊 VRAM: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f}GB')
    else:
        print('⚠️  PyTorch CUDA not available - install CUDA version or use CPU mode')
except ImportError:
    print('⚠️  PyTorch not installed - will be added in Phase 1')
"

# Create log directories
echo "📁 Creating log directories..."
mkdir -p logs/{server,inference,errors}
mkdir -p cache/{tokenizer_cache,model_cache}

# Set permissions
echo "🔐 Setting permissions..."
chmod +x scripts/*.sh 2>/dev/null || true

# Run basic tests
echo "🧪 Running basic tests..."
python -m pytest tests/unit/ -v || echo "⚠️  Some tests failed - dependencies may be missing"

echo ""
echo "🎉 Environment setup complete!"
echo ""
echo "Next steps:"
echo "1. Activate environment: source venv/bin/activate"
echo "2. Start server: make run"
echo "3. Check health: curl http://127.0.0.1:8080/health"
echo "4. Run tests: make test"
echo ""
echo "✨ Ready for Phase 0 development!"