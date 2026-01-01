# Model Installation Guide

This directory will contain model files for the inference engine.

## Supported Models

### Phase 1 Target: Stable Code 3B
- **Model**: `stable-code-3b.Q4_K_M.gguf`
- **Size**: ~1.71GB
- **VRAM Required**: ~2.5GB
- **Source**: HuggingFace via TheBloke

## Download Instructions (Phase 1+)

```bash
# Method 1: Using download script (Phase 1)
python scripts/download_model.py stable-code-3b

# Method 2: Manual download
cd models/
mkdir stable-code-3b
cd stable-code-3b

# Using huggingface-cli
huggingface-cli download TheBloke/stable-code-3b-GGUF stable-code-3b.Q4_K_M.gguf --local-dir . --local-dir-use-symlinks False

# Using wget
wget https://huggingface.co/TheBloke/stable-code-3b-GGUF/resolve/main/stable-code-3b.Q4_K_M.gguf
```

## File Structure

```
models/
└── stable-code-3b/
    ├── stable-code-3b.Q4_K_M.gguf    # Main model file
    ├── model_config.json              # Model metadata
    └── README.md                     # This file
```

## Model Configuration

Each model directory should contain a `model_config.json`:

```json
{
  "name": "stable-code-3b",
  "file": "stable-code-3b.Q4_K_M.gguf",
  "type": "gguf",
  "quantization": "Q4_K_M",
  "parameters": "3B",
  "context_size": 4096,
  "vram_required_mb": 2500,
  "system_prompt": "You are a helpful coding assistant."
}
```

## Storage Requirements

- **Model File**: ~1.71GB
- **Cache**: ~500MB
- **Total**: ~2.5GB storage space

## VRAM Requirements

- **GPU Loading**: ~2.5GB
- **CPU Fallback**: Minimal GPU usage
- **Recommended**: GTX 1650 (4GB) or better

## Notes

- This directory is gitignored
- Models should be in GGUF format only
- Prefer Q4_K_M quantization for quality/size balance
- Keep model files organized by model name