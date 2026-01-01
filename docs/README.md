# Nexi Local LLM Inference Engine

A clean, minimal inference system for local LLM deployment optimized for GTX 1650 and OpenCode integration.

## Phase 0 Status: Foundation Complete ✅

This is the foundation phase providing basic infrastructure without inference capabilities.

## Project Structure

```
src/                    # Source code
├── api/               # HTTP layer (Flask server)
├── core/              # Core inference engine (Phase 1+)
├── gpu/               # GPU management (Phase 3+)
├── config/            # Configuration system
├── monitoring/        # Logging and health checks
└── utils/             # Utilities

config/                # Configuration files
tests/                 # Test suite
docs/                  # Documentation
logs/                  # Runtime logs (gitignored)
cache/                 # Cache directory (gitignored)
models/                # Model storage (gitignored)
```

## Quick Start

### Prerequisites
- Python 3.8+
- CUDA-compatible GPU (optional)
- 8GB+ RAM recommended

### Installation
```bash
# Install dependencies
make install

# Or manually:
pip install -r requirements/base.txt
pip install -r requirements/dev.txt
```

### Running
```bash
# Start the server
make run

# Or manually:
python src/main.py
```

The server will start on `http://127.0.0.1:8080`

### Testing
```bash
# Run all tests
make test

# Check hardware compatibility
make health
```

## Current Features (Phase 0)

- ✅ Basic HTTP server with health check
- ✅ Configuration management system
- ✅ Hardware detection (GPU/CUDA)
- ✅ Structured logging
- ✅ Testing framework
- ✅ Development tooling

## Roadmap

- **Phase 1**: GGUF model loading and basic inference
- **Phase 2**: OpenAI-compatible chat API
- **Phase 3**: GPU optimization and CPU fallback
- **Phase 4**: Performance and extensibility

## API Endpoints

### Health Check
```bash
GET /health
```

Response:
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "phase": "0",
  "components": {
    "server": "running",
    "config": "loaded",
    "hardware": "detected"
  }
}
```

## Configuration

Edit `config/server.json` to modify server settings:
```json
{
  "host": "127.0.0.1",
  "port": 8080,
  "debug": false,
  "cors": {
    "enabled": true,
    "origins": ["*"]
  }
}
```

Hardware limits are defined in `config/hardware.json`.

## Development

### Code Style
- Uses Black for formatting
- Flake8 for linting
- MyPy for type checking

### Commands
```bash
make lint      # Run linting
make format    # Format code
make clean     # Clean build artifacts
make help      # Show all commands
```

## Logging

Logs are written to `logs/`:
- `logs/server/` - Server logs
- `logs/inference/` - Inference logs (Phase 1+)
- `logs/errors/` - Error logs

## Hardware Requirements

### Minimum
- **GPU**: Any CUDA-capable GPU
- **VRAM**: 2GB+ for basic models
- **RAM**: 4GB+
- **Storage**: 5GB free space

### Recommended
- **GPU**: GTX 1650 or better
- **VRAM**: 4GB+ (GTX 1650 target)
- **RAM**: 8GB+
- **Storage**: 10GB+ free space

## Legacy Reference

Previous experimental work is preserved in `legacy/` for reference:
- `legacy/gpu_inference/` - Previous approaches
- `legacy/opencode_inference/` - OpenCode integration tests

## Contributing

1. Follow the implementation plan in `IMPLEMENTATION_PLAN.md`
2. Use the agent guidelines in `AGENTS.md`
3. Test all changes with `make test`
4. Format code with `make format`

## License

MIT License - see LICENSE file for details.