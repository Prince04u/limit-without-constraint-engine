"""
LWCE Python Client Setup
=======================

Setup script for the LWCE Python client package.

Author: LWCE Core Team
"""

import os
import sys
from setuptools import setup, find_packages
from pathlib import Path

# Read version from package
def get_version():
    init_file = Path(__file__).parent / "lwce_client" / "__init__.py"
    with open(init_file, "r") as f:
        for line in f:
            if line.startswith("__version__"):
                return line.split("=")[1].strip().strip('"')
    return "0.1.0"

# Read README
def get_long_description():
    readme_file = Path(__file__).parent / "README.md"
    if readme_file.exists():
        return readme_file.read_text()
    return """
    Official Python SDK for the Limit-Without-Constraint Engine API.

    This library provides a comprehensive, type-safe interface to all LWCE API endpoints,
    with built-in authentication, retry logic, and advanced features.

    ## Features

    - **Real-time Processing**: Stream limit computations with WebSocket support
    - **Distributed Computing**: Scale across multiple nodes and clusters
    - **Advanced Analytics**: AI-powered insights and predictive modeling
    - **DSL Integration**: Compile and execute LWL (Limit Without Constraint Language)
    - **Monitoring & Telemetry**: Comprehensive observability and metrics
    - **Multi-format Support**: JSON, Protocol Buffers, MessagePack, CBOR

    ## Installation

    ```bash
    pip install lwce-client
    ```

    ## Quick Start

    ```python
    from lwce_client import LWCEClient

    # Initialize client
    client = LWCEClient()

    # Create a limit
    limit = client.create_limit({
        "id": "my_limit",
        "type": "SOFTLIMIT",
        "intensity": "HIGH",
        "pressure_coefficient": 0.8
    })

    # Process limit cycle
    result = client.process_limit_cycle([1.0, 2.0, 3.0, 4.0, 5.0])
    print(f"Processing completed with status: {result.status}")
    ```
    """

setup(
    name="lwce-client",
    version=get_version(),
    author="LWCE Core Team",
    author_email="core@lwce.engine",
    description="Official Python SDK for the Limit-Without-Constraint Engine API",
    long_description=get_long_description(),
    long_description_content_type="text/markdown",
    url="https://lwce.engine",
    project_urls={
        "Homepage": "https://lwce.engine",
        "Documentation": "https://docs.lwce.engine/python-client",
        "Repository": "https://github.com/lwce/engine/tree/main/api/clients/python",
        "Issues": "https://github.com/lwce/engine/issues",
        "Changelog": "https://github.com/lwce/engine/blob/main/CHANGELOG.md",
    },
    packages=find_packages(exclude=["tests", "tests.*"]),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: System :: Distributed Computing",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Framework :: AsyncIO",
    ],
    keywords=[
        "lwce", "limit-without-constraint", "api", "client", "sdk",
        "machine-learning", "distributed-computing", "real-time",
        "constraint-free", "autonomous-ai"
    ],
    python_requires=">=3.8",
    install_requires=[
        "requests>=2.25.0",
        "aiohttp>=3.8.0",
        "pydantic>=1.8.0",
        "typing-extensions>=4.0.0",
        "dataclasses-json>=0.5.0",
        "urllib3>=1.26.0",
        "certifi>=2021.5.30",
    ],
    extras_require={
        "dev": [
            "pytest>=6.0.0",
            "pytest-asyncio>=0.15.0",
            "pytest-cov>=2.10.0",
            "black>=21.0.0",
            "isort>=5.8.0",
            "flake8>=3.9.0",
            "mypy>=0.800",
            "sphinx>=4.0.0",
            "sphinx-rtd-theme>=0.5.0",
            "twine>=3.4.0",
            "build>=0.7.0",
        ],
        "docs": [
            "sphinx>=4.0.0",
            "sphinx-rtd-theme>=0.5.0",
            "myst-parser>=0.15.0",
            "sphinx-copybutton>=0.4.0",
            "sphinx-autodoc-typehints>=1.12.0",
        ],
        "ml": [
            "numpy>=1.21.0",
            "scipy>=1.7.0",
            "scikit-learn>=1.0.0",
            "pandas>=1.3.0",
            "torch>=1.9.0",
            "tensorflow>=2.6.0",
        ],
        "streaming": [
            "websockets>=10.0",
            "aiokafka>=0.7.0",
            "redis>=4.0.0",
            "pika>=1.2.0",  # RabbitMQ
        ],
        "compression": [
            "lz4>=3.1.0",
            "zstandard>=0.15.0",
            "brotli>=1.0.0",
        ],
        "serialization": [
            "protobuf>=3.17.0",
            "msgpack>=1.0.0",
            "cbor2>=5.4.0",
            "pyyaml>=5.4.0",
        ],
        "all": [
            "numpy>=1.21.0",
            "scipy>=1.7.0",
            "scikit-learn>=1.0.0",
            "pandas>=1.3.0",
            "torch>=1.9.0",
            "tensorflow>=2.6.0",
            "websockets>=10.0",
            "aiokafka>=0.7.0",
            "redis>=4.0.0",
            "pika>=1.2.0",
            "lz4>=3.1.0",
            "zstandard>=0.15.0",
            "brotli>=1.0.0",
            "protobuf>=3.17.0",
            "msgpack>=1.0.0",
            "cbor2>=5.4.0",
            "pyyaml>=5.4.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "lwce= lwce_client.cli:main",
        ],
    },
    package_data={
        "lwce_client": ["py.typed"],
    },
    include_package_data=True,
    zip_safe=False,
    test_suite="tests",
    tests_require=[
        "pytest>=6.0.0",
        "pytest-asyncio>=0.15.0",
        "pytest-cov>=2.10.0",
        "responses>=0.13.0",
        "freezegun>=1.1.0",
    ],
)
