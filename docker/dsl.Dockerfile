# LWCE DSL Compiler Dockerfile - 10× ULTRA SCALE
# ===============================================
#
# Docker container for LWCE DSL compiler service.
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

FROM python:3.11-slim

# Set metadata
LABEL maintainer="LWCE Core Team <team@lwce.org>"
LABEL version="10x-ultra-scale"
LABEL description="LWCE DSL Compiler Service"

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app \
    LWCE_ENV=production \
    LWCE_DSL_CACHE_SIZE=100MB

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN groupadd -r lwce && useradd -r -g lwce lwce

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt ./

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy DSL source code
COPY dsl/ ./dsl/

# Create cache directory
RUN mkdir -p /app/cache && \
    chown -R lwce:lwce /app

# Switch to non-root user
USER lwce

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -f http://localhost:8002/health || exit 1

# Expose port
EXPOSE 8002

# Default command
CMD ["python", "-m", "uvicorn", "dsl.compiler_service:app", \
     "--host", "0.0.0.0", \
     "--port", "8002", \
     "--workers", "2", \
     "--loop", "uvloop", \
     "--log-level", "info"]
