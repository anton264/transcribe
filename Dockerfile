# ── Base image with CUDA support for GPU transcription ────────────────────────
# CTranslate2 (faster-whisper) pip wheels are built against CUDA 12 + cuDNN 9.
FROM docker.io/nvidia/cuda:12.8.1-cudnn-runtime-ubuntu24.04

# Avoid interactive prompts during package installation
ENV DEBIAN_FRONTEND=noninteractive

# ── System dependencies ──────────────────────────────────────────────────────
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 \
    python3-pip \
    python-is-python3 \
    ffmpeg \
    curl \
    pandoc \
    texlive-latex-recommended \
    texlive-latex-extra \
    texlive-fonts-recommended \
    texlive-fonts-extra \
    texlive-xetex \
    lmodern \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# ── Install Eisvogel pandoc LaTeX template ───────────────────────────────────
RUN mkdir -p /usr/share/pandoc/data/templates \
    && curl -fsSL -L https://github.com/Wandmalfarbe/pandoc-latex-template/releases/download/v3.4.0/Eisvogel-3.4.0.tar.gz \
       | tar xz --strip-components=1 -C /usr/share/pandoc/data/templates/ Eisvogel-3.4.0/eisvogel.latex

# ── Working directory ────────────────────────────────────────────────────────
WORKDIR /app

# ── Python dependencies ─────────────────────────────────────────────────────
COPY requirements.txt .
RUN pip install --break-system-packages --no-cache-dir flask -r requirements.txt

# ── Application code ────────────────────────────────────────────────────────
COPY . .

# ── Create runtime directories ──────────────────────────────────────────────
RUN mkdir -p uploads outputs cache

# ── Expose the Flask port ────────────────────────────────────────────────────
EXPOSE 5001

# ── Run the app ──────────────────────────────────────────────────────────────
CMD ["python", "app.py"]
