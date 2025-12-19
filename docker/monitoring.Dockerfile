# LWCE Monitoring Dockerfile - 10× ULTRA SCALE
# =============================================
#
# Docker container for LWCE monitoring stack (Prometheus + Grafana).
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

FROM prom/prometheus:latest

# Set metadata
LABEL maintainer="LWCE Core Team <team@lwce.org>"
LABEL version="10x-ultra-scale"
LABEL description="LWCE Monitoring - Prometheus + Grafana"

# Copy Prometheus configuration
COPY monitoring/prometheus.yml /etc/prometheus/prometheus.yml

# Expose Prometheus port
EXPOSE 9090

# Default command
CMD ["--config.file=/etc/prometheus/prometheus.yml", \
     "--storage.tsdb.path=/prometheus", \
     "--web.console.libraries=/etc/prometheus/console_libraries", \
     "--web.console.templates=/etc/prometheus/consoles", \
     "--storage.tsdb.retention.time=200h", \
     "--web.enable-lifecycle"]

# Grafana stage
FROM grafana/grafana:latest as grafana

# Copy Grafana configuration
COPY monitoring/grafana.ini /etc/grafana/grafana.ini
COPY monitoring/dashboards/ /var/lib/grafana/dashboards/
COPY monitoring/provisioning/ /etc/grafana/provisioning/

# Expose Grafana port
EXPOSE 3000

# Set Grafana environment
ENV GF_SECURITY_ADMIN_PASSWORD=lwce_admin \
    GF_USERS_ALLOW_SIGN_UP=false \
    GF_INSTALL_PLUGINS=grafana-piechart-panel,grafana-worldmap-panel

# Final combined image with both services
FROM alpine:latest

# Install necessary packages
RUN apk add --no-cache \
    supervisor \
    curl \
    && rm -rf /var/cache/apk/*

# Create directories
RUN mkdir -p /etc/supervisor.d /prometheus /var/lib/grafana

# Copy Prometheus from first stage
COPY --from=0 /bin/prometheus /usr/local/bin/prometheus
COPY --from=0 /bin/promtool /usr/local/bin/promtool
COPY --from=0 /etc/prometheus /etc/prometheus
COPY monitoring/prometheus.yml /etc/prometheus/prometheus.yml

# Copy Grafana from second stage
COPY --from=grafana /usr/share/grafana /usr/share/grafana
COPY --from=grafana /etc/grafana /etc/grafana
COPY --from=grafana /run.sh /run-grafana.sh
COPY monitoring/grafana.ini /etc/grafana/grafana.ini

# Copy supervisor configuration
COPY docker/supervisord.conf /etc/supervisord.conf

# Create non-root user
RUN addgroup -g 1001 -S lwce && \
    adduser -S -D -H -u 1001 -h /var/lib/grafana -s /sbin/nologin -G lwce -g lwce lwce && \
    chown -R lwce:lwce /prometheus /var/lib/grafana /etc/prometheus /etc/grafana

USER lwce

# Expose ports
EXPOSE 9090 3000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:9090/-/healthy && curl -f http://localhost:3000/api/health || exit 1

# Start supervisor
CMD ["/usr/bin/supervisord", "-c", "/etc/supervisord.conf"]
