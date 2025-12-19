"""
LWCE Python Client - Synchronous API Client
===========================================

Synchronous client for the LWCE API with comprehensive error handling,
authentication, and advanced features.

Author: LWCE Core Team
"""

import json
import time
import logging
from typing import Dict, List, Any, Optional, Union, Iterator
from dataclasses import dataclass, asdict
from urllib.parse import urljoin, urlencode
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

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

logger = logging.getLogger(__name__)


@dataclass
class ClientConfig:
    """LWCE client configuration"""
    base_url: str = "https://api.lwce.engine/v1"
    api_key: Optional[str] = None
    jwt_token: Optional[str] = None
    timeout: float = 30.0
    max_retries: int = 3
    retry_backoff: float = 1.0
    verify_ssl: bool = True
    user_agent: str = f"lwce-python-client/{__import__('lwce_client').__version__}"
    debug: bool = False

    def __post_init__(self):
        if not self.base_url.endswith('/v1'):
            self.base_url = urljoin(self.base_url.rstrip('/') + '/', 'v1')


class LWCEClient:
    """
    Synchronous LWCE API client with comprehensive functionality.

    Provides a complete interface to all LWCE API endpoints with:
    - Automatic authentication
    - Request retry logic
    - Response validation
    - Streaming support
    - Error handling
    - Logging
    """

    def __init__(self, config: Optional[ClientConfig] = None):
        """
        Initialize the LWCE client.

        Args:
            config: Client configuration. If None, uses environment variables.
        """
        self.config = config or self._load_config_from_env()
        self.session = self._create_session()

        if self.config.debug:
            logging.basicConfig(level=logging.DEBUG)
            logger.setLevel(logging.DEBUG)

        logger.info(f"Initialized LWCE client for {self.config.base_url}")

    @staticmethod
    def _load_config_from_env() -> ClientConfig:
        """Load configuration from environment variables"""
        import os
        return ClientConfig(
            base_url=os.getenv("LWCE_BASE_URL", "https://api.lwce.engine/v1"),
            api_key=os.getenv("LWCE_API_KEY"),
            jwt_token=os.getenv("LWCE_JWT_TOKEN"),
            timeout=float(os.getenv("LWCE_TIMEOUT", "30.0")),
            max_retries=int(os.getenv("LWCE_MAX_RETRIES", "3")),
            verify_ssl=os.getenv("LWCE_VERIFY_SSL", "true").lower() == "true",
            debug=os.getenv("LWCE_DEBUG", "false").lower() == "true"
        )

    def _create_session(self) -> requests.Session:
        """Create configured HTTP session"""
        session = requests.Session()

        # Configure retry strategy
        retry_strategy = Retry(
            total=self.config.max_retries,
            backoff_factor=self.config.retry_backoff,
            status_forcelist=[429, 500, 502, 503, 504],
            method_whitelist=["HEAD", "GET", "OPTIONS", "POST", "PUT", "DELETE"]
        )

        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)

        # Set default headers
        session.headers.update({
            "User-Agent": self.config.user_agent,
            "Accept": "application/json",
            "Content-Type": "application/json"
        })

        # Add authentication
        if self.config.api_key:
            session.headers["X-API-Key"] = self.config.api_key
        elif self.config.jwt_token:
            session.headers["Authorization"] = f"Bearer {self.config.jwt_token}"

        session.verify = self.config.verify_ssl

        return session

    def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """
        Make HTTP request with error handling and retries.

        Args:
            method: HTTP method
            endpoint: API endpoint (without base URL)
            **kwargs: Additional request parameters

        Returns:
            JSON response data

        Raises:
            Various LWCE-specific exceptions
        """
        url = urljoin(self.config.base_url + '/', endpoint.lstrip('/'))

        # Set default timeout
        kwargs.setdefault('timeout', self.config.timeout)

        try:
            logger.debug(f"Making {method} request to {url}")
            start_time = time.time()

            response = self.session.request(method, url, **kwargs)

            request_time = time.time() - start_time
            logger.debug(f"Request completed in {request_time:.3f}s with status {response.status_code}")

            return self._handle_response(response)

        except requests.exceptions.Timeout:
            raise TimeoutError(f"Request to {endpoint} timed out after {self.config.timeout}s")
        except requests.exceptions.ConnectionError as e:
            raise NetworkError(f"Connection error: {e}")
        except requests.exceptions.RequestException as e:
            raise NetworkError(f"Request error: {e}")

    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        """Handle HTTP response and raise appropriate exceptions"""
        try:
            response.raise_for_status()

            if response.status_code == 204:  # No Content
                return {}

            return response.json()

        except requests.exceptions.HTTPError:
            error_data = response.json() if response.content else {}

            if response.status_code == 401:
                raise AuthenticationError(error_data.get("message", "Authentication required"))
            elif response.status_code == 403:
                raise PermissionError(error_data.get("message", "Insufficient permissions"))
            elif response.status_code == 422 and "constraint" in error_data.get("code", "").lower():
                raise ConstraintLeakageError(error_data.get("message", "Constraint leakage detected"))
            elif response.status_code == 400:
                raise ValidationError(error_data.get("message", "Invalid request"))
            else:
                raise LWCEError(error_data.get("message", f"HTTP {response.status_code} error"))

    # =========================================================================
    # HEALTH AND SYSTEM ENDPOINTS
    # =========================================================================

    def health_check(self) -> Dict[str, Any]:
        """
        Check system health status.

        Returns:
            Health status information
        """
        return self._make_request("GET", "/health")

    # =========================================================================
    # LIMIT MANAGEMENT ENDPOINTS
    # =========================================================================

    def list_limits(self,
                   limit_type: Optional[str] = None,
                   status: Optional[str] = None,
                   limit: int = 100,
                   offset: int = 0) -> Dict[str, Any]:
        """
        List active limits with optional filtering.

        Args:
            limit_type: Filter by limit type
            status: Filter by limit status
            limit: Maximum number of results
            offset: Pagination offset

        Returns:
            Dictionary containing limits list and pagination info
        """
        params = {}
        if limit_type:
            params["type"] = limit_type
        if status:
            params["status"] = status
        if limit != 100:
            params["limit"] = limit
        if offset > 0:
            params["offset"] = offset

        return self._make_request("GET", "/limits", params=params)

    def create_limit(self, limit: LimitDefinition) -> LimitDefinition:
        """
        Create a new limit entity.

        Args:
            limit: Limit definition to create

        Returns:
            Created limit definition

        Raises:
            ConstraintLeakageError: If constraint leakage is detected
        """
        data = asdict(limit)
        response = self._make_request("POST", "/limits", json=data)
        return LimitDefinition(**response)

    def get_limit(self, limit_id: str) -> LimitDefinition:
        """
        Get detailed information about a specific limit.

        Args:
            limit_id: Unique limit identifier

        Returns:
            Limit definition
        """
        response = self._make_request("GET", f"/limits/{limit_id}")
        return LimitDefinition(**response)

    def update_limit(self, limit_id: str, updates: Dict[str, Any]) -> LimitDefinition:
        """
        Update an existing limit's properties.

        Args:
            limit_id: Unique limit identifier
            updates: Properties to update

        Returns:
            Updated limit definition
        """
        response = self._make_request("PUT", f"/limits/{limit_id}", json=updates)
        return LimitDefinition(**response)

    def delete_limit(self, limit_id: str) -> None:
        """
        Remove a limit from the system.

        Args:
            limit_id: Unique limit identifier
        """
        self._make_request("DELETE", f"/limits/{limit_id}")

    # =========================================================================
    # PROCESSING ENDPOINTS
    # =========================================================================

    def process_limit_cycle(self,
                           input_data: List[float],
                           enable_analytics: bool = True,
                           enable_optimization: bool = True,
                           enable_learning: bool = True,
                           enable_prediction: bool = True,
                           enable_resilience: bool = True,
                           optimization_level: int = 1,
                           real_time_mode: bool = False) -> ProcessingResult:
        """
        Execute a complete limit processing cycle with advanced features.

        Args:
            input_data: Input data for limit processing
            enable_analytics: Enable advanced analytics
            enable_optimization: Enable optimization algorithms
            enable_learning: Enable machine learning adaptation
            enable_prediction: Enable predictive modeling
            enable_resilience: Enable fault tolerance features
            optimization_level: Optimization level (0-3)
            real_time_mode: Enable real-time processing mode

        Returns:
            Processing result with comprehensive analytics
        """
        payload = {
            "input_data": input_data,
            "processing_options": {
                "enable_analytics": enable_analytics,
                "enable_optimization": enable_optimization,
                "enable_learning": enable_learning,
                "enable_prediction": enable_prediction,
                "enable_resilience": enable_resilience,
                "optimization_level": optimization_level,
                "real_time_mode": real_time_mode
            }
        }

        response = self._make_request("POST", "/process", json=payload)
        return ProcessingResult(**response)

    # =========================================================================
    # LWL DSL ENDPOINTS
    # =========================================================================

    def compile_lwl(self,
                   code: str,
                   target: str = "PYTHON_DICT",
                   optimization_level: int = 1) -> CompilationResult:
        """
        Compile LWL source code into executable limit configurations.

        Args:
            code: LWL source code
            target: Compilation target format
            optimization_level: Code optimization level

        Returns:
            Compilation result
        """
        payload = LWLSrcCode(
            code=code,
            target=target,
            optimization_level=optimization_level
        )

        response = self._make_request("POST", "/lwl/compile", json=asdict(payload))
        return CompilationResult(**response)

    def execute_lwl(self,
                   code: str,
                   target: str = "PYTHON_DICT",
                   optimization_level: int = 1) -> Dict[str, Any]:
        """
        Compile and immediately execute LWL source code.

        Args:
            code: LWL source code
            target: Compilation target format
            optimization_level: Code optimization level

        Returns:
            Dictionary containing compilation and execution results
        """
        payload = LWLSrcCode(
            code=code,
            target=target,
            optimization_level=optimization_level
        )

        return self._make_request("POST", "/lwl/execute", json=asdict(payload))

    # =========================================================================
    # MONITORING ENDPOINTS
    # =========================================================================

    def get_metrics(self,
                   since: Optional[str] = None,
                   metrics: Optional[List[str]] = None) -> MetricsSnapshot:
        """
        Retrieve current system metrics and performance indicators.

        Args:
            since: Return metrics since this timestamp (ISO format)
            metrics: Types of metrics to include

        Returns:
            Current system metrics snapshot
        """
        params = {}
        if since:
            params["since"] = since
        if metrics:
            params["metrics"] = metrics

        response = self._make_request("GET", "/metrics", params=params)
        return MetricsSnapshot(**response)

    def stream_metrics(self, config: StreamConfig) -> Iterator[Dict[str, Any]]:
        """
        Stream real-time metrics using WebSocket connection.

        Args:
            config: Stream configuration

        Yields:
            Real-time metric updates

        Note: This is a placeholder for WebSocket streaming implementation.
        In a real implementation, this would use websockets library.
        """
        # Placeholder implementation
        # Real implementation would establish WebSocket connection
        raise NotImplementedError("WebSocket streaming requires additional dependencies")

    # =========================================================================
    # OPTIMIZATION ENDPOINTS
    # =========================================================================

    def get_optimization_suggestions(self,
                                   analysis_scope: List[str] = None,
                                   time_window: str = "24h") -> Dict[str, Any]:
        """
        Get optimization suggestions based on system analysis.

        Args:
            analysis_scope: Areas to analyze (performance, scalability, etc.)
            time_window: Time window for analysis

        Returns:
            Optimization suggestions with priorities and impact estimates
        """
        if analysis_scope is None:
            analysis_scope = ["performance"]

        payload = {
            "analysis_scope": analysis_scope,
            "time_window": time_window
        }

        return self._make_request("POST", "/optimization/suggest", json=payload)

    # =========================================================================
    # TESTING ENDPOINTS
    # =========================================================================

    def run_chaos_test(self,
                      experiment_type: str,
                      duration_seconds: int = 60,
                      intensity: str = "medium",
                      target_components: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Execute chaos engineering test (requires admin privileges).

        Args:
            experiment_type: Type of chaos experiment
            duration_seconds: Test duration
            intensity: Test intensity level
            target_components: Specific components to target

        Returns:
            Chaos test initiation response
        """
        payload = {
            "experiment_type": experiment_type,
            "duration_seconds": duration_seconds,
            "intensity": intensity
        }

        if target_components:
            payload["target_components"] = target_components

        return self._make_request("POST", "/chaos/test", json=payload)

    # =========================================================================
    # ADMINISTRATION ENDPOINTS
    # =========================================================================

    def validate_constraint_freedom(self) -> Dict[str, Any]:
        """
        Perform comprehensive constraint freedom validation (admin only).

        Returns:
            Validation results with any detected violations
        """
        return self._make_request("POST", "/admin/constraint-freedom/validate")

    def reset_system(self,
                    confirmation_code: str,
                    reason: str,
                    preserve_data: bool = True) -> Dict[str, Any]:
        """
        Perform complete system reset (admin only, emergency use only).

        Args:
            confirmation_code: Confirmation code for emergency reset
            reason: Reason for system reset
            preserve_data: Whether to preserve persistent data

        Returns:
            Reset operation initiation response
        """
        payload = {
            "confirmation_code": confirmation_code,
            "reason": reason,
            "preserve_data": preserve_data
        }

        return self._make_request("POST", "/admin/system/reset", json=payload)

    # =========================================================================
    # UTILITY METHODS
    # =========================================================================

    def set_auth_token(self, token: str, token_type: str = "Bearer") -> None:
        """
        Set authentication token.

        Args:
            token: Authentication token
            token_type: Token type (Bearer, API-Key, etc.)
        """
        if token_type.lower() == "bearer":
            self.session.headers["Authorization"] = f"Bearer {token}"
        elif token_type.lower() == "api-key":
            self.session.headers["X-API-Key"] = token
        else:
            self.session.headers["Authorization"] = f"{token_type} {token}"

    def set_timeout(self, timeout: float) -> None:
        """
        Set request timeout.

        Args:
            timeout: Timeout in seconds
        """
        self.config.timeout = timeout

    def enable_debug_mode(self) -> None:
        """Enable debug logging and additional error details."""
        self.config.debug = True
        logger.setLevel(logging.DEBUG)

        # Add request/response logging
        def log_request(response, *args, **kwargs):
            logger.debug(f"Request: {response.request.method} {response.request.url}")
            if response.request.body:
                logger.debug(f"Request Body: {response.request.body}")

        def log_response(response, *args, **kwargs):
            logger.debug(f"Response: {response.status_code} {response.reason}")
            if response.content:
                logger.debug(f"Response Body: {response.content[:500]}...")

        self.session.hooks['response'].append(log_request)
        self.session.hooks['response'].append(log_response)

    def __enter__(self):
        """Context manager entry"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.session.close()
