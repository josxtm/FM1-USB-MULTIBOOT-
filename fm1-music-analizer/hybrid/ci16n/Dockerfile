FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg libsndfile1 && rm -rf /var/lib/apt/lists/*
COPY fm1-music-analizer/hybrid/requirements-dettato-lock.txt /tmp/dettato.txt
COPY fm1-music-analizer/hybrid/requirements-qa-lock.txt /tmp/qa.txt
RUN pip install --no-cache-dir 'torch==2.6.0' --index-url https://download.pytorch.org/whl/cpu && \
    pip install --no-cache-dir --no-deps -r /tmp/dettato.txt -r /tmp/qa.txt
ENV OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1
WORKDIR /src
