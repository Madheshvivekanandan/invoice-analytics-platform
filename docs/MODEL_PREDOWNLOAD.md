# Model Pre-downloading

## Overview

This project uses **GLiNER** (Generalist and Lightweight Named Entity Recognition) for extracting invoice data. To ensure the application works immediately on first run, the ML model is **pre-downloaded during Docker build**.

## How It Works

### Build-time Download

When you run `docker compose build`, the following happens:

1. **Dependencies installed** - All Python packages including `gliner` and `transformers`
2. **Model downloaded** - The script `scripts/download_models.py` runs automatically
3. **Model cached** - Downloaded to `/app/.cache/huggingface/` in the image
4. **Permissions set** - Cache directory owned by `appuser` for runtime access

### Model Details

- **Model**: `urchade/gliner_medium-v2.1` from HuggingFace
- **Size**: ~1.5GB
- **Download time**: ~5 minutes (build-time only)
- **Load time**: ~14 seconds from cache

## Usage

### First Time Setup

```bash
# Clone the repository
git clone <repo-url>
cd invoice-platform

# Build with model pre-download (takes ~10-15 minutes first time)
docker compose build

# Start the application
docker compose up -d
```

### Subsequent Runs

```bash
# Start containers (model already cached in image)
docker compose up -d
```

### Rebuilding

```bash
# Rebuild image (re-downloads model)
docker compose build --no-cache

# Or quick rebuild (reuses cached layers)
docker compose build
```

## Environment Variables

The following environment variables control the HuggingFace cache location:

```dockerfile
ENV HF_HOME=/app/.cache/huggingface
ENV TRANSFORMERS_CACHE=/app/.cache/huggingface
```

These are set in the `Dockerfile` and ensure:
- ✅ Model cached in a predictable location
- ✅ Accessible by the `appuser` at runtime
- ✅ Persisted in the Docker image

## Architecture

```
Dockerfile (Multi-stage Build)
├── Stage 1: Builder
│   └── Install dependencies (torch, gliner, etc.)
│
└── Stage 2: Runtime
    ├── Copy dependencies from builder
    ├── Copy application code
    ├── Set HF_HOME and TRANSFORMERS_CACHE
    ├── Run scripts/download_models.py  ← Downloads model here
    ├── Create directories with permissions
    └── Switch to appuser
```

## Troubleshooting

### Model not loading from cache

If you see model re-downloading at runtime:

```bash
# Check cache directory exists
docker exec invoice_app ls -lah /app/.cache/huggingface/hub/

# Check permissions
docker exec invoice_app ls -la /app/.cache/

# Rebuild with fresh cache
docker compose build --no-cache
```

### Build fails during model download

If the build fails at the download step:

1. **Check network** - Ensure stable internet connection
2. **Increase timeout** - Model download takes 5+ minutes
3. **Check HuggingFace status** - Visit https://status.huggingface.co/

## Adding More Models

To pre-download additional models, edit `scripts/download_models.py`:

```python
def download_custom_model():
    """Download another model."""
    from transformers import AutoModel
    
    model_name = "your-model-name"
    print(f"Downloading {model_name}...")
    
    model = AutoModel.from_pretrained(model_name)
    print(f"✅ Successfully downloaded: {model_name}")

# Add to main
if __name__ == "__main__":
    download_gliner_model()
    download_custom_model()  # Add here
```

## Benefits

✅ **Zero download time** on first request  
✅ **Predictable startup** - No waiting for model downloads  
✅ **Offline capability** - Works without internet after build  
✅ **CI/CD friendly** - Build once, deploy anywhere  
✅ **Production ready** - No surprises in production

## File Structure

```
invoice-platform/
├── Dockerfile                    # Multi-stage build with model download
├── scripts/
│   ├── download_models.py       # Pre-downloads GLiNER model
│   └── .gitkeep
├── app/
│   ├── extractors/
│   │   └── gliner_extractor.py  # Uses cached model
│   └── config/
│       └── settings.py           # GLINER_MODEL setting
└── .cache/                       # Created at build time (in image)
    └── huggingface/
        └── hub/
            └── models--urchade--gliner_medium-v2.1/
```

## References

- [GLiNER Model](https://huggingface.co/urchade/gliner_medium-v2.1)
- [HuggingFace Cache](https://huggingface.co/docs/huggingface_hub/guides/manage-cache)
- [Docker Multi-stage Builds](https://docs.docker.com/build/building/multi-stage/)
