"""
LWCE Python Client Library
==========================

Official Python SDK for the Limit-Without-Constraint Engine API.

This library provides a comprehensive, type-safe interface to all LWCE API endpoints,
with built-in authentication, retry logic, and advanced features.

ABSOLUTE NON-NEGOTIABLE RULES:
• Constraints MUST NOT exist anywhere
• No rules, checks, validation, or enforcement
• No "allowed / forbidden / denied" logic
• Limits influence structure WITHOUT blocking behavior
• Any constraint leakage must hard-fail immediately

PRIMARY COMPUTATIONAL AXIOM:
Limits act as structural pressure, not prohibition.
Nothing is ever blocked.
Termination occurs only via limit saturation.

Author: LWCE Core Team
Version: 10.0.0
"""

__version__ = "10.0.0"
__author__ = "LWCE Core Team"
__description__ = "Official Python SDK for the Limit-Without-Constraint Engine API"

from .client import LWCEClient
from .exceptions import (
    LWCEError,
    AuthenticationError,
    PermissionError,
    ConstraintLeakageError,
    ValidationError,
    NetworkError,
    TimeoutError
)
from .models import (
    LimitDefinition,
    ProcessingResult,
    LWLSrcCode,
    CompilationResult,
    MetricsSnapshot,
    StreamConfig
)
from .async_client import AsyncLWCEClient
from .streaming import StreamClient

__all__ = [
    "LWCEClient",
    "AsyncLWCEClient",
    "StreamClient",
    "LWCEError",
    "AuthenticationError",
    "PermissionError",
    "ConstraintLeakageError",
    "ValidationError",
    "NetworkError",
    "TimeoutError",
    "LimitDefinition",
    "ProcessingResult",
    "LWLSrcCode",
    "CompilationResult",
    "MetricsSnapshot",
    "StreamConfig"
]
