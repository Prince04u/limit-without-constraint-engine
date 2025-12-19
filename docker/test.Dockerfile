# LWCE Test Runner Dockerfile - 10× ULTRA SCALE
# ==============================================
#
# Docker container for LWCE testing infrastructure.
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
LABEL description="LWCE Test Runner"

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app \
    LWCE_ENV=testing \
    LWCE_TEST_MODE=true \
    LWCE_TEST_PARALLEL=4 \
    LWCE_COVERAGE_MIN=80

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    git \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN groupadd -r lwce && useradd -r -g lwce lwce

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt requirements-dev.txt tests/requirements.txt ./

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir -r requirements-dev.txt && \
    pip install --no-cache-dir -r tests/requirements.txt

# Copy all source code for testing
COPY . .

# Create test results directory
RUN mkdir -p /app/test-results && \
    chown -R lwce:lwce /app

# Switch to non-root user
USER lwce

# Default command - run full test suite
CMD ["python", "tests/run_tests.py", "--validate-freedom", "--report", "test-results/report.html"]

# CI mode for automated testing
FROM base as ci

ENV LWCE_CI=true \
    LWCE_TEST_PARALLEL=8

CMD ["python", "tests/run_tests.py", "--validate-freedom", "--no-coverage"]

# Development testing mode
FROM base as development

ENV LWCE_ENV=development \
    LWCE_TEST_PARALLEL=2

# Keep development dependencies for debugging
USER root
RUN apt-get update && apt-get install -y \
    vim \
    htop \
    && rm -rf /var/lib/apt/lists/*
USER lwce

CMD ["python", "tests/run_tests.py", "--verbose"]
