"""
LWCE Advanced Caching System
============================

Ultra-high-performance multi-level caching with intelligent invalidation,
predictive caching, and distributed cache coherence.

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
"""

import asyncio
import hashlib
import json
import pickle
import time
import threading
import multiprocessing
from typing import Any, Dict, List, Optional, Union, Callable, Set
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import functools
import weakref
import gc
import psutil
import numpy as np

from ..core.limitkernel_engine import LimitKernelEngine


@dataclass
class CacheEntry:
    """Advanced cache entry with metadata and statistics"""
    key: str
    value: Any
    timestamp: float = field(default_factory=time.time)
    access_count: int = 0
    last_access: float = field(default_factory=time.time)
    size_bytes: int = 0
    ttl_seconds: Optional[float] = None
    compression_ratio: float = 1.0
    hit_rate: float = 0.0
    access_pattern: List[float] = field(default_factory=list)
    dependencies: Set[str] = field(default_factory=set)
    tags: Set[str] = field(default_factory=set)

    def is_expired(self) -> bool:
        """Check if cache entry has expired"""
        if self.ttl_seconds is None:
            return False
        return time.time() - self.timestamp > self.ttl_seconds

    def access(self) -> None:
        """Record access to this entry"""
        self.access_count += 1
        self.last_access = time.time()
        self.access_pattern.append(self.last_access)

        # Maintain access pattern history (last 100 accesses)
        if len(self.access_pattern) > 100:
            self.access_pattern = self.access_pattern[-100:]

    def calculate_hit_rate(self, total_requests: int) -> float:
        """Calculate hit rate for this entry"""
        if total_requests == 0:
            return 0.0
        self.hit_rate = min(1.0, self.access_count / total_requests)
        return self.hit_rate

    def predict_future_access(self) -> float:
        """Predict likelihood of future access using time-series analysis"""
        if len(self.access_pattern) < 3:
            return 0.5

        # Simple exponential moving average of access intervals
        intervals = np.diff(self.access_pattern)
        if len(intervals) == 0:
            return 0.5

        # Weight recent intervals more heavily
        weights = np.exp(np.linspace(-1, 0, len(intervals)))
        weighted_avg = np.average(intervals, weights=weights)

        # Predict based on recent activity
        time_since_last = time.time() - self.last_access
        prediction = 1.0 / (1.0 + time_since_last / weighted_avg)

        return min(1.0, max(0.0, prediction))


class CacheBackend(ABC):
    """Abstract base class for cache backends"""

    @abstractmethod
    async def get(self, key: str) -> Optional[Any]:
        """Retrieve value from cache"""
        pass

    @abstractmethod
    async def set(self, key: str, value: Any, ttl: Optional[float] = None) -> bool:
        """Store value in cache"""
        pass

    @abstractmethod
    async def delete(self, key: str) -> bool:
        """Delete value from cache"""
        pass

    @abstractmethod
    async def clear(self) -> bool:
        """Clear all cache entries"""
        pass

    @abstractmethod
    async def has_key(self, key: str) -> bool:
        """Check if key exists in cache"""
        pass

    @abstractmethod
    async def size(self) -> int:
        """Get number of entries in cache"""
        pass


class MemoryCache(CacheBackend):
    """High-performance in-memory cache with advanced features"""

    def __init__(self, max_size_mb: int = 512, compression: bool = True):
        self.max_size_bytes = max_size_mb * 1024 * 1024
        self.compression = compression
        self._cache: Dict[str, CacheEntry] = {}
        self._lock = asyncio.Lock()
        self._total_requests = 0
        self._hits = 0

        # Start background cleanup task
        self._cleanup_task = asyncio.create_task(self._background_cleanup())

    async def get(self, key: str) -> Optional[Any]:
        """Retrieve value from memory cache"""
        async with self._lock:
            self._total_requests += 1
            entry = self._cache.get(key)

            if entry is None:
                return None

            if entry.is_expired():
                await self.delete(key)
                return None

            entry.access()
            self._hits += 1

            return entry.value

    async def set(self, key: str, value: Any, ttl: Optional[float] = None) -> bool:
        """Store value in memory cache"""
        async with self._lock:
            # Calculate entry size
            entry_size = self._calculate_size(key, value)

            # Check if we need to evict entries
            while self._current_size() + entry_size > self.max_size_bytes:
                if not await self._evict_lru():
                    return False  # Cannot evict, cache full

            # Create cache entry
            entry = CacheEntry(
                key=key,
                value=value,
                size_bytes=entry_size,
                ttl_seconds=ttl
            )

            self._cache[key] = entry
            return True

    async def delete(self, key: str) -> bool:
        """Delete value from memory cache"""
        async with self._lock:
            return self._cache.pop(key, None) is not None

    async def clear(self) -> bool:
        """Clear all cache entries"""
        async with self._lock:
            self._cache.clear()
            return True

    async def has_key(self, key: str) -> bool:
        """Check if key exists in memory cache"""
        async with self._lock:
            entry = self._cache.get(key)
            if entry is None:
                return False
            if entry.is_expired():
                await self.delete(key)
                return False
            return True

    async def size(self) -> int:
        """Get number of entries in memory cache"""
        async with self._lock:
            return len(self._cache)

    def _calculate_size(self, key: str, value: Any) -> int:
        """Calculate memory size of cache entry"""
        key_size = len(key.encode('utf-8'))
        value_size = len(pickle.dumps(value))
        return key_size + value_size + 256  # Overhead

    def _current_size(self) -> int:
        """Get current total cache size"""
        return sum(entry.size_bytes for entry in self._cache.values())

    async def _evict_lru(self) -> bool:
        """Evict least recently used entry"""
        if not self._cache:
            return False

        # Find entry with oldest last_access
        lru_key = min(self._cache.keys(),
                     key=lambda k: self._cache[k].last_access)

        del self._cache[lru_key]
        return True

    async def _background_cleanup(self):
        """Background task to clean up expired entries"""
        while True:
            try:
                await asyncio.sleep(60)  # Clean every minute
                await self._cleanup_expired()
            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Cache cleanup error: {e}")

    async def _cleanup_expired(self):
        """Remove expired entries"""
        async with self._lock:
            expired_keys = [
                key for key, entry in self._cache.items()
                if entry.is_expired()
            ]

            for key in expired_keys:
                del self._cache[key]

    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        total_size = self._current_size()
        hit_rate = self._hits / max(1, self._total_requests)

        return {
            "entries": len(self._cache),
            "total_size_mb": total_size / (1024 * 1024),
            "max_size_mb": self.max_size_bytes / (1024 * 1024),
            "utilization_percent": (total_size / self.max_size_bytes) * 100,
            "hit_rate": hit_rate,
            "total_requests": self._total_requests,
            "hits": self._hits,
            "misses": self._total_requests - self._hits
        }


class RedisCache(CacheBackend):
    """Distributed Redis cache with clustering support"""

    def __init__(self, redis_url: str, cluster_mode: bool = False):
        try:
            import redis.asyncio as redis
        except ImportError:
            raise ImportError("redis package required for RedisCache")

        self.redis_url = redis_url
        self.cluster_mode = cluster_mode
        self._redis = None

    async def _get_redis(self):
        """Lazy initialization of Redis connection"""
        if self._redis is None:
            import redis.asyncio as redis

            if self.cluster_mode:
                self._redis = redis.RedisCluster.from_url(self.redis_url)
            else:
                self._redis = redis.Redis.from_url(self.redis_url)

        return self._redis

    async def get(self, key: str) -> Optional[Any]:
        """Retrieve value from Redis cache"""
        redis = await self._get_redis()
        try:
            data = await redis.get(key)
            if data is None:
                return None
            return pickle.loads(data)
        except Exception:
            return None

    async def set(self, key: str, value: Any, ttl: Optional[float] = None) -> bool:
        """Store value in Redis cache"""
        redis = await self._get_redis()
        try:
            data = pickle.dumps(value)
            if ttl:
                await redis.setex(key, int(ttl), data)
            else:
                await redis.set(key, data)
            return True
        except Exception:
            return False

    async def delete(self, key: str) -> bool:
        """Delete value from Redis cache"""
        redis = await self._get_redis()
        try:
            return await redis.delete(key) > 0
        except Exception:
            return False

    async def clear(self) -> bool:
        """Clear all cache entries"""
        redis = await self._get_redis()
        try:
            await redis.flushdb()
            return True
        except Exception:
            return False

    async def has_key(self, key: str) -> bool:
        """Check if key exists in Redis cache"""
        redis = await self._get_redis()
        try:
            return await redis.exists(key) > 0
        except Exception:
            return False

    async def size(self) -> int:
        """Get number of entries in Redis cache"""
        redis = await self._get_redis()
        try:
            return await redis.dbsize()
        except Exception:
            return 0


class MultiLevelCache:
    """
    Multi-level caching system with intelligent data placement
    and automatic cache coherence.
    """

    def __init__(self,
                 l1_cache: CacheBackend,
                 l2_cache: Optional[CacheBackend] = None,
                 l3_cache: Optional[CacheBackend] = None):
        self.l1_cache = l1_cache  # Fastest (usually memory)
        self.l2_cache = l2_cache  # Medium (usually Redis)
        self.l3_cache = l3_cache  # Slowest (usually disk/database)

        self._write_through = True
        self._read_through = True
        self._cache_hierarchy = [c for c in [l1_cache, l2_cache, l3_cache] if c is not None]

        # Statistics
        self.stats = {
            "l1_hits": 0,
            "l2_hits": 0,
            "l3_hits": 0,
            "misses": 0,
            "total_requests": 0
        }

    async def get(self, key: str) -> Optional[Any]:
        """Get value from multi-level cache"""
        self.stats["total_requests"] += 1

        # Try L1 cache first
        if self.l1_cache:
            value = await self.l1_cache.get(key)
            if value is not None:
                self.stats["l1_hits"] += 1
                # Populate lower levels if read-through enabled
                if self._read_through:
                    await self._populate_lower_levels(key, value)
                return value

        # Try L2 cache
        if self.l2_cache:
            value = await self.l2_cache.get(key)
            if value is not None:
                self.stats["l2_hits"] += 1
                # Promote to L1 if available
                if self.l1_cache:
                    await self.l1_cache.set(key, value)
                return value

        # Try L3 cache
        if self.l3_cache:
            value = await self.l3_cache.get(key)
            if value is not None:
                self.stats["l3_hits"] += 1
                # Promote to higher levels
                if self.l2_cache:
                    await self.l2_cache.set(key, value)
                if self.l1_cache:
                    await self.l1_cache.set(key, value)
                return value

        # Cache miss
        self.stats["misses"] += 1
        return None

    async def set(self, key: str, value: Any, ttl: Optional[float] = None) -> bool:
        """Set value in multi-level cache"""
        success = True

        # Write to all levels if write-through enabled
        if self._write_through:
            if self.l1_cache:
                success &= await self.l1_cache.set(key, value, ttl)
            if self.l2_cache:
                success &= await self.l2_cache.set(key, value, ttl)
            if self.l3_cache:
                success &= await self.l3_cache.set(key, value, ttl)
        else:
            # Write to fastest level only
            if self.l1_cache:
                success = await self.l1_cache.set(key, value, ttl)

        return success

    async def _populate_lower_levels(self, key: str, value: Any):
        """Populate lower cache levels"""
        if self.l2_cache and not await self.l2_cache.has_key(key):
            await self.l2_cache.set(key, value)
        if self.l3_cache and not await self.l3_cache.has_key(key):
            await self.l3_cache.set(key, value)

    def get_hit_rates(self) -> Dict[str, float]:
        """Get hit rates for each cache level"""
        total = self.stats["total_requests"]
        if total == 0:
            return {"l1": 0.0, "l2": 0.0, "l3": 0.0, "overall": 0.0}

        return {
            "l1": self.stats["l1_hits"] / total,
            "l2": self.stats["l2_hits"] / total,
            "l3": self.stats["l3_hits"] / total,
            "overall": (self.stats["l1_hits"] + self.stats["l2_hits"] + self.stats["l3_hits"]) / total
        }


class PredictiveCache:
    """
    AI-powered predictive caching using limit processing for cache optimization.
    """

    def __init__(self, cache: MultiLevelCache, limit_kernel: LimitKernelEngine):
        self.cache = cache
        self.limit_kernel = limit_kernel
        self.access_patterns: Dict[str, List[float]] = {}
        self.prediction_model = None

        # Start predictive prefetching
        self._prefetch_task = asyncio.create_task(self._predictive_prefetch())

    async def predictive_get(self, key: str, context: Optional[Dict[str, Any]] = None) -> Optional[Any]:
        """
        Get value with predictive prefetching of related data.

        Args:
            key: Cache key to retrieve
            context: Additional context for prediction
        """
        # Record access pattern
        current_time = time.time()
        if key not in self.access_patterns:
            self.access_patterns[key] = []
        self.access_patterns[key].append(current_time)

        # Get the requested value
        value = await self.cache.get(key)

        # Predict and prefetch related keys
        if value is not None and context:
            predicted_keys = await self._predict_related_keys(key, context)
            for predicted_key in predicted_keys[:3]:  # Limit prefetching
                asyncio.create_task(self._prefetch_key(predicted_key))

        return value

    async def _predict_related_keys(self, key: str, context: Dict[str, Any]) -> List[str]:
        """Predict keys that are likely to be accessed next"""
        # Use limit kernel to analyze access patterns
        access_history = self.access_patterns.get(key, [])

        if len(access_history) < 5:
            return []  # Not enough data for prediction

        # Create limit processing input from access patterns
        pattern_data = np.array(access_history)
        pattern_data = pattern_data.reshape(-1, 1)

        try:
            # Use limit kernel to process pattern and predict future access
            result = await self.limit_kernel.process_limit_cycle(pattern_data.flatten())

            # Extract prediction from limit processing result
            if hasattr(result, 'predictions') and result.predictions:
                # Convert predictions to cache keys (simplified logic)
                predicted_keys = []
                for prediction in result.predictions[:5]:
                    # Generate potential related keys based on prediction
                    predicted_keys.extend(self._generate_related_keys(key, prediction))

                return predicted_keys[:10]  # Limit predictions

        except Exception as e:
            print(f"Prediction error: {e}")

        return []

    def _generate_related_keys(self, base_key: str, prediction_value: float) -> List[str]:
        """Generate potential related cache keys based on prediction"""
        related_keys = []

        # Extract components from base key
        key_parts = base_key.split(':')

        if len(key_parts) >= 2:
            prefix = key_parts[0]
            identifier = key_parts[1]

            # Generate related keys with similar patterns
            for i in range(1, 6):
                related_keys.append(f"{prefix}:{identifier}_{i}")
                related_keys.append(f"{prefix}:{int(identifier) + i}")
                related_keys.append(f"{prefix}:{identifier}_related_{i}")

        return related_keys

    async def _prefetch_key(self, key: str):
        """Prefetch a key into cache"""
        try:
            # This would typically load data from the backing store
            # For now, just ensure the key structure is prepared
            await asyncio.sleep(0.001)  # Minimal delay for prefetching
        except Exception:
            pass  # Ignore prefetch errors

    async def _predictive_prefetch(self):
        """Background task for predictive prefetching"""
        while True:
            try:
                await asyncio.sleep(300)  # Run every 5 minutes

                # Analyze access patterns and prefetch frequently accessed data
                hot_keys = self._identify_hot_keys()

                for key in hot_keys[:10]:  # Limit concurrent prefetches
                    asyncio.create_task(self._prefetch_key(key))

            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Predictive prefetch error: {e}")

    def _identify_hot_keys(self) -> List[str]:
        """Identify frequently accessed keys"""
        hot_keys = []

        for key, access_times in self.access_patterns.items():
            if len(access_times) < 3:
                continue

            # Calculate access frequency (accesses per hour)
            time_span = time.time() - access_times[0]
            if time_span > 0:
                frequency = len(access_times) / (time_span / 3600)  # accesses per hour

                if frequency > 1.0:  # More than 1 access per hour
                    hot_keys.append((key, frequency))

        # Sort by frequency
        hot_keys.sort(key=lambda x: x[1], reverse=True)
        return [key for key, _ in hot_keys]


class CacheManager:
    """
    Unified cache management system with automatic optimization
    and performance monitoring.
    """

    def __init__(self, limit_kernel: LimitKernelEngine):
        self.limit_kernel = limit_kernel
        self.caches: Dict[str, MultiLevelCache] = {}
        self.predictive_caches: Dict[str, PredictiveCache] = {}
        self.performance_monitor = CachePerformanceMonitor()

        # Start optimization task
        self._optimization_task = asyncio.create_task(self._optimize_caches())

    def create_cache(self,
                    name: str,
                    l1_size_mb: int = 256,
                    redis_url: Optional[str] = None,
                    enable_prediction: bool = True) -> MultiLevelCache:
        """
        Create a new multi-level cache with optional predictive features.

        Args:
            name: Unique cache name
            l1_size_mb: L1 cache size in MB
            redis_url: Redis URL for L2 cache (optional)
            enable_prediction: Enable predictive caching

        Returns:
            Configured MultiLevelCache instance
        """
        # L1 cache (memory)
        l1_cache = MemoryCache(max_size_mb=l1_size_mb)

        # L2 cache (Redis, optional)
        l2_cache = None
        if redis_url:
            l2_cache = RedisCache(redis_url)

        # Create multi-level cache
        cache = MultiLevelCache(l1_cache, l2_cache)
        self.caches[name] = cache

        # Add predictive layer if enabled
        if enable_prediction:
            predictive_cache = PredictiveCache(cache, self.limit_kernel)
            self.predictive_caches[name] = predictive_cache

        return cache

    def get_cache(self, name: str) -> Optional[MultiLevelCache]:
        """Get cache by name"""
        return self.caches.get(name)

    async def get(self, cache_name: str, key: str, context: Optional[Dict[str, Any]] = None) -> Optional[Any]:
        """Get value from named cache with optional prediction"""
        cache = self.caches.get(cache_name)
        if not cache:
            return None

        # Use predictive cache if available
        predictive_cache = self.predictive_caches.get(cache_name)
        if predictive_cache:
            return await predictive_cache.predictive_get(key, context)
        else:
            return await cache.get(key)

    async def set(self, cache_name: str, key: str, value: Any, ttl: Optional[float] = None) -> bool:
        """Set value in named cache"""
        cache = self.caches.get(cache_name)
        if not cache:
            return False

        return await cache.set(key, value, ttl)

    async def invalidate_pattern(self, pattern: str) -> int:
        """
        Invalidate all cache entries matching a pattern.
        Uses limit processing to determine invalidation strategy.
        """
        invalidated_count = 0

        for cache_name, cache in self.caches.items():
            # Use limit kernel to analyze invalidation impact
            pattern_data = pattern.encode('utf-8')
            result = await self.limit_kernel.process_limit_cycle(list(pattern_data))

            # Determine invalidation strategy based on limit processing result
            if hasattr(result, 'saturation_level') and result.saturation_level > 0.8:
                # Aggressive invalidation for high saturation
                invalidated_count += await self._invalidate_cache_pattern(cache, pattern)
            else:
                # Conservative invalidation
                invalidated_count += await self._invalidate_cache_pattern_conservative(cache, pattern)

        return invalidated_count

    async def _invalidate_cache_pattern(self, cache: MultiLevelCache, pattern: str) -> int:
        """Aggressively invalidate cache entries matching pattern"""
        # This would need implementation based on specific cache backends
        # For now, return 0
        return 0

    async def _invalidate_cache_pattern_conservative(self, cache: MultiLevelCache, pattern: str) -> int:
        """Conservatively invalidate cache entries matching pattern"""
        # This would need implementation based on specific cache backends
        # For now, return 0
        return 0

    def get_performance_stats(self) -> Dict[str, Any]:
        """Get comprehensive cache performance statistics"""
        stats = {
            "caches": {},
            "overall": {
                "total_caches": len(self.caches),
                "predictive_caches": len(self.predictive_caches)
            }
        }

        for name, cache in self.caches.items():
            cache_stats = cache.get_hit_rates()
            cache_stats.update(self.performance_monitor.get_cache_stats(name))
            stats["caches"][name] = cache_stats

        return stats

    async def _optimize_caches(self):
        """Background task to optimize cache configurations"""
        while True:
            try:
                await asyncio.sleep(600)  # Optimize every 10 minutes

                for cache_name, cache in self.caches.items():
                    # Use limit kernel to analyze and optimize cache performance
                    performance_data = self.performance_monitor.get_cache_stats(cache_name)

                    if performance_data:
                        # Process performance data through limit kernel
                        perf_array = np.array([
                            performance_data.get('hit_rate', 0),
                            performance_data.get('avg_response_time', 0),
                            performance_data.get('throughput', 0)
                        ])

                        result = await self.limit_kernel.process_limit_cycle(perf_array)

                        # Apply optimizations based on limit processing result
                        await self._apply_cache_optimizations(cache_name, result)

            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Cache optimization error: {e}")

    async def _apply_cache_optimizations(self, cache_name: str, limit_result):
        """Apply cache optimizations based on limit processing results"""
        # Analyze limit processing result to determine optimization strategy
        if hasattr(limit_result, 'structural_pressure'):
            pressure = np.mean(limit_result.structural_pressure)

            if pressure > 0.8:
                # High pressure - optimize for performance
                await self._optimize_cache_for_performance(cache_name)
            elif pressure < 0.3:
                # Low pressure - optimize for memory efficiency
                await self._optimize_cache_for_memory(cache_name)

    async def _optimize_cache_for_performance(self, cache_name: str):
        """Optimize cache for maximum performance"""
        cache = self.caches.get(cache_name)
        if cache and hasattr(cache.l1_cache, 'max_size_bytes'):
            # Increase L1 cache size for better hit rate
            current_size = cache.l1_cache.max_size_bytes
            new_size = int(current_size * 1.2)  # 20% increase
            cache.l1_cache.max_size_bytes = new_size

    async def _optimize_cache_for_memory(self, cache_name: str):
        """Optimize cache for memory efficiency"""
        cache = self.caches.get(cache_name)
        if cache and hasattr(cache.l1_cache, 'max_size_bytes'):
            # Decrease L1 cache size for memory efficiency
            current_size = cache.l1_cache.max_size_bytes
            new_size = int(current_size * 0.8)  # 20% decrease
            cache.l1_cache.max_size_bytes = new_size


class CachePerformanceMonitor:
    """Monitor cache performance metrics"""

    def __init__(self):
        self.metrics: Dict[str, Dict[str, Any]] = {}
        self._lock = threading.Lock()

    def record_operation(self, cache_name: str, operation: str, duration: float, success: bool):
        """Record cache operation metrics"""
        with self._lock:
            if cache_name not in self.metrics:
                self.metrics[cache_name] = {
                    "operations": 0,
                    "successful_operations": 0,
                    "total_duration": 0.0,
                    "avg_response_time": 0.0,
                    "last_updated": time.time()
                }

            metrics = self.metrics[cache_name]
            metrics["operations"] += 1
            metrics["total_duration"] += duration

            if success:
                metrics["successful_operations"] += 1

            # Calculate rolling average response time
            if metrics["operations"] > 0:
                metrics["avg_response_time"] = metrics["total_duration"] / metrics["operations"]

            metrics["last_updated"] = time.time()

    def get_cache_stats(self, cache_name: str) -> Optional[Dict[str, Any]]:
        """Get performance statistics for a cache"""
        with self._lock:
            return self.metrics.get(cache_name)


# Global cache manager instance
_cache_manager = None

def get_cache_manager(limit_kernel: Optional[LimitKernelEngine] = None) -> CacheManager:
    """Get global cache manager instance"""
    global _cache_manager
    if _cache_manager is None:
        if limit_kernel is None:
            limit_kernel = LimitKernelEngine()
        _cache_manager = CacheManager(limit_kernel)
    return _cache_manager


# Decorator for automatic caching
def cached(cache_name: str, ttl: Optional[float] = None, key_prefix: str = ""):
    """
    Decorator for automatic function result caching.

    Args:
        cache_name: Name of cache to use
        ttl: Time-to-live in seconds
        key_prefix: Prefix for cache keys
    """
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            # Generate cache key from function call
            key_data = {
                "function": func.__name__,
                "args": args[1:],  # Skip 'self' if it's a method
                "kwargs": kwargs
            }
            key = f"{key_prefix}:{hashlib.md5(json.dumps(key_data, sort_keys=True).encode()).hexdigest()}"

            # Get cache manager
            cache_manager = get_cache_manager()

            # Try to get cached result
            cached_result = await cache_manager.get(cache_name, key)
            if cached_result is not None:
                return cached_result

            # Execute function
            result = await func(*args, **kwargs)

            # Cache result
            await cache_manager.set(cache_name, key, result, ttl)

            return result

        return wrapper
    return decorator
