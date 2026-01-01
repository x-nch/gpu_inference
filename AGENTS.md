# OpenCode GPU Inference - Agent Guidelines

## Build / Lint / Test Commands

### **Essential Commands**
```bash
# Install all dependencies
make install
# or: pip install -r requirements/base.txt -r requirements/dev.txt

# Run all tests
make test
# or: pytest tests/ -v

# Run single test file
pytest tests/unit/test_server.py -v

# Run specific test function
pytest tests/unit/test_server.py::test_server_health -v

# Lint code
make lint
# or: flake8 src/ tests/ && mypy src/

# Format code
make format
# or: black src/ tests/

# Clean build artifacts
make clean
```

### **Development Commands**
```bash
# Start production server (Phase 3.1)
python3 src/api/phase3_server.py

# Quick demo
python3 test_and_run.py

# Health check
curl http://127.0.0.1:8080/health

# Hardware detection
make health
# or: python3 -c "from src.utils.hardware import detect_hardware; import json; print(json.dumps(detect_hardware(), indent=2))"
```

## Code Style Guidelines

### **Python Standards**
- **Python Version**: 3.8+ (type hints preferred)
- **Line Length**: 88 characters (Black formatter)
- **Import Order**: Standard library → third-party → local modules
- **Type Hints**: Required for function parameters and return values
- **Docstrings**: Triple quotes for modules and classes

### **Naming Conventions**
- **Variables/Functions**: `snake_case`
- **Classes**: `PascalCase`
- **Constants**: `UPPER_SNAKE_CASE`
- **Private**: Leading underscore (`_private_var`)
- **Modules**: `lowercase` with underscores if needed

### **Import Style**
```python
# Standard library
import os
import sys
from typing import Dict, Any, List, Optional

# Third-party
from flask import Flask, jsonify
import llama_cpp

# Local modules
from core.real_inference import RealInferenceEngine
from utils.hardware import detect_gpu_info
```

### **Error Handling**
- Use specific exception types
- Include descriptive error messages
- Log errors with appropriate levels
- Always clean up resources in `finally` blocks

```python
try:
    result = model.generate(prompt)
except ModelLoadError as e:
    self.logger.error(f"Failed to load model: {e}")
    raise
except Exception as e:
    self.logger.error(f"Unexpected error during generation: {e}")
    raise GenerationError(f"Generation failed: {e}")
```

### **Logging Guidelines**
- Use structured logging from `monitoring.logger`
- Log levels: DEBUG (detailed), INFO (operations), WARNING (issues), ERROR (failures)
- Include context in log messages
- Avoid logging sensitive data

```python
logger = get_logger("component_name", "module")
logger.info(f"Processing request {request_id}")
logger.error(f"GPU memory exhausted: {gpu_info}")
```

## Architecture & Patterns

### **Core Components**
- **RealGGUFModel**: llama-cpp-python wrapper (`src/core/real_gguf_model.py`)
- **RealInferenceEngine**: High-level inference interface (`src/core/real_inference.py`)
- **Phase3Server**: Production Flask server (`src/api/phase3_server.py`)
- **ConfigLoader**: Configuration management (`src/config/loader.py`)

### **API Endpoints**
```
GET  /health           - Server health and GPU status
GET  /v1/models        - List available models
POST /v1/load          - Load model manually
GET  /v1/model         - Get current model info
GET  /v1/engine        - Get engine specifications
POST /v1/completions   - Generate text (supports streaming)
```

### **Configuration**
- **Server Config**: `config/server.json`
- **Hardware Config**: `config/hardware.json`
- **Model Path**: `models/stable-code-3b/stable-code-3b.Q4_K_M.gguf`
- **GPU Layers**: `-1` (all layers on GPU)
- **Context Size**: `2048` tokens
- **Max Tokens**: `512` per request

## Testing Guidelines

### **Test Structure**
- Unit tests in `tests/unit/`
- Integration tests in root directory
- Use pytest fixtures for setup
- Mock external dependencies

### **Test Naming**
- Test files: `test_*.py`
- Test classes: `Test*`
- Test functions: `test_*`

### **Running Tests**
```bash
# All tests
pytest tests/ -v

# Single file
pytest tests/unit/test_server.py -v

# Coverage
pytest tests/ --cov=src --cov-report=html
```

## Performance Constants

### **GPU Optimization**
- **GPU Layers**: `-1` (all layers)
- **Threads**: `4` (optimize for CPU)
- **Batch Size**: `1` (single request)
- **Temperature**: `0.7` (balanced)
- **Top-p**: `0.9` (nucleus sampling)

### **Performance Targets**
- **Inference Speed**: 15-50+ tokens/second
- **Memory Usage**: ~2.2GB VRAM (GTX 1650)
- **Response Time**: <200ms for short prompts

## Dependencies

### **Core Runtime**
- `flask>=2.0.0` - Web server
- `flask-cors>=3.0.0` - CORS support
- `llama-cpp-python` - Model inference (GPU build required)
- `psutil>=5.8.0` - System monitoring

### **Development Tools**
- `pytest>=6.0.0` - Testing framework
- `black>=21.0.0` - Code formatter
- `flake8>=3.9.0` - Linting
- `mypy>=0.910` - Type checking

## Project Status

**Phase 3.1 COMPLETE: Production-ready Stable Code 3B inference with GPU acceleration**

- ✅ Real model loading and inference
- ✅ GPU acceleration (2x+ performance)  
- ✅ OpenAI-compatible API
- ✅ Comprehensive testing
- ✅ Production deployment ready