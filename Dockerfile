# ============================================================================
# Stage 1: Builder - install dependencies
# ============================================================================
FROM python:3.11-slim as builder

WORKDIR /build

# System deps for compilation
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Increase pip resiliency + use CPU-only PyTorch index
ENV PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_DEFAULT_TIMEOUT=180 \
    PIP_RETRIES=10

COPY requirements.txt .

# Install CPU-only PyTorch first (much smaller + faster)
RUN pip install --no-cache-dir \
    torch torchvision torchaudio \
    --index-url https://download.pytorch.org/whl/cpu

# Then install rest of dependencies
RUN pip install --no-cache-dir --retries 10 --timeout 180 -r requirements.txt

# ============================================================================
# Stage 2: Runtime - minimal production image
# ============================================================================
FROM python:3.11-slim

WORKDIR /app

# Runtime system dependencies (no gcc/build tools)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    poppler-utils \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy Python packages from builder
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application code
COPY . .

# Set PYTHONPATH so app module can be imported
ENV PYTHONPATH=/app

# Set HuggingFace cache to a shared location
ENV HF_HOME=/app/.cache/huggingface
ENV TRANSFORMERS_CACHE=/app/.cache/huggingface

# Pre-download ML models during build (as root before switching user)
RUN python3 scripts/download_models.py

# Grant appuser write access to rapidocr models dir (it may update models in future)
RUN chmod -R a+w /usr/local/lib/python3.11/site-packages/rapidocr/models/ || true

# Create necessary directories
RUN mkdir -p /app/uploads /app/.cache/huggingface

# Run as non-root for security
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8501

HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl --fail http://localhost:8501/_stcore/health || exit 1

CMD ["streamlit", "run", "app/main.py", \
     "--server.port=8501", \
     "--server.address=0.0.0.0", \
     "--server.headless=true"]
