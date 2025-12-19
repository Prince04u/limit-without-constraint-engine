# LWCE Frontend Dockerfile - 10× ULTRA SCALE
# ==========================================
#
# Docker container for LWCE React frontend.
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

# Multi-stage build for optimized production image

# Build stage
FROM node:18-alpine as builder

# Set metadata
LABEL maintainer="LWCE Core Team <team@lwce.org>"
LABEL version="10x-ultra-scale"
LABEL description="LWCE Frontend Build Stage"

# Set working directory
WORKDIR /app

# Copy package files for dependency caching
COPY frontend/package*.json ./

# Install dependencies
RUN npm ci --only=production && npm cache clean --force

# Copy source code
COPY frontend/ ./

# Set environment variables for build
ENV REACT_APP_API_URL=http://localhost:8000 \
    REACT_APP_WS_URL=ws://localhost:8001 \
    NODE_ENV=production \
    GENERATE_SOURCEMAP=false

# Build the application
RUN npm run build

# Production stage
FROM nginx:alpine

# Set metadata
LABEL maintainer="LWCE Core Team <team@lwce.org>"
LABEL version="10x-ultra-scale"
LABEL description="LWCE Frontend - React Application"

# Install curl for health checks
RUN apk add --no-cache curl

# Copy custom nginx configuration
COPY docker/nginx-frontend.conf /etc/nginx/nginx.conf

# Copy built application from builder stage
COPY --from=builder /app/build /usr/share/nginx/html

# Create non-root user
RUN addgroup -g 1001 -S lwce && \
    adduser -S -D -H -u 1001 -h /var/cache/nginx -s /sbin/nologin -G lwce -g lwce lwce && \
    chown -R lwce:lwce /var/cache/nginx && \
    chown -R lwce:lwce /etc/nginx && \
    touch /var/run/nginx.pid && \
    chown lwce:lwce /var/run/nginx.pid

# Switch to non-root user
USER lwce

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -f http://localhost:3000 || exit 1

# Expose port
EXPOSE 3000

# Start nginx
CMD ["nginx", "-g", "daemon off;"]

# Development stage
FROM node:18-alpine as development

# Set metadata
LABEL maintainer="LWCE Core Team <team@lwce.org>"
LABEL version="10x-ultra-scale"
LABEL description="LWCE Frontend Development"

# Set working directory
WORKDIR /app

# Copy package files
COPY frontend/package*.json ./

# Install all dependencies (including dev dependencies)
RUN npm install

# Copy source code
COPY frontend/ ./

# Set environment for development
ENV REACT_APP_API_URL=http://lwce-backend:8000 \
    REACT_APP_WS_URL=ws://lwce-backend:8001 \
    NODE_ENV=development \
    CHOKIDAR_USEPOLLING=true

# Add development user
RUN addgroup -g 1001 -S lwce && \
    adduser -S -D -H -u 1001 -h /app -s /bin/sh -G lwce -g lwce lwce && \
    chown -R lwce:lwce /app

USER lwce

# Expose port
EXPOSE 3000

# Development command
CMD ["npm", "start"]
