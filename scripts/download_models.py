#!/usr/bin/env python3
"""
Pre-download ML models during Docker build.
This ensures models are cached in the image and don't need to be downloaded on first request.
"""

import sys
import os

# Add app to path
sys.path.insert(0, '/app')

def download_gliner_model():
    """Download and cache the GLiNER model."""
    print("=" * 80)
    print("Downloading GLiNER model...")
    print("=" * 80)
    
    try:
        from gliner import GLiNER
        from app.config.settings import settings
        
        model_name = settings.GLINER_MODEL
        print(f"Model: {model_name}")
        
        # Download model - this will cache it in HuggingFace cache
        model = GLiNER.from_pretrained(model_name)
        
        print(f"✅ Successfully downloaded: {model_name}")
        print("=" * 80)
        
        return True
        
    except Exception as e:
        print(f"❌ Error downloading model: {e}")
        return False


def download_rapidocr_models():
    """
    Pre-download RapidOCR models to site-packages (must run as root during build).
    Docling uses RapidOCR for OCR; it downloads models lazily to site-packages,
    which is read-only at runtime for the non-root appuser.
    """
    print("=" * 80)
    print("Downloading RapidOCR models...")
    print("=" * 80)

    try:
        from rapidocr import RapidOCR
        engine = RapidOCR()
        print("✅ RapidOCR models downloaded.")
        print("=" * 80)
        return True
    except Exception as e:
        print(f"❌ Error downloading RapidOCR models: {e}")
        return False


if __name__ == "__main__":
    ok1 = download_gliner_model()
    ok2 = download_rapidocr_models()
    sys.exit(0 if (ok1 and ok2) else 1)
