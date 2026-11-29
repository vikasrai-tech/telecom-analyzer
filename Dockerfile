# ── Stage 1: Python dependencies ─────────────────────────────────────────────
FROM python:3.11-slim AS builder

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpcap-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build

# Install torch CPU-only first (avoids the huge CUDA build)
RUN pip install --no-cache-dir \
    torch==2.5.1+cpu \
    torchvision==0.20.1+cpu \
    --index-url https://download.pytorch.org/whl/cpu

# Install remaining requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Pre-download TimesFM model weights (avoids cold-start HuggingFace hit)
COPY scripts/prefetch_models.py .
RUN python prefetch_models.py


# ── Stage 2: Runtime image ────────────────────────────────────────────────────
FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

# tshark for pyshark PCAP parsing
RUN echo "wireshark-common wireshark-common/install-setuid boolean false" \
        | debconf-set-selections && \
    apt-get update && apt-get install -y --no-install-recommends \
    tshark \
    libpcap0.8 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy installed packages + cached model weights from builder
COPY --from=builder /usr/local/lib/python3.11 /usr/local/lib/python3.11
COPY --from=builder /usr/local/bin              /usr/local/bin
COPY --from=builder /root/.cache                /root/.cache

WORKDIR /app

COPY src/        ./src/
COPY data/       ./data/
COPY scripts/    ./scripts/
COPY .streamlit/ ./.streamlit/

EXPOSE 8000
EXPOSE 8501

HEALTHCHECK --interval=30s --timeout=10s --start-period=90s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
