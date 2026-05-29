# 🧾 Invoice Analytics Platform

> **Intelligent, production-ready invoice parsing, extraction, and analytics system powered by Docling + GLiNER + Streamlit + PostgreSQL — fully containerised with Docker.**

---

## 📋 Table of Contents

1. [What It Does](#-what-it-does)
2. [Live Demo Pages](#-live-demo-pages)
3. [Architecture](#-architecture)
4. [Tech Stack](#-tech-stack)
5. [System Requirements](#-system-requirements)
6. [Build Time & Performance Estimates](#-build-time--performance-estimates)
7. [ML Model Downloads — How It Works](#-ml-model-downloads--how-it-works)
8. [Clone & Run — Step-by-Step](#-clone--run--step-by-step)
9. [Access Points](#-access-points)
10. [Project Structure](#-project-structure)
11. [Database Schema](#-database-schema)
12. [Configuration](#-configuration)
13. [Troubleshooting](#-troubleshooting)
14. [Roadmap](#-roadmap)

---

## ✨ What It Does

Upload any PDF invoice → the platform automatically:

1. **Parses** the document layout using **Docling** (tables, sections, OCR)
2. **Extracts** structured entities using **GLiNER** NLP (vendor, dates, amounts, line items)
3. **Validates & structures** the output into clean JSON with quality scoring
4. **Stores** everything in **PostgreSQL** (vendors, invoices, line items, extraction results, logs)
5. **Displays** real-time analytics across 5 dashboard pages

**Supported file types:** PDF, PNG, JPG, JPEG, TIFF (up to 20 MB)

---

## 🖥️ Live Demo Pages

| Page | Description |
|------|-------------|
| **📤 Upload Invoice** | Drag-and-drop upload with live progress, extracted field preview, and quality score |
| **📊 Analytics Dashboard** | 11 interactive Plotly charts — spend by vendor, trends, quality metrics |
| **🔍 Invoice Explorer** | Searchable/filterable table of all invoices with KPI summary |
| **📋 Invoice Viewer** | Full detail view of any invoice — metadata, line items, confidence scores, raw text |
| **📝 Processing Logs** | Complete audit trail — every pipeline stage, status, duration, per-file breakdown |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   Streamlit UI  (Port 8501)                  │
│   Upload │ Dashboard │ Explorer │ Viewer │ Processing Logs   │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    InvoicePipeline                           │
│  ┌──────────┐  ┌──────────────┐  ┌───────────┐  ┌────────┐ │
│  │  Docling │→ │  GLiNER NER  │→ │Structurer │→ │  Repo  │ │
│  │  Parser  │  │  Extractor   │  │  + Scorer │  │  (DB)  │ │
│  └──────────┘  └──────────────┘  └───────────┘  └────────┘ │
└────────────────────────────────────────────────────────────-┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│             PostgreSQL  (Port 5433)                         │
│  vendors │ invoices │ invoice_line_items │                  │
│  extraction_results │ processing_logs                       │
└─────────────────────────────────────────────────────────────┘
```

**Docker services:**

| Container | Image | Role |
|-----------|-------|------|
| `invoice_app` | Custom Python 3.11-slim | Streamlit app + pipeline |
| `invoice_db` | postgres:15-alpine | Persistent data store |
| `invoice_pgadmin` | dpage/pgadmin4 | DB admin UI |

---

## 🧰 Tech Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| UI | Streamlit | ≥ 1.35 |
| Charts | Plotly | ≥ 5.20 |
| Document Parsing | Docling | ≥ 2.0 |
| NLP Extraction | GLiNER | ≥ 0.2 |
| OCR | RapidOCR (via Docling) | auto |
| Deep Learning | PyTorch (CPU-only) | latest |
| ORM | SQLAlchemy | ≥ 2.0 |
| Database | PostgreSQL | 15 |
| DB Admin | pgAdmin 4 | latest |
| Container | Docker + Compose | ≥ 24 |
| Language | Python | 3.11 |

---

## 💻 System Requirements

### Minimum (will work, but slow)

| Component | Minimum |
|-----------|---------|
| CPU | Intel i3 / AMD Ryzen 3 (2 cores) |
| RAM | **8 GB** (4 GB for Docker alone) |
| Disk | **10 GB free** (image ~4–5 GB + models ~2 GB) |
| OS | Windows 10/11 (WSL2), macOS 12+, Ubuntu 20.04+ |
| Docker | Docker Desktop 4.x or Docker Engine 24+ |
| Internet | Required only for first build (model downloads) |

### Recommended (good performance)

| Component | Recommended |
|-----------|-------------|
| CPU | Intel i5/i7, Apple M1/M2/M3, AMD Ryzen 5/7 |
| RAM | **16 GB** |
| Disk | 20 GB free (SSD preferred) |
| Docker RAM limit | 8 GB assigned in Docker Desktop settings |

> ⚠️ **Important:** In Docker Desktop (Windows/Mac), go to **Settings → Resources** and set Memory to at least **6 GB**. The default 2 GB will cause out-of-memory crashes during model loading.

---

## ⏱️ Build Time & Performance Estimates

### First `docker compose up --build`

The first build downloads PyTorch, all Python packages, and pre-downloads the ML models directly into the image. Internet speed significantly affects build time.

| Phase | What Happens | Typical Time |
|-------|-------------|--------------|
| Pull base image | python:3.11-slim (~150 MB) | 1–3 min |
| Install system packages | gcc, libgl, poppler | 1–2 min |
| Install CPU PyTorch | ~800 MB via PyTorch CDN | 3–8 min |
| Install Python packages | Docling, GLiNER, etc. | 3–5 min |
| **Download GLiNER model** | **~500 MB from HuggingFace** | **3–8 min** |
| **Download RapidOCR models** | **~15 MB (3 ONNX files)** | **<1 min** |
| Layer export & finalize | Image packaging | 1–2 min |
| **Total first build** | | **~12–25 min** |

> After the first build, subsequent builds with code-only changes take **~30 seconds** (all pip/model layers are cached by Docker).

### Build Times by Hardware

| Machine | CPU | RAM | Estimated First Build |
|---------|-----|-----|-----------------------|
| Windows i3 (8th gen) | 2 cores / 4 threads | 8 GB | 25–40 min |
| Windows i5 (10th gen) | 4 cores / 8 threads | 16 GB | 15–25 min |
| Windows i7 (12th gen) | 8 cores / 16 threads | 16 GB | 12–18 min |
| MacBook Air M1/M2 | 8-core ARM | 8 GB | 10–15 min |
| MacBook Pro M2/M3 Pro | 10–12 core ARM | 16 GB | 8–12 min |
| Linux i7 (native Docker) | 8 cores | 32 GB | 8–12 min |

> 🌐 Times assume ~50 Mbps internet. Slower connections add proportionally more time to model downloads.

### Invoice Processing Time (after build)

| Hardware | First invoice (cold) | Subsequent (warm, model cached) |
|----------|---------------------|--------------------------------|
| Windows i3 | 30–60 sec | 10–20 sec |
| Windows i5 | 20–40 sec | 8–15 sec |
| Windows i7 | 15–25 sec | 5–10 sec |
| Mac M1/M2 | 10–20 sec | 3–8 sec |
| Mac M3 Pro | 8–15 sec | 2–5 sec |

> The GLiNER model loads from cache on first request (~10–15 sec). After that it stays in memory — subsequent invoices in the same session are much faster.

---

## 🤖 ML Model Downloads — How It Works

### Why models are downloaded at build time

Without pre-downloading, the first invoice upload would trigger a **5–15 minute download mid-session**, causing the browser to appear frozen with no progress feedback. By baking models into the Docker image, the app is **immediately usable** after `docker compose up`.

### What gets downloaded and where

| Model | Purpose | Size | Cache Location |
|-------|---------|------|---------------|
| `urchade/gliner_medium-v2.1` | Named Entity Recognition (vendor, dates, amounts) | ~500 MB | `/app/.cache/huggingface/hub/` |
| `ch_PP-OCRv4_det_mobile.onnx` | RapidOCR text detection | 4.5 MB | `/usr/local/lib/python3.11/site-packages/rapidocr/models/` |
| `ch_ppocr_mobile_v2.0_cls_mobile.onnx` | RapidOCR text classification | 0.56 MB | same as above |
| `ch_PP-OCRv4_rec_mobile.onnx` | RapidOCR text recognition | 10.3 MB | same as above |

**Total model download: ~515 MB**

### The download script

```python
# scripts/download_models.py — runs once during docker build (as root)
download_gliner_model()    # Fetches from HuggingFace Hub
download_rapidocr_models() # Triggers RapidOCR init → downloads ONNX files
```

### Dockerfile steps that handle this

```dockerfile
ENV HF_HOME=/app/.cache/huggingface        # HuggingFace cache location
ENV TRANSFORMERS_CACHE=/app/.cache/huggingface

RUN python3 scripts/download_models.py     # Downloads all models AS ROOT
RUN chmod -R a+w /usr/local/lib/python3.11/site-packages/rapidocr/models/  # Write access for appuser

RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser                                # Switch to non-root AFTER downloads
```

> The key insight: models must be downloaded **before** `USER appuser` because the `site-packages` directory is only writable by root.

---

## 🚀 Clone & Run — Step-by-Step

### Step 1 — Prerequisites

Make sure you have these installed:

- **Docker Desktop** (Windows/Mac) or **Docker Engine + Compose** (Linux)
  - Download: https://www.docker.com/products/docker-desktop/
  - Verify: `docker --version` and `docker compose version`
- **Git**
  - Verify: `git --version`

**Windows extra step:** Enable WSL 2 backend in Docker Desktop → Settings → General → "Use the WSL 2 based engine".

### Step 2 — Clone the repository

```bash
git clone <your-repo-url> invoice-platform
cd invoice-platform
```

### Step 3 — (Optional) Configure Docker memory

**Windows / Mac — Docker Desktop:**
1. Open Docker Desktop
2. Go to **Settings → Resources → Memory**
3. Set to **6 GB minimum** (8 GB recommended)
4. Click **Apply & Restart**

**Linux:** Docker uses host memory directly — no configuration needed.

### Step 4 — Build and start all services

```bash
docker compose up --build
```

You will see build output like this:

```
[+] Building ...
 => [builder 5/6] RUN pip install torch ...         ← ~5–8 min
 => [stage-1 6/8] RUN python3 scripts/download...   ← Downloading GLiNER + RapidOCR
 => exporting to image
[+] Running ...
 ✔ Container invoice_db      Started
 ✔ Container invoice_app     Started
 ✔ Container invoice_pgadmin Started
```

Wait until you see:
```
invoice_app | You can now view your Streamlit app in your browser.
invoice_app | Local URL: http://localhost:8501
```

### Step 5 — Open the app

Navigate to: **http://localhost:8501**

### Step 6 — Upload your first invoice

1. Click **📤 Upload Invoice** in the sidebar
2. Drag & drop a PDF invoice into the upload area
3. Click **🚀 Process Invoice**
4. Wait 10–60 seconds (depends on hardware; see estimates above)
5. Review the extracted data preview
6. Go to **📊 Dashboard** to see analytics

### Running in detached mode (background)

```bash
# Start in background
docker compose up --build -d

# Check status
docker compose ps

# View live logs
docker compose logs -f app

# Stop everything
docker compose down
```

### Rebuilding after code changes

```bash
# Code-only change (fast, ~30 sec — models are cached)
docker compose up --build

# Full clean rebuild (redownloads everything — use rarely)
docker compose down --volumes
docker compose build --no-cache
docker compose up
```

---

## 🌐 Access Points

| Service | URL | Credentials |
|---------|-----|-------------|
| **Streamlit App** | http://localhost:8501 | None required |
| **pgAdmin (DB UI)** | http://localhost:5050 | Email: `admin@invoice.example` / Pass: `admin123` |
| **PostgreSQL (direct)** | `localhost:5433` | User: `invoiceuser` / Pass: `invoicepass` / DB: `invoicedb` |

### Connect pgAdmin to the database

1. Open http://localhost:5050
2. Right-click **Servers → Register → Server**
3. **General tab** → Name: `Invoice DB`
4. **Connection tab:**
   - Host: `db` (Docker internal hostname)
   - Port: `5432`
   - Database: `invoicedb`
   - Username: `invoiceuser`
   - Password: `invoicepass`
5. Click **Save**

---

## 📂 Project Structure

```
invoice-platform/
├── app/
│   ├── main.py                          # Streamlit entry point + global CSS
│   ├── config/
│   │   └── settings.py                  # Pydantic settings (env vars)
│   ├── database/
│   │   └── connection.py                # SQLAlchemy engine + session factory
│   ├── models/
│   │   └── orm_models.py                # 5 SQLAlchemy ORM models
│   ├── parsers/
│   │   └── docling_parser.py            # PDF/image parsing via Docling
│   ├── extractors/
│   │   └── gliner_extractor.py          # GLiNER entity extraction (singleton)
│   ├── services/
│   │   ├── pipeline.py                  # Orchestrates full parse→extract→store
│   │   ├── structurer.py                # Converts entities to structured JSON
│   │   └── file_handler.py              # File save/management
│   ├── repositories/
│   │   ├── invoice_repo.py              # Invoice CRUD + vendor upsert
│   │   ├── vendor_repo.py               # Vendor queries
│   │   └── log_repo.py                  # Processing log writes + stats
│   ├── charts/
│   │   ├── spend_charts.py              # Vendor spend charts (3)
│   │   ├── trend_charts.py              # Time-series charts (3)
│   │   └── quality_charts.py            # Quality/confidence charts (5)
│   └── ui/pages/
│       ├── upload.py                    # Upload & process page
│       ├── dashboard.py                 # Analytics dashboard
│       ├── explorer.py                  # Invoice browse/search
│       ├── viewer.py                    # Single invoice detail view
│       └── logs.py                      # Processing audit logs
├── scripts/
│   └── download_models.py               # Pre-downloads GLiNER + RapidOCR at build
├── tests/                               # Unit tests
├── Dockerfile                           # Multi-stage CPU build
├── docker-compose.yml                   # 3-service stack
├── requirements.txt                     # Python dependencies
└── .env                                 # Environment variables (create from below)
```

---

## 🗄️ Database Schema

```
vendors               invoices                  invoice_line_items
──────────            ────────────────          ──────────────────
id (PK)               id (PK)                   id (PK)
name (unique)         vendor_id (FK→vendors)    invoice_id (FK)
tax_id                invoice_number            description
address               invoice_date              quantity
iban                  due_date                  unit
created_at            currency                  unit_price
updated_at            total_amount              net_worth
                      tax_amount                vat_rate
                      subtotal                  gross_worth
                      payment_terms             created_at
                      po_number
                      status
                      file_path
                      file_name
                      created_at

extraction_results            processing_logs
──────────────────            ───────────────
id (PK)                       id (PK)
invoice_id (FK, unique)       invoice_id (FK)
raw_markdown                  file_name
raw_entities_json (JSONB)     stage  [upload|parsing|extraction|storage|complete]
structured_json (JSONB)       status [started|success|failed]
confidence_scores (JSONB)     message
missing_fields (TEXT[])       duration_ms
quality_score                 created_at
created_at
```

---

## ⚙️ Configuration

All settings are controlled via environment variables in `docker-compose.yml` or a `.env` file:

```bash
# Database
DATABASE_URL=postgresql://invoiceuser:invoicepass@db:5432/invoicedb

# ML Model
GLINER_MODEL=urchade/gliner_medium-v2.1

# File storage
UPLOAD_DIR=/app/uploads

# Logging
LOG_LEVEL=INFO          # DEBUG | INFO | WARNING | ERROR

# HuggingFace model cache (set in Dockerfile)
HF_HOME=/app/.cache/huggingface
```

---

## 🐛 Troubleshooting

### Build fails / hangs during model download

```bash
# Check internet connectivity inside Docker
docker run --rm python:3.11-slim curl -I https://huggingface.co

# If behind a proxy, set in docker-compose.yml under app.environment:
HTTP_PROXY: "http://your-proxy:port"
HTTPS_PROXY: "http://your-proxy:port"
```

### App crashes with "Killed" or "Out of memory"

→ Docker Desktop memory limit is too low.  
→ Go to Docker Desktop → Settings → Resources → Memory → set to **6 GB+**

### `Permission denied: /usr/local/lib/.../rapidocr/models/`

→ This is fixed in the current Dockerfile via `chmod -R a+w`.  
→ If you see it on an older build: `docker compose build --no-cache`

### Port already in use

```bash
# Change ports in docker-compose.yml:
# "8502:8501"  ← change left side only
# "5434:5432"
# "5051:80"
```

### Database not ready / connection refused

```bash
# Wait for health check, then check status
docker compose ps
# Should show: invoice_db   healthy

# View DB logs
docker compose logs db
```

### Check application logs

```bash
# Live logs
docker compose logs -f app

# Last 100 lines
docker compose logs app --tail 100

# Specific container
docker logs invoice_app --tail 50
```

### Full reset (wipe all data and rebuild)

```bash
docker compose down --volumes    # removes containers + postgres data
docker compose build --no-cache  # full clean rebuild
docker compose up
```

---

## 📊 Dashboard Charts

**Spend Analysis**
- 💰 Total Spend by Vendor (horizontal bar)
- 📊 Invoice Volume by Vendor (donut pie)

**Trends**
- 📈 Monthly Invoice Volume & Spend (dual-axis bar + line)
- 📊 Cumulative Spend Over Time (area chart)
- 📅 Daily Processing Volume (bar)

**Quality Metrics**
- ✅ Processing Success Rate (pie)
- 🎯 Average Quality Score (gauge)
- 📉 Field Confidence Scores (multi-field)
- ⚠️ Missing Fields Analysis (bar)

**Distribution**
- 📦 Invoice Amount Distribution (box plot)

---

## 🔮 Roadmap

- [ ] Async processing with Celery + Redis (non-blocking uploads)
- [ ] Batch upload (multiple invoices at once)
- [ ] User authentication (streamlit-authenticator)
- [ ] GPU acceleration (CUDA Docker image variant)
- [ ] Export to PDF / Excel reports
- [ ] REST API endpoint for programmatic invoice submission
- [ ] Email/webhook notifications on processing completion

---

## 🔭 Future: LLM & Vision Model Upgrades

> The current pipeline uses **GLiNER** (a lightweight zero-shot NER model) which works well for structured, text-based invoices. However, real-world invoices come in hundreds of layouts — handwritten, scanned, multi-language, image-heavy, or in completely non-standard formats.
>
> The architecture is intentionally designed so the extraction layer (`app/extractors/`) can be **swapped out or extended** without changing the pipeline, database, or UI.

### 🧠 Planned AI upgrades

| Upgrade | Model / Technology | Benefit |
|---------|-------------------|---------|
| **Multimodal Vision Extraction** | GPT-4o Vision, Gemini 1.5 Pro, Claude 3.5 Sonnet | Understands scanned/image invoices directly — no OCR step needed |
| **Local Vision LLM** | LLaVA 1.6, Qwen-VL, MiniCPM-V (fully offline) | Vision extraction without sending data to external APIs |
| **Large Language Model extraction** | LLaMA 3.1, Mistral 7B, Phi-3 (via Ollama) | Replace GLiNER with a general-purpose LLM for higher accuracy on unusual invoice formats |
| **Structured output LLMs** | GPT-4o with JSON mode, Instructor + any model | Force-structured JSON output from LLMs — cleaner field extraction |
| **Better OCR** | Surya, Marker, Tesseract 5 | Improved text extraction from low-quality scans |
| **Document foundation models** | LayoutLMv3, UDOP, Donut | Understand document layout + content jointly |

### 📐 How the swap would work

The extraction layer is a single class in `app/extractors/gliner_extractor.py`. Swapping to an LLM requires only implementing the same interface:

```python
# Current: GLiNER-based extractor
class GLiNERExtractor:
    def extract(self, markdown_text: str) -> dict:
        ...

# Future: LLM-based extractor (same interface, drop-in replacement)
class LLMExtractor:
    def extract(self, markdown_text: str, image_path: str = None) -> dict:
        # Call GPT-4o / LLaMA3 / Gemini etc.
        # Return same dict structure
        ...
```

The pipeline, structurer, database, and all 5 UI pages remain **100% unchanged**.

### 🌐 Why this matters

| Invoice Type | Current (GLiNER) | Future (Vision LLM) |
|-------------|-----------------|---------------------|
| Clean structured PDF | ✅ Works well | ✅ Works well |
| Scanned / low quality | ⚠️ Depends on OCR | ✅ Native understanding |
| Handwritten | ❌ Fails | ✅ Handles naturally |
| Non-English (Hindi, Arabic, Chinese) | ❌ Limited | ✅ Multilingual |
| Non-standard layout | ⚠️ Misses fields | ✅ Adapts to any layout |
| Tables with merged cells | ⚠️ Partial | ✅ Visual layout awareness |

> 💡 **The goal**: swap one extractor class → support any invoice from any country, in any language, in any format — with zero changes to the rest of the platform.

---

## 🤖 Future: Smarter Extraction with LLMs & Vision Models

The current pipeline uses **GLiNER** (a lightweight zero-shot NER model) combined with **Docling** for layout parsing. This works well for structured invoices with consistent formatting, but has limitations on:

- Invoices with unusual layouts or heavy design elements
- Handwritten or partially handwritten documents
- Non-standard section headers or multi-language invoices
- Complex nested tables or merged cells

### Drop-in upgrade path

The architecture is designed to make swapping the extraction layer straightforward. The `GLiNERExtractor` in `app/extractors/gliner_extractor.py` can be replaced with any model that returns the same entity dict format — no changes to the pipeline, structurer, or database layer are required.

### Recommended upgrades by capability level

| Model | Capability | Best For | Notes |
|-------|-----------|----------|-------|
| **GPT-4o / GPT-4 Vision** | Multimodal (text + image) | Any invoice, any language, any layout | API cost per invoice; needs `OPENAI_API_KEY` |
| **Claude 3.5 Sonnet** | Multimodal | Complex layouts, scanned PDFs | Excellent at structured JSON output |
| **Google Gemini 1.5 Pro** | Multimodal + long context | Multi-page invoice packets | Handles 1M token context window |
| **Qwen2-VL / InternVL2** | Open-source vision LLM | Self-hosted, no API cost | Runs on GPU (8–24 GB VRAM) |
| **LLaMA 3.2 Vision (11B)** | Open-source multimodal | Privacy-sensitive deployments | Runs locally via Ollama |
| **Mistral OCR** | Document-native OCR+LLM | Scanned and image-only invoices | Purpose-built for documents |
| **donut-base-finetuned** | Document understanding | High-volume batch processing | No OCR step needed |

### How to integrate an LLM extractor

1. Create `app/extractors/llm_extractor.py` implementing the same interface:

```python
class LLMExtractor:
    def extract(self, markdown_text: str) -> dict:
        # Call your LLM API / local model
        # Return same structure as GLiNERExtractor.extract()
        return {
            "meta_entities": [...],
            "seller_entities": [...],
            "client_entities": [...],
            "items_raw": "...",
            "summary_raw": "...",
            "confidence_scores": {...}
        }
```

2. Swap it in `app/services/pipeline.py`:

```python
# from app.extractors.gliner_extractor import GLiNERExtractor
from app.extractors.llm_extractor import LLMExtractor

self.extractor = LLMExtractor()
```

3. For vision models, pass the **raw PDF page image** instead of markdown — update `DoclingParser` to also return rendered page images alongside the markdown.

### Vision model advantage

Vision LLMs (GPT-4o, Claude, Gemini) can process the **invoice image directly** without a separate OCR/parsing step — they read the layout, understand context, and extract data all in one pass. This dramatically improves accuracy on:
- Logos that contain vendor names
- Watermarks with payment terms
- Stamps and handwritten annotations
- Tables rendered as images

> 💡 **Recommendation for production:** Use GLiNER for high-volume, cost-sensitive processing. Switch to GPT-4o or Claude 3.5 for critical invoices or when extraction quality needs to exceed 95%.

---

## 🏗️ Built With

| Technology | Role |
|-----------|------|
| [Docling](https://github.com/DS4SD/docling) | Document layout parsing + OCR |
| [GLiNER](https://github.com/urchade/GLiNER) | Zero-shot Named Entity Recognition |
| [RapidOCR](https://github.com/RapidAI/RapidOCR) | Fast OCR engine (used by Docling) |
| [Streamlit](https://streamlit.io) | Web UI framework |
| [Plotly](https://plotly.com/python/) | Interactive charts |
| [PostgreSQL](https://www.postgresql.org) | Relational database |
| [SQLAlchemy](https://www.sqlalchemy.org) | Python ORM |
| [Docker](https://www.docker.com) | Containerisation |
| [pgAdmin 4](https://www.pgadmin.org) | Database administration UI |

---

**Status:** ✅ Production-ready | 🐳 Fully Dockerised | 🤖 Models pre-cached | 📊 11 charts | 5 pages

