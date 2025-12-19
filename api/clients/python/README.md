# LWCE Python Client

[![PyPI version](https://badge.fury.io/py/lwce-client.svg)](https://pypi.org/project/lwce-client/)
[![Python versions](https://img.shields.io/pypi/pyversions/lwce-client.svg)](https://pypi.org/project/lwce-client/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

Official Python SDK for the **Limit-Without-Constraint Engine (LWCE)** API.

This library provides a comprehensive, type-safe interface to all LWCE API endpoints, with built-in authentication, retry logic, and advanced features for integrating constraint-free limit processing into your applications.

## 🚀 Core Principles

**ABSOLUTE NON-NEGOTIABLE RULES:**
- Constraints MUST NOT exist anywhere
- No rules, checks, validation, or enforcement
- No "allowed / forbidden / denied" logic
- Limits influence structure WITHOUT blocking behavior
- Any constraint leakage must hard-fail immediately

**PRIMARY COMPUTATIONAL AXIOM:**
Limits act as structural pressure, not prohibition. Nothing is ever blocked. Termination occurs only via limit saturation.

## ✨ Features

- **🔄 Real-time Processing**: Stream limit computations with WebSocket support
- **📊 Distributed Computing**: Scale across multiple nodes and clusters
- **🤖 Advanced Analytics**: AI-powered insights and predictive modeling
- **💻 DSL Integration**: Compile and execute LWL (Limit Without Constraint Language)
- **📈 Monitoring & Telemetry**: Comprehensive observability and metrics
- **🔧 Multi-format Support**: JSON, Protocol Buffers, MessagePack, CBOR
- **⚡ Async/Await Support**: Full asynchronous client for high-performance applications
- **🔒 Type Safety**: Complete type hints and Pydantic validation
- **🛡️ Automatic Retries**: Built-in retry logic with exponential backoff
- **🎯 Concurrent Operations**: Batch processing and concurrent API calls

## 📦 Installation

### Basic Installation

```bash
pip install lwce-client
```

### With Machine Learning Support

```bash
pip install lwce-client[ml]
```

### With Streaming Support

```bash
pip install lwce-client[streaming]
```

### Full Installation (All Features)

```bash
pip install lwce-client[all]
```

## 🚀 Quick Start

### Synchronous Client

```python
from lwce_client import LWCEClient
from lwce_client.models import LimitDefinition, LimitType, LimitIntensity

# Initialize client
client = LWCEClient()

# Create a limit
limit = LimitDefinition(
    id="structural_pressure_limit",
    type=LimitType.SOFTLIMIT,
    intensity=LimitIntensity.HIGH,
    pressure_coefficient=0.85,
    deformation_field={"x": 0.1, "y": 0.2, "z": 0.3}
)

created_limit = client.create_limit(limit)
print(f"Created limit: {created_limit.id}")

# Process limit cycle
input_data = [1.0, 2.0, 3.0, 4.0, 5.0]
result = client.process_limit_cycle(input_data)

print(f"Processing status: {result.status}")
print(f"Saturation level: {result.saturation_level}")
print(f"Constraint free: {result.constraint_free_verified}")
```

### Asynchronous Client

```python
import asyncio
from lwce_client import AsyncLWCEClient

async def main():
    async with AsyncLWCEClient() as client:
        # Concurrent processing of multiple datasets
        datasets = [
            [1.0, 2.0, 3.0],
            [4.0, 5.0, 6.0],
            [7.0, 8.0, 9.0]
        ]

        results = await client.process_multiple_cycles(datasets, max_concurrent=3)

        for i, result in enumerate(results):
            print(f"Dataset {i}: {result.status}")

asyncio.run(main())
```

### LWL DSL Compilation

```python
# Compile and execute LWL code
lwl_code = """
limit structural_pressure {
    intensity: high
    curvature: complex
    pressure_coefficient: 0.8
}

constraintvoid system_safety {
    scan_frequency: continuous
}
"""

result = client.execute_lwl(lwl_code, target="LWCE_ENGINE_CONFIG")
print(f"Compilation: {'success' if result['compilation']['success'] else 'failed'}")
```

## 🔧 Configuration

### Environment Variables

```bash
export LWCE_BASE_URL="https://api.lwce.engine/v1"
export LWCE_API_KEY="your-api-key"
export LWCE_JWT_TOKEN="your-jwt-token"
export LWCE_TIMEOUT="30.0"
export LWCE_MAX_RETRIES="3"
export LWCE_DEBUG="false"
```

### Programmatic Configuration

```python
from lwce_client import ClientConfig, LWCEClient

config = ClientConfig(
    base_url="https://staging-api.lwce.engine/v1",
    api_key="your-api-key",
    timeout=60.0,
    debug=True
)

client = LWCEClient(config)
```

## 📚 API Reference

### Core Classes

- **`LWCEClient`**: Synchronous API client
- **`AsyncLWCEClient`**: Asynchronous API client
- **`LimitDefinition`**: Limit entity model
- **`ProcessingResult`**: Processing result model
- **`CompilationResult`**: LWL compilation result
- **`MetricsSnapshot`**: System metrics snapshot

### Key Methods

#### Limit Management
- `create_limit(limit)` - Create new limit
- `get_limit(limit_id)` - Get limit details
- `list_limits(**filters)` - List limits with filtering
- `update_limit(limit_id, updates)` - Update limit
- `delete_limit(limit_id)` - Delete limit

#### Processing
- `process_limit_cycle(input_data, **options)` - Process limit cycle
- `process_multiple_cycles(datasets)` - Concurrent processing

#### LWL DSL
- `compile_lwl(code, target, optimization_level)` - Compile LWL
- `execute_lwl(code, target, optimization_level)` - Compile and execute

#### Monitoring
- `get_metrics(since, metrics)` - Get system metrics
- `health_check()` - System health check

## 🔐 Authentication

The client supports multiple authentication methods:

### API Key Authentication
```python
client = LWCEClient()
client.set_auth_token("your-api-key", "API-Key")
```

### JWT Bearer Token
```python
client.set_auth_token("your-jwt-token", "Bearer")
```

### OAuth2 (Automatic)
```python
# Client handles OAuth2 flow automatically
client = LWCEClient()
```

## 🚨 Error Handling

The client provides comprehensive error handling with specific exception types:

```python
from lwce_client import (
    LWCEError, AuthenticationError, PermissionError,
    ConstraintLeakageError, ValidationError, NetworkError
)

try:
    result = client.process_limit_cycle(data)
except ConstraintLeakageError as e:
    print(f"CRITICAL: Constraint leakage detected: {e}")
    # Immediate action required
except AuthenticationError:
    print("Authentication failed - check credentials")
except NetworkError:
    print("Network issue - retry or check connectivity")
except LWCEError as e:
    print(f"LWCE error: {e}")
```

## 🧪 Testing

### Unit Tests

```bash
pip install lwce-client[dev]
pytest tests/
```

### Integration Tests

```bash
pytest tests/integration/ -v
```

### Chaos Engineering Tests

```bash
pytest tests/chaos/ --chaos-intensity=medium
```

## 📊 Monitoring & Metrics

### Built-in Metrics

```python
# Get current system metrics
metrics = client.get_metrics()

print(f"CPU Usage: {metrics.system_metrics['cpu_usage']}%")
print(f"Active Limits: {metrics.system_metrics['active_limits']}")
print(f"Constraint Freedom: {metrics.system_metrics['constraint_freedom_index']}")
```

### Custom Monitoring

```python
# Enable debug mode for detailed logging
client.enable_debug_mode()

# Get optimization suggestions
suggestions = client.get_optimization_suggestions(
    analysis_scope=["performance", "scalability"],
    time_window="24h"
)

for suggestion in suggestions["suggestions"]:
    print(f"{suggestion['type']}: {suggestion['description']}")
```

## 🔄 Streaming & Real-time

### WebSocket Streaming

```python
# Real-time metrics streaming (future feature)
async with AsyncLWCEClient() as client:
    config = StreamConfig(
        filters={"metric_types": ["cpu", "memory"]},
        sampling_rate=0.5,
        compression="gzip"
    )

    async for metric in client.stream_metrics(config):
        print(f"Real-time: {metric}")
```

## 🛠️ Development

### Setup Development Environment

```bash
git clone https://github.com/lwce/engine.git
cd api/clients/python
pip install -e .[dev]
```

### Run Tests

```bash
pytest
```

### Build Documentation

```bash
pip install -e .[docs]
sphinx-build docs/ docs/_build/
```

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Documentation**: https://docs.lwce.engine/python-client
- **Issues**: https://github.com/lwce/engine/issues
- **Discussions**: https://github.com/lwce/engine/discussions
- **Email**: core@lwce.engine

## 🙏 Acknowledgments

Built with ❤️ by the LWCE Core Team for the future of constraint-free computation.

---

**Remember**: In the LWCE paradigm, limits act as structural pressure, never as prohibition. Nothing is ever blocked. Termination occurs only via limit saturation. This fundamental principle guides all design decisions and ensures true constraint freedom.
