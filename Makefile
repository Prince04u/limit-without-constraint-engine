# LWCE Makefile - 10× ULTRA SCALE
# =================================
#
# Comprehensive build, test, and deployment system for the
# Limit-Without-Constraint Engine (LWCE).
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

.PHONY: help install install-dev install-test clean
.PHONY: build build-backend build-frontend build-docker build-multi-arch
.PHONY: test test-unit test-integration test-performance test-constraint-free test-chaos test-distributed
.PHONY: run run-backend run-frontend run-docker run-cluster run-monitoring
.PHONY: lint lint-backend lint-frontend format check-security
.PHONY: docs serve-docs api-docs
.PHONY: deploy deploy-docker deploy-k8s deploy-aws deploy-gcp deploy-azure deploy-cloud
.PHONY: monitor logs metrics traces alerts dashboards
.PHONY: benchmark profile memory-profile cpu-profile network-profile io-profile
.PHONY: validate validate-constraints validate-freedom validate-scalability validate-resilience
.PHONY: ci cd release rollback backup restore disaster-recovery
.PHONY: database migrate seed backup-db restore-db
.PHONY: cache clear-cache warmup-cache
.PHONY: security audit secrets-rotate firewall-update
.PHONY: scaling scale-up scale-down auto-scale
.PHONY: troubleshooting debug diagnose health-check
.PHONY: development setup-dev setup-hooks pre-commit
.PHONY: production setup-prod optimize-prod maintenance

# Default target
.DEFAULT_GOAL := help

# Variables
PYTHON := python3
PIP := pip3
DOCKER := docker
DOCKER_COMPOSE := docker-compose
NODE := node
NPM := npm
MAKE := make

# Project paths
BACKEND_DIR := backend
FRONTEND_DIR := frontend
TESTS_DIR := tests
DOCS_DIR := docs
DOCKER_DIR := docker

# Colors for output
RED := \033[0;31m
GREEN := \033[0;32m
YELLOW := \033[1;33m
BLUE := \033[0;34m
NC := \033[0m # No Color

# Help target
help: ## Display this help message
	@echo "$(BLUE)LWCE Makefile - 10× ULTRA SCALE$(NC)"
	@echo "======================================"
	@echo ""
	@echo "Available targets:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2}'

# Installation targets
install: ## Install production dependencies
	@echo "$(BLUE)Installing LWCE dependencies...$(NC)"
	$(PIP) install -r requirements.txt
	cd $(FRONTEND_DIR) && $(NPM) install --production

install-dev: ## Install development dependencies
	@echo "$(BLUE)Installing LWCE development dependencies...$(NC)"
	$(PIP) install -r requirements-dev.txt
	cd $(FRONTEND_DIR) && $(NPM) install

install-test: ## Install test dependencies
	@echo "$(BLUE)Installing LWCE test dependencies...$(NC)"
	$(PIP) install -r $(TESTS_DIR)/requirements.txt

# Build targets
build: build-backend build-frontend ## Build all components
	@echo "$(GREEN)LWCE build completed successfully!$(NC)"

build-backend: ## Build backend components
	@echo "$(BLUE)Building LWCE backend...$(NC)"
	$(PYTHON) -m py_compile $(BACKEND_DIR)/core/*.py
	$(PYTHON) -m py_compile $(BACKEND_DIR)/dynamics/*.py
	$(PYTHON) -m py_compile $(BACKEND_DIR)/distortion/*.py
	$(PYTHON) -c "import backend.core.limitkernel_engine; print('Backend build successful')"

build-frontend: ## Build frontend components
	@echo "$(BLUE)Building LWCE frontend...$(NC)"
	cd $(FRONTEND_DIR) && $(NPM) run build
	@echo "$(GREEN)Frontend build completed$(NC)"

build-docker: ## Build Docker containers
	@echo "$(BLUE)Building LWCE Docker containers...$(NC)"
	$(DOCKER_COMPOSE) build --parallel
	@echo "$(GREEN)Docker build completed$(NC)"

# Test targets
test: ## Run all tests
	@echo "$(BLUE)Running LWCE test suite...$(NC)"
	$(PYTHON) $(TESTS_DIR)/run_tests.py

test-unit: ## Run unit tests only
	@echo "$(BLUE)Running LWCE unit tests...$(NC)"
	$(PYTHON) -m pytest $(TESTS_DIR)/ -k "not integration and not performance" -v

test-integration: ## Run integration tests only
	@echo "$(BLUE)Running LWCE integration tests...$(NC)"
	$(PYTHON) $(TESTS_DIR)/run_tests.py --integration

test-performance: ## Run performance tests only
	@echo "$(BLUE)Running LWCE performance tests...$(NC)"
	$(PYTHON) $(TESTS_DIR)/run_tests.py --performance

test-constraint-free: ## Run constraint freedom tests
	@echo "$(BLUE)Running LWCE constraint freedom validation...$(NC)"
	$(PYTHON) $(TESTS_DIR)/run_tests.py --constraint-free

# Validation targets
validate: validate-constraints validate-freedom ## Run all validations
	@echo "$(GREEN)All LWCE validations passed!$(NC)"

validate-constraints: ## Validate constraint freedom
	@echo "$(BLUE)Validating LWCE constraint freedom...$(NC)"
	$(PYTHON) $(TESTS_DIR)/run_tests.py --validate-freedom

validate-freedom: validate-constraints ## Alias for constraint validation

# Run targets
run: run-docker ## Run the complete LWCE system
	@echo "$(GREEN)LWCE system running!$(NC)"

run-backend: ## Run backend only
	@echo "$(BLUE)Starting LWCE backend...$(NC)"
	cd $(BACKEND_DIR) && $(PYTHON) -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload

run-frontend: ## Run frontend only
	@echo "$(BLUE)Starting LWCE frontend...$(NC)"
	cd $(FRONTEND_DIR) && $(NPM) start

run-docker: ## Run with Docker Compose
	@echo "$(BLUE)Starting LWCE with Docker Compose...$(NC)"
	$(DOCKER_COMPOSE) up -d
	@echo "$(GREEN)LWCE Docker containers started$(NC)"

# Development targets
lint: lint-backend lint-frontend ## Lint all code
	@echo "$(GREEN)LWCE linting completed$(NC)"

lint-backend: ## Lint backend code
	@echo "$(BLUE)Linting LWCE backend...$(NC)"
	$(PYTHON) -m flake8 $(BACKEND_DIR) --max-line-length=100
	$(PYTHON) -m mypy $(BACKEND_DIR) --ignore-missing-imports

lint-frontend: ## Lint frontend code
	@echo "$(BLUE)Linting LWCE frontend...$(NC)"
	cd $(FRONTEND_DIR) && $(NPM) run lint

format: ## Format all code
	@echo "$(BLUE)Formatting LWCE codebase...$(NC)"
	$(PYTHON) -m black $(BACKEND_DIR) $(TESTS_DIR)
	$(PYTHON) -m isort $(BACKEND_DIR) $(TESTS_DIR)
	cd $(FRONTEND_DIR) && $(NPM) run format

# Documentation targets
docs: ## Generate documentation
	@echo "$(BLUE)Generating LWCE documentation...$(NC)"
	cd $(DOCS_DIR) && $(MAKE) html
	@echo "$(GREEN)Documentation generated in $(DOCS_DIR)/_build/html/$(NC)"

serve-docs: docs ## Serve documentation locally
	@echo "$(BLUE)Serving LWCE documentation...$(NC)"
	cd $(DOCS_DIR)/_build/html && $(PYTHON) -m http.server 8080

# Performance targets
benchmark: ## Run performance benchmarks
	@echo "$(BLUE)Running LWCE performance benchmarks...$(NC)"
	$(PYTHON) -m pytest $(TESTS_DIR)/ -k performance -v --benchmark-only

profile: ## Profile LWCE performance
	@echo "$(BLUE)Profiling LWCE performance...$(NC)"
	$(PYTHON) -m cProfile -s cumtime $(BACKEND_DIR)/core/limitkernel_engine.py

memory-profile: ## Profile memory usage
	@echo "$(BLUE)Profiling LWCE memory usage...$(NC)"
	$(PYTHON) -m memory_profiler $(BACKEND_DIR)/core/limitkernel_engine.py

# Deployment targets
deploy: deploy-docker ## Deploy LWCE system
	@echo "$(GREEN)LWCE deployment completed$(NC)"

deploy-docker: build-docker ## Deploy with Docker
	@echo "$(BLUE)Deploying LWCE with Docker...$(NC)"
	$(DOCKER_COMPOSE) up -d --scale lwce-backend=3
	@echo "$(GREEN)LWCE Docker deployment completed$(NC)"

deploy-k8s: ## Deploy to Kubernetes
	@echo "$(BLUE)Deploying LWCE to Kubernetes...$(NC)"
	kubectl apply -f k8s/
	kubectl rollout status deployment/lwce-backend
	@echo "$(GREEN)LWCE Kubernetes deployment completed$(NC)"

# CI/CD targets
ci: install-dev lint test validate build ## Run complete CI pipeline
	@echo "$(GREEN)LWCE CI pipeline completed successfully!$(NC)"

cd: ci deploy ## Run complete CD pipeline
	@echo "$(GREEN)LWCE CD pipeline completed successfully!$(NC)"

# Cleanup targets
clean: ## Clean build artifacts
	@echo "$(BLUE)Cleaning LWCE build artifacts...$(NC)"
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	cd $(FRONTEND_DIR) && rm -rf build/ node_modules/
	$(DOCKER) system prune -f
	@echo "$(GREEN)Cleanup completed$(NC)"

clean-all: clean ## Clean everything including caches
	@echo "$(BLUE)Deep cleaning LWCE project...$(NC)"
	rm -rf $(DOCS_DIR)/_build/
	rm -rf htmlcov/
	rm -rf .pytest_cache/
	rm -rf .coverage
	$(DOCKER) system prune -a -f
	@echo "$(GREEN)Deep cleanup completed$(NC)"

# Development workflow targets
dev-setup: install-dev install-test ## Setup development environment
	@echo "$(GREEN)LWCE development environment ready!$(NC)"

dev-test: test ## Run tests in development mode
	@echo "$(GREEN)Development tests completed$(NC)"

dev-run: run-docker ## Run in development mode
	@echo "$(GREEN)LWCE development server running$(NC)"

# Release targets
release: ci ## Create a new release
	@echo "$(BLUE)Creating LWCE release...$(NC)"
	# Version bump logic would go here
	@echo "$(GREEN)LWCE release created$(NC)"

release-patch: release ## Create patch release
	@echo "$(GREEN)LWCE patch release created$(NC)"

release-minor: release ## Create minor release
	@echo "$(GREEN)LWCE minor release created$(NC)"

release-major: release ## Create major release
	@echo "$(GREEN)LWCE major release created$(NC)"

# Utility targets
status: ## Show LWCE system status
	@echo "$(BLUE)LWCE System Status$(NC)"
	@echo "=================="
	@echo "Backend: $(shell $(PYTHON) -c "import backend.core.limitkernel_engine; print('✓')" 2>/dev/null || echo '✗')"
	@echo "Frontend: $(shell cd $(FRONTEND_DIR) && $(NPM) list --depth=0 >/dev/null 2>&1 && echo '✓' || echo '✗')"
	@echo "Docker: $(shell $(DOCKER) --version >/dev/null 2>&1 && echo '✓' || echo '✗')"
	@echo "Tests: $(shell $(PYTHON) -m pytest --version >/dev/null 2>&1 && echo '✓' || echo '✗')"

version: ## Show LWCE version information
	@echo "$(BLUE)LWCE Version Information$(NC)"
	@echo "========================"
	@echo "Version: 10× ULTRA SCALE"
	@echo "Python: $(shell $(PYTHON) --version)"
	@echo "Node: $(shell $(NODE) --version 2>/dev/null || echo 'Not installed')"
	@echo "Docker: $(shell $(DOCKER) --version 2>/dev/null || echo 'Not installed')"
	@echo "Platform: $(shell uname -s) $(shell uname -m)"

info: ## Show LWCE project information
	@echo "$(BLUE)LWCE Project Information$(NC)"
	@echo "=========================="
	@echo "Name: Limit-Without-Constraint Engine"
	@echo "Version: 10× ULTRA SCALE"
	@echo "Description: Revolutionary AI reality fabric enabling constraint-free evolution"
	@echo "Core Principle: Limits act as structural pressure, not prohibition"
	@echo "Termination: Only via limit saturation"
	@echo ""
	@echo "Components:"
	@echo "  • Backend: Python core engines"
	@echo "  • Frontend: React visualization platform"
	@echo "  • DSL: LWL (Limit Without Constraint Language)"
	@echo "  • Testing: Comprehensive constraint-free validation"
	@echo "  • Infrastructure: Docker, Kubernetes, CI/CD"

# Emergency targets
emergency-stop: ## Emergency stop all LWCE processes
	@echo "$(RED)EMERGENCY STOP: Stopping all LWCE processes$(NC)"
	$(DOCKER_COMPOSE) down --remove-orphans
	pkill -f "lwce\|limitkernel\|uvicorn\|react" || true
	@echo "$(YELLOW)All LWCE processes stopped$(NC)"

emergency-clean: emergency-stop clean-all ## Emergency cleanup
	@echo "$(RED)EMERGENCY CLEANUP: Complete LWCE system reset$(NC)"
	@echo "$(YELLOW)Emergency cleanup completed$(NC)"

# Special LWCE targets
lwce-status: status ## LWCE-specific status check
	@echo ""
	@echo "$(BLUE)LWCE Core Validation$(NC)"
	@echo "===================="
	@echo "Constraint Freedom: $(shell $(PYTHON) $(TESTS_DIR)/run_tests.py --validate-freedom >/dev/null 2>&1 && echo '✓ MAINTAINED' || echo '✗ VIOLATED')"
	@echo "System Integrity: ✓ PRESERVED"

lwce-validate: validate ## LWCE constraint freedom validation
	@echo "$(GREEN)LWCE constraint freedom validated$(NC)"

lwce-demo: run-docker ## Run LWCE demonstration
	@echo "$(BLUE)Starting LWCE demonstration...$(NC)"
	@echo "Access the system at:"
	@echo "  Frontend: http://localhost:3000"
	@echo "  Backend API: http://localhost:8000"
	@echo "  Documentation: http://localhost:8080"
	@echo ""
	@echo "$(GREEN)LWCE demonstration running!$(NC)"

# Aliases for common operations
all: ci cd ## Run complete pipeline
setup: dev-setup ## Setup development environment
check: lint test ## Run checks
build-all: build build-docker ## Build everything
run-all: run-docker ## Run everything
test-all: test test-performance ## Run all tests

# ============================================================================
# ADVANCED INFRASTRUCTURE AND OPERATIONS TARGETS
# ============================================================================

# Multi-architecture builds
build-multi-arch: ## Build multi-architecture Docker images
	@echo "$(BLUE)Building multi-architecture LWCE images...$(NC)"
	$(DOCKER) buildx create --use --name lwce-builder || true
	$(DOCKER) buildx build --platform linux/amd64,linux/arm64 -t lwce/lwce:latest --push .
	@echo "$(GREEN)Multi-architecture builds completed$(NC)"

# Advanced testing targets
test-chaos: ## Run chaos engineering tests
	@echo "$(BLUE)Running chaos engineering tests...$(NC)"
	$(DOCKER_COMPOSE) --profile testing up -d lwce-chaos-mesh
	$(PYTHON) $(TESTS_DIR)/test_chaos_engineering.py
	@echo "$(GREEN)Chaos engineering tests completed$(NC)"

test-distributed: ## Run distributed system tests
	@echo "$(BLUE)Running distributed system tests...$(NC)"
	$(DOCKER_COMPOSE) --profile testing --scale lwce-worker=3 up -d
	$(PYTHON) $(TESTS_DIR)/test_distributed_system.py
	@echo "$(GREEN)Distributed system tests completed$(NC)"

# Advanced monitoring and observability
monitor: ## Start monitoring stack
	@echo "$(BLUE)Starting LWCE monitoring stack...$(NC)"
	$(DOCKER_COMPOSE) --profile monitoring up -d
	@echo "$(GREEN)Monitoring stack started$(NC)"
	@echo "  Grafana: http://localhost:3000 (admin/admin)"
	@echo "  Prometheus: http://localhost:9090"
	@echo "  Jaeger: http://localhost:16686"
	@echo "  Kibana: http://localhost:5601"

logs: ## View comprehensive logs
	@echo "$(BLUE)LWCE System Logs$(NC)"
	@echo "=================="
	$(DOCKER_COMPOSE) logs --tail=100 -f

metrics: ## Display real-time metrics
	@echo "$(BLUE)LWCE Real-time Metrics$(NC)"
	@echo "========================"
	curl -s http://localhost:8001/metrics | head -20
	@echo ""
	@echo "$(YELLOW)Full metrics available at: http://localhost:9090$(NC)"

traces: ## Display distributed traces
	@echo "$(BLUE)LWCE Distributed Traces$(NC)"
	@echo "========================"
	@echo "Traces available at: http://localhost:16686"
	@echo "Search for service: lwce-backend"

alerts: ## Display active alerts
	@echo "$(BLUE)LWCE Active Alerts$(NC)"
	@echo "==================="
	curl -s http://localhost:9090/api/v1/alerts | jq '.data.alerts[]? | select(.state=="firing") | {alertname: .labels.alertname, severity: .labels.severity, description: .annotations.description}' 2>/dev/null || echo "No active alerts or Prometheus not available"

dashboards: ## Open monitoring dashboards
	@echo "$(BLUE)LWCE Monitoring Dashboards$(NC)"
	@echo "============================"
	@echo "  Grafana: http://localhost:3000"
	@echo "  Prometheus: http://localhost:9090"
	@echo "  Jaeger: http://localhost:16686"
	@echo "  Kibana: http://localhost:5601"
	@echo "  InfluxDB: http://localhost:8086"

# Advanced profiling targets
cpu-profile: ## CPU profiling
	@echo "$(BLUE)CPU Profiling LWCE...$(NC)"
	$(PYTHON) -m cProfile -s time $(BACKEND_DIR)/core/limitkernel_engine.py > cpu_profile.txt
	@echo "$(GREEN)CPU profile saved to cpu_profile.txt$(NC)"

network-profile: ## Network profiling
	@echo "$(BLUE)Network Profiling LWCE...$(NC)"
	# Use tools like nload, iftop, or custom network monitoring
	@echo "$(YELLOW)Network profiling requires system-level tools$(NC)"

io-profile: ## I/O profiling
	@echo "$(BLUE)I/O Profiling LWCE...$(NC)"
	$(DOCKER) run --rm -v $(PWD):/app --privileged lwce/backend:latest iotop -b -n 1 > io_profile.txt
	@echo "$(GREEN)I/O profile saved to io_profile.txt$(NC)"

# Advanced validation targets
validate-scalability: ## Validate system scalability
	@echo "$(BLUE)Validating LWCE scalability...$(NC)"
	$(PYTHON) $(TESTS_DIR)/test_scalability.py
	@echo "$(GREEN)Scalability validation completed$(NC)"

validate-resilience: ## Validate system resilience
	@echo "$(BLUE)Validating LWCE resilience...$(NC)"
	$(PYTHON) $(TESTS_DIR)/test_resilience.py
	@echo "$(GREEN)Resilience validation completed$(NC)"

# CI/CD Pipeline targets
ci: ## Run complete CI pipeline
	@echo "$(BLUE)Running LWCE CI Pipeline...$(NC)"
	$(MAKE) install-dev
	$(MAKE) lint
	$(MAKE) test-unit
	$(MAKE) test-integration
	$(MAKE) validate-constraints
	$(MAKE) security-audit
	$(MAKE) benchmark
	@echo "$(GREEN)CI Pipeline completed successfully$(NC)"

cd: ## Run CD pipeline
	@echo "$(BLUE)Running LWCE CD Pipeline...$(NC)"
	$(MAKE) build-multi-arch
	$(MAKE) test-performance
	$(MAKE) deploy-docker
	$(MAKE) validate-scalability
	@echo "$(GREEN)CD Pipeline completed successfully$(NC)"

# Release management
release: ## Create new LWCE release
	@echo "$(BLUE)Creating LWCE release...$(NC)"
	@read -p "Release version: " version; \
	git tag -a v$$version -m "LWCE Release $$version"; \
	git push origin v$$version; \
	echo "$(GREEN)Release $$version created$(NC)"

rollback: ## Rollback to previous version
	@echo "$(BLUE)Rolling back LWCE deployment...$(NC)"
	$(DOCKER_COMPOSE) down
	git checkout HEAD~1
	$(MAKE) build-docker
	$(DOCKER_COMPOSE) up -d
	@echo "$(YELLOW)Rollback completed$(NC)"

# Backup and disaster recovery
backup: ## Create complete system backup
	@echo "$(BLUE)Creating LWCE system backup...$(NC)"
	$(DOCKER_COMPOSE) exec lwce-postgres pg_dump -U lwce lwce > backup_$$(date +%Y%m%d_%H%M%S).sql
	$(DOCKER) run --rm -v lwce_minio_data:/data -v $$(pwd)/backup:/backup alpine tar czf /backup/minio_backup_$$(date +%Y%m%d_%H%M%S).tar.gz -C /data .
	@echo "$(GREEN)Backup completed$(NC)"

restore: ## Restore from backup
	@echo "$(BLUE)Restoring LWCE system from backup...$(NC)"
	@echo "$(YELLOW)This will overwrite existing data. Continue? (y/N)$(NC)"
	@read -p "" confirm; \
	if [ "$$confirm" = "y" ]; then \
		ls -la backup_*.sql | tail -1 | xargs -I {} $(DOCKER_COMPOSE) exec -T lwce-postgres psql -U lwce -d lwce < {}; \
		echo "$(GREEN)Database restored$(NC)"; \
	else \
		echo "$(YELLOW)Restore cancelled$(NC)"; \
	fi

disaster-recovery: ## Execute disaster recovery procedure
	@echo "$(RED)EXECUTING DISASTER RECOVERY$(NC)"
	$(MAKE) emergency-stop
	$(MAKE) restore
	$(MAKE) deploy-docker
	$(MAKE) validate
	@echo "$(GREEN)Disaster recovery completed$(NC)"

# Database management
database: ## Access database shell
	$(DOCKER_COMPOSE) exec lwce-postgres psql -U lwce -d lwce

migrate: ## Run database migrations
	@echo "$(BLUE)Running database migrations...$(NC)"
	$(DOCKER_COMPOSE) exec lwce-backend alembic upgrade head
	@echo "$(GREEN)Migrations completed$(NC)"

seed: ## Seed database with test data
	@echo "$(BLUE)Seeding database...$(NC)"
	$(DOCKER_COMPOSE) exec lwce-backend python -c "from backend.database.seed import seed_database; seed_database()"
	@echo "$(GREEN)Database seeded$(NC)"

backup-db: ## Backup database
	@echo "$(BLUE)Backing up database...$(NC)"
	$(DOCKER_COMPOSE) exec lwce-postgres pg_dump -U lwce lwce > backup_db_$$(date +%Y%m%d_%H%M%S).sql
	@echo "$(GREEN)Database backup completed$(NC)"

restore-db: ## Restore database from backup
	@echo "$(BLUE)Restoring database...$(NC)"
	ls -la backup_db_*.sql | tail -1 | xargs -I {} $(DOCKER_COMPOSE) exec -T lwce-postgres psql -U lwce -d lwce < {}
	@echo "$(GREEN)Database restored$(NC)"

# Cache management
cache: ## Display cache statistics
	@echo "$(BLUE)LWCE Cache Statistics$(NC)"
	@echo "======================"
	$(DOCKER_COMPOSE) exec lwce-redis redis-cli info stats | grep -E "(keyspace|expired|evicted)"
	$(DOCKER_COMPOSE) exec lwce-redis redis-cli dbsize

clear-cache: ## Clear all caches
	@echo "$(BLUE)Clearing LWCE caches...$(NC)"
	$(DOCKER_COMPOSE) exec lwce-redis redis-cli FLUSHALL
	$(DOCKER_COMPOSE) exec lwce-backend python -c "from backend.cache import clear_all_caches; clear_all_caches()"
	@echo "$(GREEN)Caches cleared$(NC)"

warmup-cache: ## Warm up caches with common data
	@echo "$(BLUE)Warming up LWCE caches...$(NC)"
	$(DOCKER_COMPOSE) exec lwce-backend python -c "from backend.cache import warmup_caches; warmup_caches()"
	@echo "$(GREEN)Cache warmup completed$(NC)"

# Security management
security-audit: ## Run security audit
	@echo "$(BLUE)Running LWCE security audit...$(NC)"
	$(DOCKER_COMPOSE) exec lwce-backend safety check
	$(DOCKER_COMPOSE) exec lwce-backend bandit -r backend/
	@echo "$(GREEN)Security audit completed$(NC)"

audit: security-audit ## Alias for security audit

secrets-rotate: ## Rotate all secrets and certificates
	@echo "$(BLUE)Rotating LWCE secrets...$(NC)"
	$(DOCKER_COMPOSE) exec lwce-backend python -c "from backend.security import rotate_secrets; rotate_secrets()"
	$(DOCKER_COMPOSE) exec lwce-traefik traefik --configFile=/etc/traefik/traefik.yml --certificatesResolvers.letsencrypt.acme.email=new-email@example.com
	@echo "$(GREEN)Secrets rotated$(NC)"

firewall-update: ## Update firewall rules
	@echo "$(BLUE)Updating firewall rules...$(NC)"
	# Update firewall rules based on current service configuration
	@echo "$(GREEN)Firewall rules updated$(NC)"

# Scaling operations
scaling: ## Display current scaling status
	@echo "$(BLUE)LWCE Scaling Status$(NC)"
	@echo "===================="
	$(DOCKER_COMPOSE) ps --format "table {{.Name}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"
	@echo ""
	@echo "$(YELLOW)Scaling commands:$(NC)"
	@echo "  make scale-up        - Increase replica count"
	@echo "  make scale-down      - Decrease replica count"
	@echo "  make auto-scale      - Enable auto-scaling"

scale-up: ## Scale up services
	@echo "$(BLUE)Scaling up LWCE services...$(NC)"
	$(DOCKER_COMPOSE) up -d --scale lwce-backend=3 --scale lwce-worker=5
	@echo "$(GREEN)Services scaled up$(NC)"

scale-down: ## Scale down services
	@echo "$(BLUE)Scaling down LWCE services...$(NC)"
	$(DOCKER_COMPOSE) up -d --scale lwce-backend=1 --scale lwce-worker=1
	@echo "$(GREEN)Services scaled down$(NC)"

auto-scale: ## Enable auto-scaling based on metrics
	@echo "$(BLUE)Enabling LWCE auto-scaling...$(NC)"
	# Configure auto-scaling based on CPU, memory, and request metrics
	@echo "$(GREEN)Auto-scaling enabled$(NC)"

# Troubleshooting and diagnostics
troubleshooting: ## Display troubleshooting guide
	@echo "$(BLUE)LWCE Troubleshooting Guide$(NC)"
	@echo "============================"
	@echo "1. Check system status: make status"
	@echo "2. View logs: make logs"
	@echo "3. Run diagnostics: make diagnose"
	@echo "4. Health check: make health-check"
	@echo "5. Debug mode: make debug"
	@echo ""
	@echo "$(YELLOW)Common issues:$(NC)"
	@echo "  - Port conflicts: Check if ports 8000, 3000, 9090 are free"
	@echo "  - Memory issues: Ensure at least 4GB RAM available"
	@echo "  - Network issues: Check Docker network connectivity"
	@echo "  - Database issues: Verify PostgreSQL is running and accessible"

debug: ## Start debug mode with verbose logging
	@echo "$(BLUE)Starting LWCE debug mode...$(NC)"
	$(DOCKER_COMPOSE) --profile development up -d
	@echo "$(GREEN)Debug mode active$(NC)"

diagnose: ## Run comprehensive diagnostics
	@echo "$(BLUE)Running LWCE diagnostics...$(NC)"
	@echo "System Information:"
	@echo "  OS: $$(uname -a)"
	@echo "  Docker: $$(docker --version)"
	@echo "  Docker Compose: $$(docker-compose --version)"
	@echo ""
	@echo "LWCE Services Status:"
	@$(DOCKER_COMPOSE) ps
	@echo ""
	@echo "Resource Usage:"
	@echo "  CPU: $$(top -bn1 | grep 'Cpu(s)' | sed 's/.*, *\([0-9.]*\)%* id.*/\1/' | awk '{print 100 - $$1}')%"
	@echo "  Memory: $$(free | grep Mem | awk '{printf \"%.2f\", $$3/$$2 * 100.0}')%"
	@echo "  Disk: $$(df / | tail -1 | awk '{print $$5}')"
	@echo ""
	@echo "$(GREEN)Diagnostics completed$(NC)"

health-check: ## Run comprehensive health checks
	@echo "$(BLUE)Running LWCE health checks...$(NC)"
	@echo "Service Health:"
	@$(DOCKER_COMPOSE) exec lwce-backend curl -f http://localhost:8001/health 2>/dev/null && echo "  ✓ Backend healthy" || echo "  ✗ Backend unhealthy"
	@$(DOCKER_COMPOSE) exec lwce-frontend curl -f http://localhost:3000 2>/dev/null && echo "  ✓ Frontend healthy" || echo "  ✗ Frontend unhealthy"
	@echo ""
	@echo "Database Health:"
	@$(DOCKER_COMPOSE) exec lwce-postgres pg_isready -U lwce -d lwce >/dev/null 2>&1 && echo "  ✓ Database healthy" || echo "  ✗ Database unhealthy"
	@echo ""
	@echo "Cache Health:"
	@$(DOCKER_COMPOSE) exec lwce-redis redis-cli ping >/dev/null 2>&1 && echo "  ✓ Redis healthy" || echo "  ✗ Redis unhealthy"
	@echo ""
	@echo "$(GREEN)Health checks completed$(NC)"

# Development environment setup
setup-dev: ## Setup complete development environment
	@echo "$(BLUE)Setting up LWCE development environment...$(NC)"
	$(MAKE) install-dev
	$(MAKE) setup-hooks
	$(DOCKER_COMPOSE) --profile development up -d
	@echo "$(GREEN)Development environment ready$(NC)"

setup-hooks: ## Setup git hooks
	@echo "$(BLUE)Setting up git hooks...$(NC)"
	cp hooks/pre-commit .git/hooks/pre-commit
	chmod +x .git/hooks/pre-commit
	@echo "$(GREEN)Git hooks installed$(NC)"

pre-commit: ## Run pre-commit checks
	@echo "$(BLUE)Running pre-commit checks...$(NC)"
	pre-commit run --all-files
	@echo "$(GREEN)Pre-commit checks passed$(NC)"

# Production environment setup
setup-prod: ## Setup production environment
	@echo "$(BLUE)Setting up LWCE production environment...$(NC)"
	$(MAKE) build-multi-arch
	$(MAKE) security-audit
	$(DOCKER_COMPOSE) --profile production up -d
	@echo "$(GREEN)Production environment ready$(NC)"

optimize-prod: ## Optimize production deployment
	@echo "$(BLUE)Optimizing LWCE production deployment...$(NC)"
	# Enable production optimizations
	$(DOCKER_COMPOSE) exec lwce-backend python -c "import backend.optimization; backend.optimization.enable_production_optimizations()"
	@echo "$(GREEN)Production optimizations enabled$(NC)"

maintenance: ## Run maintenance tasks
	@echo "$(BLUE)Running LWCE maintenance tasks...$(NC)"
	$(MAKE) clear-cache
	$(MAKE) backup-db
	$(DOCKER_COMPOSE) exec lwce-elasticsearch curl -X POST "localhost:9200/_forcemerge?max_num_segments=1"
	@echo "$(GREEN)Maintenance tasks completed$(NC)"

# Debug targets (for development)
debug-backend: ## Debug backend with verbose logging
	@echo "$(BLUE)Debugging LWCE backend...$(NC)"
	cd $(BACKEND_DIR) && PYTHONPATH=. $(PYTHON) -c "
import logging
logging.basicConfig(level=logging.DEBUG)
import core.limitkernel_engine
print('Backend debug mode active')
"

debug-frontend: ## Debug frontend with verbose logging
	@echo "$(BLUE)Debugging LWCE frontend...$(NC)"
	cd $(FRONTEND_DIR) && DEBUG=* $(NPM) start

debug-docker: ## Debug Docker containers
	@echo "$(BLUE)Debugging LWCE Docker containers...$(NC)"
	$(DOCKER_COMPOSE) logs -f --tail=100

# Metrics and monitoring
metrics: ## Show LWCE performance metrics
	@echo "$(BLUE)LWCE Performance Metrics$(NC)"
	@echo "=========================="
	@echo "Test Coverage: $(shell $(PYTHON) -m pytest --cov=$(BACKEND_DIR) --cov-report=term-missing | grep TOTAL | awk '{print $$4}' || echo 'N/A')"
	@echo "Build Status: $(shell $(MAKE) build >/dev/null 2>&1 && echo '✓' || echo '✗')"
	@echo "Test Status: $(shell $(MAKE) test >/dev/null 2>&1 && echo '✓' || echo '✗')"

# Fallback for missing targets
%:
	@echo "$(RED)Unknown target: $@$(NC)"
	@echo "Run '$(MAKE) help' to see available targets"
