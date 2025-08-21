FROM mcr.microsoft.com/playwright/python:v1.46.0-jammy

# Use root to install extra packages, then drop back to pwuser
USER root

RUN apt-get update \
  && apt-get install -y --no-install-recommends xvfb \
  && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy source into image
COPY . /app

# Install Python deps not already in the base image
# Playwright (python + browsers) already included; install pyktok.
RUN pip install --no-cache-dir -U pip setuptools wheel \
  && pip install --no-cache-dir pyktok

# Recommended for Chromium in Docker to avoid small /dev/shm
# You can also run the container with --ipc=host instead of this env.
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
    PYTHONUNBUFFERED=1

# Drop privileges
USER pwuser

# Default command uses a virtual framebuffer so headful code works server-side
CMD ["xvfb-run", "-a", "python", "testplay.py"]

