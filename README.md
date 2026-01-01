# Nexi Local LLM Inference Engine

## Phase 1: GGUF Reader Complete ✅

GGUF format reading and basic model loading implemented.

### Current Status
- ✅ Directory structure established
- ✅ Configuration system implemented
- ✅ Hardware detection working
- ✅ HTTP server with health endpoint
- ✅ Logging framework configured
- ✅ Testing framework ready
- ✅ Development tooling set up
- ✅ Legacy code preserved for reference

### Quick Start

```bash
# Install and setup
make install
make health

# Start server
make run

# Test endpoint
curl http://127.0.0.1:8080/health
```

### Architecture

```
src/                    # Clean implementation
├── api/               # HTTP layer
├── core/              # Inference engine (Phase 1+)
├── gpu/               # GPU management (Phase 3+)
├── config/            # Configuration
├── monitoring/        # Health & logging
└── utils/             # Utilities

legacy/                # Reference implementation
├── gpu_inference/     # Previous work
└── opencode_inference/ # OpenCode integration
```

### Development Commands
- `make install` - Install dependencies
- `make test` - Run tests
- `make run` - Start server
- `make health` - Hardware check
- `make lint` - Code quality

### Next Phase
Ready for Phase 1: GGUF model loading and basic inference.

See [docs/README.md](docs/README.md) for detailed documentation.