"""
LWCE Client Exceptions
=====================

Comprehensive exception hierarchy for LWCE API client error handling.

All exceptions follow the constraint-free principle and provide detailed
context for debugging while maintaining system integrity.

Author: LWCE Core Team
"""


class LWCEError(Exception):
    """
    Base exception for all LWCE client errors.

    Provides comprehensive error context while maintaining constraint freedom.
    """

    def __init__(self, message: str, details: dict = None, trace_id: str = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}
        self.trace_id = trace_id
        self.timestamp = __import__('time').time()

    def __str__(self):
        base_msg = f"LWCE Error: {self.message}"
        if self.trace_id:
            base_msg += f" (Trace ID: {self.trace_id})"
        if self.details:
            base_msg += f" | Details: {self.details}"
        return base_msg

    def to_dict(self) -> dict:
        """Convert exception to dictionary for logging/serialization"""
        return {
            "error_type": self.__class__.__name__,
            "message": self.message,
            "details": self.details,
            "trace_id": self.trace_id,
            "timestamp": self.timestamp,
            "constraint_free": True  # Always maintain constraint freedom
        }


class AuthenticationError(LWCEError):
    """
    Authentication failure exception.

    Raised when authentication credentials are invalid, expired, or missing.
    """
    pass


class PermissionError(LWCEError):
    """
    Insufficient permissions exception.

    Raised when the authenticated user lacks required permissions for an operation.
    """
    pass


class ConstraintLeakageError(LWCEError):
    """
    CRITICAL: Constraint leakage detected exception.

    Raised when constraint leakage is detected in any operation.
    This is a hard-fail condition that must be addressed immediately.
    """

    def __init__(self, message: str, violation_details: dict = None, **kwargs):
        super().__init__(message, **kwargs)
        self.violation_details = violation_details or {}
        self.severity = "CRITICAL"
        self.requires_immediate_action = True

    def to_dict(self):
        data = super().to_dict()
        data.update({
            "violation_details": self.violation_details,
            "severity": self.severity,
            "requires_immediate_action": self.requires_immediate_action,
            "constraint_leakage_detected": True
        })
        return data


class ValidationError(LWCEError):
    """
    Request validation error exception.

    Raised when request parameters fail validation checks.
    """
    pass


class NetworkError(LWCEError):
    """
    Network communication error exception.

    Raised when network connectivity issues prevent API communication.
    """
    pass


class TimeoutError(NetworkError):
    """
    Request timeout error exception.

    Raised when API requests exceed the configured timeout duration.
    """

    def __init__(self, message: str, timeout_duration: float = None, **kwargs):
        super().__init__(message, **kwargs)
        self.timeout_duration = timeout_duration

    def to_dict(self):
        data = super().to_dict()
        data["timeout_duration"] = self.timeout_duration
        return data


class RateLimitError(LWCEError):
    """
    API rate limit exceeded exception.

    Raised when request rate exceeds API rate limits.
    """

    def __init__(self, message: str, retry_after: int = None, **kwargs):
        super().__init__(message, **kwargs)
        self.retry_after = retry_after

    def to_dict(self):
        data = super().to_dict()
        data["retry_after_seconds"] = self.retry_after
        return data


class ServerError(LWCEError):
    """
    Server-side error exception.

    Raised when the LWCE API server encounters internal errors.
    """

    def __init__(self, message: str, status_code: int = None, **kwargs):
        super().__init__(message, **kwargs)
        self.status_code = status_code

    def to_dict(self):
        data = super().to_dict()
        data["status_code"] = self.status_code
        return data


class ConfigurationError(LWCEError):
    """
    Client configuration error exception.

    Raised when client configuration is invalid or incomplete.
    """
    pass


class StreamingError(LWCEError):
    """
    Real-time streaming error exception.

    Raised when WebSocket streaming encounters issues.
    """

    def __init__(self, message: str, stream_id: str = None, **kwargs):
        super().__init__(message, **kwargs)
        self.stream_id = stream_id

    def to_dict(self):
        data = super().to_dict()
        data["stream_id"] = self.stream_id
        return data


class CompilationError(LWCEError):
    """
    LWL compilation error exception.

    Raised when LWL source code compilation fails.
    """

    def __init__(self, message: str, compilation_errors: list = None, **kwargs):
        super().__init__(message, **kwargs)
        self.compilation_errors = compilation_errors or []

    def to_dict(self):
        data = super().to_dict()
        data["compilation_errors"] = self.compilation_errors
        return data


class SaturationError(LWCEError):
    """
    Limit saturation reached exception.

    Raised when limit processing reaches natural saturation termination.
    This is NOT an error condition - it's the expected termination state.
    """

    def __init__(self, message: str, saturation_level: float = None,
                 processing_duration: float = None, **kwargs):
        super().__init__(message, **kwargs)
        self.saturation_level = saturation_level
        self.processing_duration = processing_duration
        self.is_expected_termination = True

    def to_dict(self):
        data = super().to_dict()
        data.update({
            "saturation_level": self.saturation_level,
            "processing_duration": self.processing_duration,
            "is_expected_termination": self.is_expected_termination,
            "natural_termination": True
        })
        return data


# Exception hierarchy mapping for automatic error classification
EXCEPTION_HIERARCHY = {
    AuthenticationError: ["auth", "authentication", "login"],
    PermissionError: ["permission", "access", "forbidden", "unauthorized"],
    ConstraintLeakageError: ["constraint", "leakage", "violation", "hard-fail"],
    ValidationError: ["validation", "invalid", "parameter", "request"],
    NetworkError: ["network", "connection", "connectivity"],
    TimeoutError: ["timeout", "timed out", "delay"],
    RateLimitError: ["rate limit", "throttle", "quota"],
    ServerError: ["server", "internal", "backend"],
    ConfigurationError: ["config", "configuration", "setup"],
    StreamingError: ["stream", "websocket", "real-time"],
    CompilationError: ["compile", "compilation", "lwl", "syntax"],
    SaturationError: ["saturation", "termination", "complete", "finished"]
}


def classify_error(error_message: str) -> type:
    """
    Classify error message into appropriate exception type.

    Args:
        error_message: Error message to classify

    Returns:
        Appropriate exception class
    """
    message_lower = error_message.lower()

    for exception_class, keywords in EXCEPTION_HIERARCHY.items():
        if any(keyword in message_lower for keyword in keywords):
            return exception_class

    return LWCEError


def create_error_from_response(status_code: int, response_data: dict) -> LWCEError:
    """
    Create appropriate exception from HTTP response.

    Args:
        status_code: HTTP status code
        response_data: Response JSON data

    Returns:
        Appropriate LWCE exception instance
    """
    message = response_data.get("message", f"HTTP {status_code} error")
    code = response_data.get("code", "")
    details = response_data.get("details", {})
    trace_id = response_data.get("trace_id")

    # Classify based on status code and response content
    if status_code == 401:
        return AuthenticationError(message, details, trace_id)
    elif status_code == 403:
        return PermissionError(message, details, trace_id)
    elif status_code == 422 and "constraint" in code.lower():
        return ConstraintLeakageError(message, details, trace_id)
    elif status_code == 400:
        return ValidationError(message, details, trace_id)
    elif status_code == 429:
        retry_after = details.get("retry_after")
        return RateLimitError(message, retry_after, details, trace_id)
    elif status_code >= 500:
        return ServerError(message, status_code, details, trace_id)
    elif "saturation" in code.lower():
        saturation_level = details.get("saturation_level")
        processing_duration = details.get("processing_duration")
        return SaturationError(message, saturation_level, processing_duration, details, trace_id)
    else:
        # Use message classification
        exception_class = classify_error(message)
        return exception_class(message, details, trace_id)
