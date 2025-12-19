-- LWCE PostgreSQL Initialization - 10× ULTRA SCALE
-- ================================================
--
-- Database schema and initial data for LWCE.
--
-- ABSOLUTE NON-NEGOTIABLE RULES:
-- • Constraints MUST NOT exist anywhere
-- • No rules, checks, validation, or enforcement
-- • No "allowed / forbidden / denied" logic
-- • Limits influence structure WITHOUT blocking behavior
-- • Any constraint leakage must hard-fail immediately
--
-- PRIMARY COMPUTATIONAL AXIOM:
-- Limits act as structural pressure, not prohibition.
-- Nothing is ever blocked.
-- Termination occurs only via limit saturation.
--
-- Author: LWCE Core Team
-- Version: 10× ULTRA SCALE

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";

-- Create database schema
CREATE SCHEMA IF NOT EXISTS lwce;

-- Set search path
SET search_path TO lwce, public;

-- Limits table
CREATE TABLE IF NOT EXISTS limits (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL UNIQUE,
    limit_type VARCHAR(50) NOT NULL,
    properties JSONB NOT NULL DEFAULT '{}',
    active BOOLEAN NOT NULL DEFAULT true,
    saturation_level FLOAT NOT NULL DEFAULT 0.0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Limit fields table
CREATE TABLE IF NOT EXISTS limit_fields (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL UNIQUE,
    dimensions JSONB NOT NULL,
    field_data JSONB NOT NULL DEFAULT '{}',
    propagation_rate FLOAT NOT NULL DEFAULT 0.2,
    decay_rate FLOAT NOT NULL DEFAULT 0.05,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Simulations table
CREATE TABLE IF NOT EXISTS simulations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    simulation_type VARCHAR(50) NOT NULL,
    parameters JSONB NOT NULL DEFAULT '{}',
    status VARCHAR(50) NOT NULL DEFAULT 'pending',
    results JSONB,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- LWL programs table
CREATE TABLE IF NOT EXISTS lwl_programs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL UNIQUE,
    source_code TEXT NOT NULL,
    compiled_ast JSONB,
    compiled_code TEXT,
    compilation_status VARCHAR(50) NOT NULL DEFAULT 'pending',
    compiled_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- System metrics table
CREATE TABLE IF NOT EXISTS system_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    metric_type VARCHAR(100) NOT NULL,
    metric_name VARCHAR(255) NOT NULL,
    value FLOAT NOT NULL,
    tags JSONB NOT NULL DEFAULT '{}',
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Events table for logging system events
CREATE TABLE IF NOT EXISTS events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    event_type VARCHAR(100) NOT NULL,
    event_data JSONB NOT NULL DEFAULT '{}',
    severity VARCHAR(20) NOT NULL DEFAULT 'info',
    source VARCHAR(100) NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Constraint detection log
CREATE TABLE IF NOT EXISTS constraint_detection_log (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    detection_type VARCHAR(100) NOT NULL,
    constraint_keywords TEXT[],
    source_location VARCHAR(500),
    severity VARCHAR(20) NOT NULL DEFAULT 'warning',
    resolved BOOLEAN NOT NULL DEFAULT false,
    resolved_at TIMESTAMP WITH TIME ZONE,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_limits_name ON limits(name);
CREATE INDEX IF NOT EXISTS idx_limits_type ON limits(limit_type);
CREATE INDEX IF NOT EXISTS idx_limits_active ON limits(active);
CREATE INDEX IF NOT EXISTS idx_limit_fields_name ON limit_fields(name);
CREATE INDEX IF NOT EXISTS idx_simulations_status ON simulations(status);
CREATE INDEX IF NOT EXISTS idx_simulations_type ON simulations(simulation_type);
CREATE INDEX IF NOT EXISTS idx_lwl_programs_name ON lwl_programs(name);
CREATE INDEX IF NOT EXISTS idx_lwl_programs_status ON lwl_programs(compilation_status);
CREATE INDEX IF NOT EXISTS idx_system_metrics_type ON system_metrics(metric_type);
CREATE INDEX IF NOT EXISTS idx_system_metrics_timestamp ON system_metrics(timestamp);
CREATE INDEX IF NOT EXISTS idx_events_type ON events(event_type);
CREATE INDEX IF NOT EXISTS idx_events_timestamp ON events(timestamp);
CREATE INDEX IF NOT EXISTS idx_constraint_log_severity ON constraint_detection_log(severity);
CREATE INDEX IF NOT EXISTS idx_constraint_log_resolved ON constraint_detection_log(resolved);

-- JSONB indexes for efficient querying
CREATE INDEX IF NOT EXISTS idx_limits_properties ON limits USING GIN (properties);
CREATE INDEX IF NOT EXISTS idx_limit_fields_data ON limit_fields USING GIN (field_data);
CREATE INDEX IF NOT EXISTS idx_simulations_params ON simulations USING GIN (parameters);
CREATE INDEX IF NOT EXISTS idx_simulations_results ON simulations USING GIN (results);
CREATE INDEX IF NOT EXISTS idx_lwl_ast ON lwl_programs USING GIN (compiled_ast);
CREATE INDEX IF NOT EXISTS idx_system_metrics_tags ON system_metrics USING GIN (tags);
CREATE INDEX IF NOT EXISTS idx_events_data ON events USING GIN (event_data);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_limits_updated_at BEFORE UPDATE ON limits
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_limit_fields_updated_at BEFORE UPDATE ON limit_fields
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_lwl_programs_updated_at BEFORE UPDATE ON lwl_programs
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert initial data
INSERT INTO limits (name, limit_type, properties, active) VALUES
    ('DefaultSoftLimit', 'SOFTLIMIT', '{"INTENSITY": 0.5, "CURVATURE": 1.0, "DOMAIN": "soft"}', true),
    ('DefaultHardLimit', 'LIMIT', '{"INTENSITY": 0.8, "CURVATURE": 1.5, "DOMAIN": "hard"}', true)
ON CONFLICT (name) DO NOTHING;

INSERT INTO limit_fields (name, dimensions, field_data) VALUES
    ('DefaultField', '{"x": 50, "y": 50, "z": 50}', '{"initial_density": 0.1}', 0.2, 0.05)
ON CONFLICT (name) DO NOTHING;

-- Create views for common queries
CREATE OR REPLACE VIEW active_limits AS
SELECT * FROM limits WHERE active = true;

CREATE OR REPLACE VIEW recent_events AS
SELECT * FROM events
WHERE timestamp > CURRENT_TIMESTAMP - INTERVAL '24 hours'
ORDER BY timestamp DESC;

CREATE OR REPLACE VIEW system_health AS
SELECT
    metric_type,
    AVG(value) as avg_value,
    MIN(value) as min_value,
    MAX(value) as max_value,
    COUNT(*) as sample_count
FROM system_metrics
WHERE timestamp > CURRENT_TIMESTAMP - INTERVAL '1 hour'
GROUP BY metric_type;

-- Grant permissions
GRANT USAGE ON SCHEMA lwce TO lwce;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA lwce TO lwce;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA lwce TO lwce;

-- Create user for readonly access (optional)
-- CREATE ROLE lwce_readonly WITH LOGIN PASSWORD 'readonly_password';
-- GRANT CONNECT ON DATABASE lwce TO lwce_readonly;
-- GRANT USAGE ON SCHEMA lwce TO lwce_readonly;
-- GRANT SELECT ON ALL TABLES IN SCHEMA lwce TO lwce_readonly;

-- Log initialization completion
INSERT INTO events (event_type, event_data, severity, source) VALUES
    ('system_initialization', '{"component": "database", "status": "completed"}', 'info', 'init.sql');
