"""
LWCE Async Client - Asynchronous API Client
===========================================

Asynchronous client for the LWCE API with concurrent processing,
streaming support, and non-blocking operations.

Author: LWCE Core Team
"""

import asyncio
import json
import time
import logging
from typing import Dict, List, Any, Optional, Union, AsyncIterator
from dataclasses import dataclass, asdict
from urllib.parse import urljoin
import aiohttp
from aiohttp import ClientTimeout, ClientSession
import aiofiles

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
class AsyncClientConfig:
    """Async LWCE client configuration"""
    base_url: str = "https://api.lwce.engine/v1"
    api_key: Optional[str] = None
    jwt_token: Optional[str] = None
    timeout: float = 30.0
    max_retries: int = 3
    retry_backoff: float = 1.0
    verify_ssl: bool = True
    user_agent: str = f"lwce-async-python-client/{__import__('lwce_client').__version__}"
    debug: bool = False
    connection_pool_size: int = 20
    keepalive_timeout: float = 60.0

    def __post_init__(self):
        if not self.base_url.endswith('/v1'):
            self.base_url = urljoin(self.base_url.rstrip('/') + '/', 'v1')


class LWCEAsyncClient:
    """
    Asynchronous LWCE API client with concurrent processing capabilities.

    Provides async/await interface to all LWCE API endpoints with:
    - Concurrent request processing
    - WebSocket streaming support
    - Connection pooling
    - Non-blocking operations
    - Automatic retries
    """

    def __init__(self, config: Optional[AsyncClientConfig] = None):
        """
        Initialize the async LWCE client.

        Args:
            config: Client configuration. If None, uses environment variables.
        """
        self.config = config or self._load_config_from_env()
        self.session: Optional[ClientSession] = None
        self._session_lock = asyncio.Lock()

        if self.config.debug:
            logging.basicConfig(level=logging.DEBUG)
            logger.setLevel(logging.DEBUG)

        logger.info(f"Initialized async LWCE client for {self.config.base_url}")

    @staticmethod
    def _load_config_from_env() -> AsyncClientConfig:
        """Load configuration from environment variables"""
        import os
        return AsyncClientConfig(
            base_url=os.getenv("LWCE_BASE_URL", "https://api.lwce.engine/v1"),
            api_key=os.getenv("LWCE_API_KEY"),
            jwt_token=os.getenv("LWCE_JWT_TOKEN"),
            timeout=float(os.getenv("LWCE_TIMEOUT", "30.0")),
            max_retries=int(os.getenv("LWCE_MAX_RETRIES", "3")),
            verify_ssl=os.getenv("LWCE_VERIFY_SSL", "true").lower() == "true",
            debug=os.getenv("LWCE_DEBUG", "false").lower() == "true",
            connection_pool_size=int(os.getenv("LWCE_CONNECTION_POOL_SIZE", "20")),
            keepalive_timeout=float(os.getenv("LWCE_KEEPALIVE_TIMEOUT", "60.0"))
        )

    async def _ensure_session(self) -> ClientSession:
        """Ensure HTTP session is initialized"""
        async with self._session_lock:
            if self.session is None or self.session.closed:
                timeout = ClientTimeout(total=self.config.timeout)
                connector = aiohttp.TCPConnector(
                    limit=self.config.connection_pool_size,
                    keepalive_timeout=self.config.keepalive_timeout,
                    verify_ssl=self.config.verify_ssl
                )

                self.session = ClientSession(
                    connector=connector,
                    timeout=timeout,
                    headers={
                        "User-Agent": self.config.user_agent,
                        "Accept": "application/json",
                        "Content-Type": "application/json"
                    }
                )

                # Add authentication
                if self.config.api_key:
                    self.session.headers["X-API-Key"] = self.config.api_key
                elif self.config.jwt_token:
                    self.session.headers["Authorization"] = f"Bearer {self.config.jwt_token}"

        return self.session

    async def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """
        Make async HTTP request with error handling and retries.

        Args:
            method: HTTP method
            endpoint: API endpoint (without base URL)
            **kwargs: Additional request parameters

        Returns:
            JSON response data

        Raises:
            Various LWCE-specific exceptions
        """
        session = await self._ensure_session()
        url = urljoin(self.config.base_url + '/', endpoint.lstrip('/'))

        # Implement retry logic
        last_exception = None
        for attempt in range(self.config.max_retries + 1):
            try:
                logger.debug(f"Making {method} request to {url} (attempt {attempt + 1})")
                start_time = time.time()

                async with session.request(method, url, **kwargs) as response:
                    request_time = time.time() - start_time
                    logger.debug(f"Request completed in {request_time:.3f}s with status {response.status}")

                    return await self._handle_response(response)

            except (aiohttp.ClientError, asyncio.TimeoutError) as e:
                last_exception = e
                if attempt < self.config.max_retries:
                    wait_time = self.config.retry_backoff * (2 ** attempt)
                    logger.warning(f"Request failed (attempt {attempt + 1}), retrying in {wait_time:.1f}s: {e}")
                    await asyncio.sleep(wait_time)
                else:
                    if isinstance(e, asyncio.TimeoutError):
                        raise TimeoutError(f"Request to {endpoint} timed out after {self.config.timeout}s")
                    else:
                        raise NetworkError(f"Request error: {e}")
            except Exception as e:
                last_exception = e
                logger.error(f"Unexpected error in request: {e}")
                break

        raise NetworkError(f"Request failed after {self.config.max_retries + 1} attempts: {last_exception}")

    async def _handle_response(self, response: aiohttp.ClientResponse) -> Dict[str, Any]:
        """Handle HTTP response and raise appropriate exceptions"""
        try:
            response.raise_for_status()

            if response.status == 204:  # No Content
                return {}

            return await response.json()

        except aiohttp.ClientResponseError:
            error_data = await response.json() if response.content else {}

            if response.status == 401:
                raise AuthenticationError(error_data.get("message", "Authentication required"))
            elif response.status == 403:
                raise PermissionError(error_data.get("message", "Insufficient permissions"))
            elif response.status == 422 and "constraint" in error_data.get("code", "").lower():
                raise ConstraintLeakageError(error_data.get("message", "Constraint leakage detected"))
            elif response.status == 400:
                raise ValidationError(error_data.get("message", "Invalid request"))
            else:
                raise LWCEError(error_data.get("message", f"HTTP {response.status} error"))

    # =========================================================================
    # ASYNC LIMIT MANAGEMENT ENDPOINTS
    # =========================================================================

    async def create_limit(self, limit: LimitDefinition) -> LimitDefinition:
        """
        Create a new limit entity asynchronously.

        Args:
            limit: Limit definition to create

        Returns:
            Created limit definition
        """
        data = asdict(limit)
        response = await self._make_request("POST", "/limits", json=data)
        return LimitDefinition(**response)

    async def get_limit(self, limit_id: str) -> LimitDefinition:
        """
        Get detailed information about a specific limit asynchronously.

        Args:
            limit_id: Unique limit identifier

        Returns:
            Limit definition
        """
        response = await self._make_request("GET", f"/limits/{limit_id}")
        return LimitDefinition(**response)

    async def list_limits(self,
                         limit_type: Optional[str] = None,
                         status: Optional[str] = None,
                         limit: int = 100,
                         offset: int = 0) -> Dict[str, Any]:
        """
        List active limits asynchronously with optional filtering.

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

        return await self._make_request("GET", "/limits", params=params)

    async def update_limit(self, limit_id: str, updates: Dict[str, Any]) -> LimitDefinition:
        """
        Update an existing limit asynchronously.

        Args:
            limit_id: Unique limit identifier
            updates: Properties to update

        Returns:
            Updated limit definition
        """
        response = await self._make_request("PUT", f"/limits/{limit_id}", json=updates)
        return LimitDefinition(**response)

    async def delete_limit(self, limit_id: str) -> None:
        """
        Remove a limit asynchronously.

        Args:
            limit_id: Unique limit identifier
        """
        await self._make_request("DELETE", f"/limits/{limit_id}")

    # =========================================================================
    # ASYNC PROCESSING ENDPOINTS
    # =========================================================================

    async def process_limit_cycle(self,
                                 input_data: List[float],
                                 enable_analytics: bool = True,
                                 enable_optimization: bool = True,
                                 enable_learning: bool = True,
                                 enable_prediction: bool = True,
                                 enable_resilience: bool = True,
                                 optimization_level: int = 1,
                                 real_time_mode: bool = False) -> ProcessingResult:
        """
        Execute limit processing cycle asynchronously with advanced features.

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

        response = await self._make_request("POST", "/process", json=payload)
        return ProcessingResult(**response)

    # =========================================================================
    # ASYNC LWL DSL ENDPOINTS
    # =========================================================================

    async def compile_lwl(self,
                         code: str,
                         target: str = "PYTHON_DICT",
                         optimization_level: int = 1) -> CompilationResult:
        """
        Compile LWL source code asynchronously.

        Args:
            code: LWL source code
            target: Compilation target format
            optimization_level: Code optimization level

        Returns:
            Compilation result
        """
        from .models import CompilationTarget
        payload = LWLSrcCode(
            code=code,
            target=CompilationTarget(target),
            optimization_level=optimization_level
        )

        response = await self._make_request("POST", "/lwl/compile", json=asdict(payload))
        return CompilationResult(**response)

    async def execute_lwl(self,
                         code: str,
                         target: str = "PYTHON_DICT",
                         optimization_level: int = 1) -> Dict[str, Any]:
        """
        Compile and execute LWL code asynchronously.

        Args:
            code: LWL source code
            target: Compilation target format
            optimization_level: Code optimization level

        Returns:
            Dictionary containing compilation and execution results
        """
        from .models import CompilationTarget
        payload = LWLSrcCode(
            code=code,
            target=CompilationTarget(target),
            optimization_level=optimization_level
        )

        return await self._make_request("POST", "/lwl/execute", json=asdict(payload))

    # =========================================================================
    # ASYNC MONITORING ENDPOINTS
    # =========================================================================

    async def get_metrics(self,
                         since: Optional[str] = None,
                         metrics: Optional[List[str]] = None) -> MetricsSnapshot:
        """
        Retrieve system metrics asynchronously.

        Args:
            since: Return metrics since this timestamp
            metrics: Types of metrics to include

        Returns:
            Current system metrics snapshot
        """
        params = {}
        if since:
            params["since"] = since
        if metrics:
            params["metrics"] = metrics

        response = await self._make_request("GET", "/metrics", params=params)
        return MetricsSnapshot(**response)

    # =========================================================================
    # CONCURRENT OPERATIONS
    # =========================================================================

    async def process_multiple_cycles(self,
                                    input_datasets: List[List[float]],
                                    max_concurrent: int = 5) -> List[ProcessingResult]:
        """
        Process multiple limit cycles concurrently.

        Args:
            input_datasets: List of input datasets to process
            max_concurrent: Maximum concurrent operations

        Returns:
            List of processing results
        """
        semaphore = asyncio.Semaphore(max_concurrent)

        async def process_with_semaphore(input_data):
            async with semaphore:
                return await self.process_limit_cycle(input_data)

        tasks = [process_with_semaphore(data) for data in input_datasets]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Handle exceptions in results
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Processing failed for dataset {i}: {result}")
                # Create error result
                processed_results.append(ProcessingResult(
                    cycle_id=f"failed_{i}",
                    status="ERROR",
                    timestamp=time.time(),
                    trace_id=f"error_{i}"
                ))
            else:
                processed_results.append(result)

        return processed_results

    async def batch_create_limits(self, limits: List[LimitDefinition]) -> List[Union[LimitDefinition, Exception]]:
        """
        Create multiple limits concurrently.

        Args:
            limits: List of limit definitions to create

        Returns:
            List of created limits or exceptions
        """
        async def create_with_error_handling(limit):
            try:
                return await self.create_limit(limit)
            except Exception as e:
                logger.error(f"Failed to create limit {limit.id}: {e}")
                return e

        tasks = [create_with_error_handling(limit) for limit in limits]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        return results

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
        if self.session:
            if token_type.lower() == "bearer":
                self.session.headers["Authorization"] = f"Bearer {token}"
            elif token_type.lower() == "api-key":
                self.session.headers["X-API-Key"] = token
            else:
                self.session.headers["Authorization"] = f"{token_type} {token}"

    async def close(self) -> None:
        """Close the HTTP session"""
        async with self._session_lock:
            if self.session and not self.session.closed:
                await self.session.close()
                self.session = None

    async def __aenter__(self):
        """Async context manager entry"""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close()
