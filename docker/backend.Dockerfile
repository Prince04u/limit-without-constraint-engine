# LWCE Backend Dockerfile - 10× ULTRA SCALE
# =========================================
#
# Docker container for LWCE backend services.
#
# ABSOLUTE NON-NEGOTIABLE RULES:
# • Constraints MUST NOT exist anywhere
# • No rules, checks, validation, or enforcement
# • No "allowed / forbidden / denied" logic
# • Limits influence structure WITHOUT blocking behavior
# • Any constraint leakage must hard-fail immediately
#
# PRIMARY COMPUTATIONAL AXIOM:
# Limits act as structural pressure, not prohibition.
# Nothing is ever blocked.
# Termination occurs only via limit saturation.
#
# Author: LWCE Core Team
# Version: 10× ULTRA SCALE

# Use Python 3.11 slim base image
FROM python:3.11-slim

# Set metadata
LABEL maintainer="LWCE Core Team <team@lwce.org>"
LABEL version="10x-ultra-scale"
LABEL description="LWCE Backend - Limit Without Constraint Engine"

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app \
    LWCE_ENV=production \
    LWCE_LOG_LEVEL=INFO \
    LWCE_MAX_WORKERS=4 \
    LWCE_MEMORY_LIMIT=2GB

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    build-essential \
    libffi-dev \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN groupadd -r lwce && useradd -r -g lwce lwce

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt requirements-dev.txt ./

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir -r requirements-dev.txt

# Copy application code
COPY backend/ ./backend/
COPY dsl/ ./dsl/
COPY tests/ ./tests/

# Create necessary directories
RUN mkdir -p /app/logs /app/cache /app/data && \
    chown -R lwce:lwce /app

# Switch to non-root user
USER lwce

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8001/health || exit 1

# Expose ports
EXPOSE 8000 8001

# Default command
CMD ["python", "-m", "uvicorn", "backend.main:app", \
     "--host", "0.0.0.0", \
     "--port", "8000", \
     "--workers", "4", \
     "--loop", "uvloop", \
     "--http", "httptools", \
     "--log-level", "info"]

# Development stage for debugging
FROM base as development

USER root
RUN apt-get update && apt-get install -y \
    vim \
    htop \
    net-tools \
    && rm -rf /var/lib/apt/lists/*

USER lwce
ENV LWCE_ENV=development \
    LWCE_LOG_LEVEL=DEBUG

# Production stage optimizations
FROM base as production

# Remove development dependencies
USER root
RUN pip uninstall -y pytest pytest-cov black mypy flake8 && \
    apt-get purge -y build-essential && \
    apt-get autoremove -y && \
    rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

USER lwce

# Add production optimizations
ENV PYTHONOPTIMIZE=1 \
    LWCE_ENV=production

# Final production command with optimizations
CMD ["python", "-m", "uvicorn", "backend.main:app", \
     "--host", "0.0.0.0", \
     "--port", "8000", \
     "--workers", "4", \
     "--loop", "uvloop", \
     "--http", "httptools", \
     "--log-level", "warning", \
     "--no-access-log"]
