"""
LWCE Parallel Processing Engine
===============================

Ultra-high-performance parallel processing with distributed computing,
GPU acceleration, and intelligent load balancing.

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
import concurrent.futures
import multiprocessing
import threading
import time
import psutil
import numpy as np
from typing import Any, Dict, List, Optional, Union, Callable, Awaitable, TypeVar, Generic
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import queue
import weakref
import gc
import platform
import cpuinfo
import GPUtil

from ..core.limitkernel_engine import LimitKernelEngine

T = TypeVar('T')
R = TypeVar('R')


@dataclass
class ProcessingUnit:
    """Represents a processing unit (CPU core, GPU, etc.)"""
    id: str
    type: str  # 'cpu', 'gpu', 'tpu', etc.
    index: int
    capabilities: Dict[str, Any] = field(default_factory=dict)
    current_load: float = 0.0
    max_load: float = 1.0
    memory_total: int = 0
    memory_used: int = 0
    temperature: Optional[float] = None
    last_heartbeat: float = field(default_factory=time.time)

    def is_available(self) -> bool:
        """Check if processing unit is available"""
        return self.current_load < self.max_load and time.time() - self.last_heartbeat < 30

    def utilization_percent(self) -> float:
        """Get utilization percentage"""
        return (self.current_load / self.max_load) * 100

    def memory_percent(self) -> float:
        """Get memory utilization percentage"""
        if self.memory_total == 0:
            return 0.0
        return (self.memory_used / self.memory_total) * 100


class ParallelTask(Generic[T, R]):
    """Represents a parallelizable task"""

    def __init__(self,
                 task_id: str,
                 function: Callable[[T], R],
                 args: tuple = (),
                 kwargs: dict = None,
                 priority: int = 0,
                 estimated_complexity: float = 1.0,
                 data_dependencies: List[str] = None):
        self.task_id = task_id
        self.function = function
        self.args = args or ()
        self.kwargs = kwargs or {}
        self.priority = priority
        self.estimated_complexity = estimated_complexity
        self.data_dependencies = data_dependencies or []
        self.created_at = time.time()
        self.started_at: Optional[float] = None
        self.completed_at: Optional[float] = None
        self.result: Optional[R] = None
        self.error: Optional[Exception] = None
        self.processing_unit: Optional[ProcessingUnit] = None
        self.parent_task_id: Optional[str] = None
        self.child_tasks: List[str] = []

    def is_completed(self) -> bool:
        """Check if task is completed"""
        return self.completed_at is not None

    def is_failed(self) -> bool:
        """Check if task failed"""
        return self.error is not None

    def execution_time(self) -> Optional[float]:
        """Get task execution time"""
        if self.started_at and self.completed_at:
            return self.completed_at - self.started_at
        return None

    def total_time(self) -> Optional[float]:
        """Get total time from creation to completion"""
        if self.completed_at:
            return self.completed_at - self.created_at
        return None


class ProcessingBackend(ABC):
    """Abstract base class for processing backends"""

    @abstractmethod
    async def submit_task(self, task: ParallelTask) -> str:
        """Submit a task for execution"""
        pass

    @abstractmethod
    async def get_result(self, task_id: str) -> Optional[Any]:
        """Get result of completed task"""
        pass

    @abstractmethod
    async def cancel_task(self, task_id: str) -> bool:
        """Cancel a running task"""
        pass

    @abstractmethod
    async def get_status(self, task_id: str) -> Dict[str, Any]:
        """Get task status"""
        pass

    @abstractmethod
    def get_available_units(self) -> List[ProcessingUnit]:
        """Get available processing units"""
        pass

    @abstractmethod
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get backend performance statistics"""
        pass


class CPUBackend(ProcessingBackend):
    """CPU-based parallel processing backend"""

    def __init__(self, max_workers: Optional[int] = None):
        self.max_workers = max_workers or multiprocessing.cpu_count()
        self.executor = ProcessPoolExecutor(max_workers=self.max_workers)
        self.tasks: Dict[str, ParallelTask] = {}
        self.futures: Dict[str, concurrent.futures.Future] = {}
        self._lock = threading.Lock()

        # Initialize CPU units
        self.cpu_units = []
        self._initialize_cpu_units()

    def _initialize_cpu_units(self):
        """Initialize CPU processing units"""
        cpu_info = cpuinfo.get_cpu_info()
        cpu_count = psutil.cpu_count(logical=True)

        for i in range(cpu_count):
            unit = ProcessingUnit(
                id=f"cpu_{i}",
                type="cpu",
                index=i,
                capabilities={
                    "architecture": cpu_info.get('arch', 'unknown'),
                    "brand": cpu_info.get('brand_raw', 'unknown'),
                    "cores": cpu_count,
                    "supports_simd": True
                },
                max_load=1.0,
                memory_total=psutil.virtual_memory().total,
                memory_used=psutil.virtual_memory().used
            )
            self.cpu_units.append(unit)

    async def submit_task(self, task: ParallelTask) -> str:
        """Submit task to CPU executor"""
        with self._lock:
            self.tasks[task.task_id] = task

            # Submit to process pool
            future = self.executor.submit(self._execute_task, task)
            self.futures[task.task_id] = future

            # Add callback for completion
            future.add_done_callback(lambda f, tid=task.task_id: self._task_completed(tid, f))

            return task.task_id

    def _execute_task(self, task: ParallelTask) -> Any:
        """Execute task in process pool"""
        try:
            task.started_at = time.time()
            result = task.function(*task.args, **task.kwargs)
            task.completed_at = time.time()
            return result
        except Exception as e:
            task.error = e
            task.completed_at = time.time()
            raise

    def _task_completed(self, task_id: str, future: concurrent.futures.Future):
        """Handle task completion"""
        with self._lock:
            task = self.tasks.get(task_id)
            if task:
                try:
                    task.result = future.result()
                except Exception as e:
                    task.error = e

    async def get_result(self, task_id: str) -> Optional[Any]:
        """Get task result"""
        with self._lock:
            task = self.tasks.get(task_id)
            if task and task.is_completed() and not task.is_failed():
                return task.result
            return None

    async def cancel_task(self, task_id: str) -> bool:
        """Cancel running task"""
        with self._lock:
            future = self.futures.get(task_id)
            if future and not future.done():
                return future.cancel()
            return False

    async def get_status(self, task_id: str) -> Dict[str, Any]:
        """Get task status"""
        with self._lock:
            task = self.tasks.get(task_id)
            if not task:
                return {"status": "not_found"}

            status = {
                "task_id": task.task_id,
                "status": "completed" if task.is_completed() else "running",
                "created_at": task.created_at,
                "started_at": task.started_at,
                "completed_at": task.completed_at,
                "execution_time": task.execution_time(),
                "priority": task.priority
            }

            if task.is_failed():
                status["error"] = str(task.error)

            return status

    def get_available_units(self) -> List[ProcessingUnit]:
        """Get available CPU units"""
        # Update CPU usage
        cpu_percentages = psutil.cpu_percent(percpu=True, interval=0.1)

        for i, unit in enumerate(self.cpu_units):
            unit.current_load = cpu_percentages[i] / 100.0
            unit.memory_used = psutil.virtual_memory().used
            unit.last_heartbeat = time.time()

        return [unit for unit in self.cpu_units if unit.is_available()]

    def get_performance_stats(self) -> Dict[str, Any]:
        """Get CPU backend performance statistics"""
        with self._lock:
            completed_tasks = sum(1 for task in self.tasks.values() if task.is_completed())
            failed_tasks = sum(1 for task in self.tasks.values() if task.is_failed())
            total_tasks = len(self.tasks)

            return {
                "backend_type": "cpu",
                "max_workers": self.max_workers,
                "active_tasks": len(self.futures),
                "completed_tasks": completed_tasks,
                "failed_tasks": failed_tasks,
                "total_tasks": total_tasks,
                "success_rate": completed_tasks / max(1, total_tasks),
                "cpu_units": len(self.cpu_units),
                "available_units": len(self.get_available_units())
            }


class GPUBackend(ProcessingBackend):
    """GPU-accelerated processing backend"""

    def __init__(self):
        self.tasks: Dict[str, ParallelTask] = {}
        self.gpu_units = []
        self._lock = threading.Lock()
        self._initialize_gpu_units()

    def _initialize_gpu_units(self):
        """Initialize GPU processing units"""
        try:
            gpus = GPUtil.getGPUs()

            for i, gpu in enumerate(gpus):
                unit = ProcessingUnit(
                    id=f"gpu_{i}",
                    type="gpu",
                    index=i,
                    capabilities={
                        "name": gpu.name,
                        "memory_total": gpu.memoryTotal,
                        "driver_version": gpu.driver,
                        "cuda_version": getattr(gpu, 'cuda_version', 'unknown')
                    },
                    max_load=1.0,
                    memory_total=int(gpu.memoryTotal * 1024 * 1024),  # Convert to bytes
                    memory_used=int(gpu.memoryUsed * 1024 * 1024),
                    temperature=gpu.temperature
                )
                self.gpu_units.append(unit)
        except Exception:
            # GPUs not available
            pass

    async def submit_task(self, task: ParallelTask) -> str:
        """Submit task for GPU processing"""
        with self._lock:
            self.tasks[task.task_id] = task

            # For now, execute on CPU (GPU implementation would require specific GPU libraries)
            # In a real implementation, this would use CUDA, OpenCL, etc.
            task.started_at = time.time()

            try:
                # Simulate GPU processing
                await asyncio.sleep(0.01)  # Minimal delay for async context
                result = task.function(*task.args, **task.kwargs)
                task.result = result
                task.completed_at = time.time()
            except Exception as e:
                task.error = e
                task.completed_at = time.time()

            return task.task_id

    async def get_result(self, task_id: str) -> Optional[Any]:
        """Get GPU task result"""
        with self._lock:
            task = self.tasks.get(task_id)
            if task and task.is_completed() and not task.is_failed():
                return task.result
            return None

    async def cancel_task(self, task_id: str) -> bool:
        """Cancel GPU task (not implemented)"""
        return False

    async def get_status(self, task_id: str) -> Dict[str, Any]:
        """Get GPU task status"""
        with self._lock:
            task = self.tasks.get(task_id)
            if not task:
                return {"status": "not_found"}

            return {
                "task_id": task.task_id,
                "status": "completed" if task.is_completed() else "running",
                "execution_time": task.execution_time()
            }

    def get_available_units(self) -> List[ProcessingUnit]:
        """Get available GPU units"""
        try:
            gpus = GPUtil.getGPUs()
            for i, gpu in enumerate(gpus):
                if i < len(self.gpu_units):
                    unit = self.gpu_units[i]
                    unit.current_load = gpu.load
                    unit.memory_used = int(gpu.memoryUsed * 1024 * 1024)
                    unit.temperature = gpu.temperature
                    unit.last_heartbeat = time.time()
        except Exception:
            pass

        return [unit for unit in self.gpu_units if unit.is_available()]

    def get_performance_stats(self) -> Dict[str, Any]:
        """Get GPU backend performance statistics"""
        with self._lock:
            return {
                "backend_type": "gpu",
                "gpu_units": len(self.gpu_units),
                "available_units": len(self.get_available_units()),
                "total_tasks": len(self.tasks),
                "completed_tasks": sum(1 for task in self.tasks.values() if task.is_completed())
            }


class DistributedBackend(ProcessingBackend):
    """Distributed processing backend using multiple nodes"""

    def __init__(self, nodes: List[str]):
        self.nodes = nodes  # List of node URLs
        self.tasks: Dict[str, ParallelTask] = {}
        self.node_load: Dict[str, float] = {node: 0.0 for node in nodes}
        self._lock = threading.Lock()

    async def submit_task(self, task: ParallelTask) -> str:
        """Submit task to distributed nodes"""
        with self._lock:
            self.tasks[task.task_id] = task

            # Select least loaded node
            target_node = min(self.node_load.keys(), key=lambda x: self.node_load[x])

            try:
                # In a real implementation, this would send the task to the target node
                # For now, simulate distributed processing
                task.started_at = time.time()
                await asyncio.sleep(0.05)  # Simulate network latency
                result = task.function(*task.args, **task.kwargs)
                task.result = result
                task.completed_at = time.time()

                # Update node load
                self.node_load[target_node] += task.estimated_complexity

            except Exception as e:
                task.error = e
                task.completed_at = time.time()

            return task.task_id

    async def get_result(self, task_id: str) -> Optional[Any]:
        """Get distributed task result"""
        with self._lock:
            task = self.tasks.get(task_id)
            if task and task.is_completed() and not task.is_failed():
                return task.result
            return None

    async def cancel_task(self, task_id: str) -> bool:
        """Cancel distributed task"""
        return False  # Not implemented

    async def get_status(self, task_id: str) -> Dict[str, Any]:
        """Get distributed task status"""
        with self._lock:
            task = self.tasks.get(task_id)
            if not task:
                return {"status": "not_found"}

            return {
                "task_id": task.task_id,
                "status": "completed" if task.is_completed() else "running"
            }

    def get_available_units(self) -> List[ProcessingUnit]:
        """Get distributed processing units"""
        units = []
        for i, node in enumerate(self.nodes):
            unit = ProcessingUnit(
                id=f"node_{i}",
                type="distributed",
                index=i,
                capabilities={"node_url": node},
                current_load=self.node_load.get(node, 0.0),
                max_load=1.0
            )
            units.append(unit)
        return units

    def get_performance_stats(self) -> Dict[str, Any]:
        """Get distributed backend performance statistics"""
        with self._lock:
            return {
                "backend_type": "distributed",
                "nodes": len(self.nodes),
                "total_tasks": len(self.tasks),
                "node_load": self.node_load.copy()
            }


class IntelligentLoadBalancer:
    """
    AI-powered load balancer using limit processing for optimal task distribution
    """

    def __init__(self, limit_kernel: LimitKernelEngine):
        self.limit_kernel = limit_kernel
        self.backends: Dict[str, ProcessingBackend] = {}
        self.task_history: List[Dict[str, Any]] = []
        self.performance_model = None

    def add_backend(self, name: str, backend: ProcessingBackend):
        """Add processing backend"""
        self.backends[name] = backend

    async def select_backend(self, task: ParallelTask) -> Optional[str]:
        """
        Select optimal backend for task using limit processing intelligence

        Args:
            task: Task to be scheduled

        Returns:
            Name of selected backend or None if no suitable backend found
        """
        if not self.backends:
            return None

        # Gather backend capabilities and current load
        backend_stats = {}
        for name, backend in self.backends.items():
            units = backend.get_available_units()
            if units:
                backend_stats[name] = {
                    "available_units": len(units),
                    "avg_load": sum(unit.current_load for unit in units) / len(units),
                    "total_memory": sum(unit.memory_total for unit in units),
                    "capabilities": units[0].capabilities
                }

        if not backend_stats:
            return None

        # Use limit kernel to analyze task requirements and backend capabilities
        task_features = np.array([
            task.estimated_complexity,
            len(task.data_dependencies),
            task.priority,
            len(task.args) + len(task.kwargs)
        ])

        backend_features = []
        backend_names = []
        for name, stats in backend_stats.items():
            features = np.array([
                stats["available_units"],
                stats["avg_load"],
                stats["total_memory"] / (1024 * 1024 * 1024),  # Convert to GB
                len(stats["capabilities"])
            ])
            backend_features.append(features)
            backend_names.append(name)

        # Process through limit kernel to find optimal assignment
        try:
            # Create input combining task and backend features
            analysis_input = np.concatenate([task_features, np.mean(backend_features, axis=0)])

            result = await self.limit_kernel.process_limit_cycle(analysis_input)

            # Analyze limit processing result to select backend
            if hasattr(result, 'structural_pressure') and result.structural_pressure.size > 0:
                # Use pressure distribution to select backend
                pressure_scores = result.structural_pressure[:len(backend_names)]

                # Select backend with highest pressure (optimal fit)
                best_backend_idx = np.argmax(pressure_scores)
                best_backend = backend_names[best_backend_idx]

                # Record decision for learning
                self.task_history.append({
                    "task_id": task.task_id,
                    "selected_backend": best_backend,
                    "task_complexity": task.estimated_complexity,
                    "backend_stats": backend_stats[best_backend],
                    "timestamp": time.time()
                })

                return best_backend

        except Exception as e:
            print(f"Load balancing error: {e}")

        # Fallback: select backend with lowest load
        return min(backend_stats.keys(), key=lambda x: backend_stats[x]["avg_load"])

    def get_load_balancing_stats(self) -> Dict[str, Any]:
        """Get load balancing performance statistics"""
        if not self.task_history:
            return {"decisions_made": 0}

        backend_usage = {}
        for decision in self.task_history[-100:]:  # Last 100 decisions
            backend = decision["selected_backend"]
            backend_usage[backend] = backend_usage.get(backend, 0) + 1

        return {
            "decisions_made": len(self.task_history),
            "backend_usage": backend_usage,
            "most_used_backend": max(backend_usage.items(), key=lambda x: x[1]) if backend_usage else None
        }


class ParallelProcessor:
    """
    Main parallel processing orchestrator with intelligent task distribution
    and performance optimization.
    """

    def __init__(self, limit_kernel: LimitKernelEngine):
        self.limit_kernel = limit_kernel
        self.load_balancer = IntelligentLoadBalancer(limit_kernel)
        self.tasks: Dict[str, ParallelTask] = {}
        self.task_queue = asyncio.Queue()
        self._lock = asyncio.Lock()
        self._processing = True

        # Add default CPU backend
        cpu_backend = CPUBackend()
        self.load_balancer.add_backend("cpu", cpu_backend)

        # Try to add GPU backend
        try:
            gpu_backend = GPUBackend()
            if gpu_backend.get_available_units():
                self.load_balancer.add_backend("gpu", gpu_backend)
        except Exception:
            pass

        # Start processing loop
        self._processing_task = asyncio.create_task(self._process_task_queue())

    def add_backend(self, name: str, backend: ProcessingBackend):
        """Add processing backend"""
        self.load_balancer.add_backend(name, backend)

    def add_distributed_nodes(self, nodes: List[str]):
        """Add distributed processing nodes"""
        if nodes:
            distributed_backend = DistributedBackend(nodes)
            self.load_balancer.add_backend("distributed", distributed_backend)

    async def submit_task(self,
                         function: Callable,
                         args: tuple = (),
                         kwargs: dict = None,
                         priority: int = 0,
                         estimated_complexity: float = 1.0,
                         data_dependencies: List[str] = None,
                         parent_task_id: str = None) -> str:
        """
        Submit task for parallel processing

        Args:
            function: Function to execute
            args: Positional arguments
            kwargs: Keyword arguments
            priority: Task priority (higher = more important)
            estimated_complexity: Estimated computational complexity (0.1 to 10.0)
            data_dependencies: IDs of tasks this task depends on
            parent_task_id: ID of parent task in task graph

        Returns:
            Task ID for result retrieval
        """
        task_id = f"task_{int(time.time() * 1000000)}_{hash(function.__name__) % 1000}"

        task = ParallelTask(
            task_id=task_id,
            function=function,
            args=args,
            kwargs=kwargs or {},
            priority=priority,
            estimated_complexity=min(max(estimated_complexity, 0.1), 10.0),
            data_dependencies=data_dependencies or []
        )

        if parent_task_id:
            task.parent_task_id = parent_task_id
            async with self._lock:
                parent_task = self.tasks.get(parent_task_id)
                if parent_task:
                    parent_task.child_tasks.append(task_id)

        async with self._lock:
            self.tasks[task_id] = task

        await self.task_queue.put(task)
        return task_id

    async def submit_batch(self, tasks: List[Dict[str, Any]]) -> List[str]:
        """
        Submit multiple tasks as a batch

        Args:
            tasks: List of task definitions

        Returns:
            List of task IDs
        """
        task_ids = []
        for task_def in tasks:
            task_id = await self.submit_task(**task_def)
            task_ids.append(task_id)
        return task_ids

    async def get_result(self, task_id: str, timeout: float = 30.0) -> Optional[Any]:
        """
        Get result of completed task

        Args:
            task_id: Task ID
            timeout: Maximum time to wait for result

        Returns:
            Task result or None if not completed
        """
        start_time = time.time()

        while time.time() - start_time < timeout:
            async with self._lock:
                task = self.tasks.get(task_id)

            if task and task.is_completed():
                if task.is_failed():
                    raise task.error
                return task.result

            await asyncio.sleep(0.1)  # Brief pause before checking again

        return None

    async def get_results(self, task_ids: List[str], timeout: float = 30.0) -> Dict[str, Any]:
        """
        Get results of multiple tasks

        Args:
            task_ids: List of task IDs
            timeout: Maximum time to wait for all results

        Returns:
            Dictionary mapping task IDs to results
        """
        results = {}
        start_time = time.time()

        while time.time() - start_time < timeout and len(results) < len(task_ids):
            for task_id in task_ids:
                if task_id not in results:
                    result = await self.get_result(task_id, timeout=1.0)
                    if result is not None:
                        results[task_id] = result

            if len(results) < len(task_ids):
                await asyncio.sleep(0.1)

        return results

    async def cancel_task(self, task_id: str) -> bool:
        """Cancel a running task"""
        async with self._lock:
            task = self.tasks.get(task_id)
            if not task:
                return False

        # Find backend that has this task
        for backend in self.load_balancer.backends.values():
            if await backend.cancel_task(task_id):
                async with self._lock:
                    task.error = Exception("Task cancelled")
                    task.completed_at = time.time()
                return True

        return False

    async def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed task status"""
        async with self._lock:
            task = self.tasks.get(task_id)
            if not task:
                return None

        # Get backend-specific status
        for backend in self.load_balancer.backends.values():
            status = await backend.get_status(task_id)
            if status.get("status") != "not_found":
                return status

        # Return basic task info
        return {
            "task_id": task.task_id,
            "status": "completed" if task.is_completed() else "pending",
            "created_at": task.created_at,
            "execution_time": task.execution_time()
        }

    async def wait_for_completion(self, task_ids: List[str], timeout: float = 300.0) -> bool:
        """
        Wait for all specified tasks to complete

        Args:
            task_ids: List of task IDs to wait for
            timeout: Maximum time to wait

        Returns:
            True if all tasks completed, False if timeout
        """
        start_time = time.time()

        while time.time() - start_time < timeout:
            async with self._lock:
                completed = all(
                    task_id in self.tasks and self.tasks[task_id].is_completed()
                    for task_id in task_ids
                )

            if completed:
                return True

            await asyncio.sleep(0.5)

        return False

    def get_performance_stats(self) -> Dict[str, Any]:
        """Get comprehensive performance statistics"""
        async with self._lock:
            total_tasks = len(self.tasks)
            completed_tasks = sum(1 for task in self.tasks.values() if task.is_completed())
            failed_tasks = sum(1 for task in self.tasks.values() if task.is_failed())

            execution_times = [
                task.execution_time() for task in self.tasks.values()
                if task.execution_time() is not None
            ]

            avg_execution_time = statistics.mean(execution_times) if execution_times else 0
            throughput = completed_tasks / max(1, time.time() - min((task.created_at for task in self.tasks.values()), default=time.time()))

        backend_stats = {}
        for name, backend in self.load_balancer.backends.items():
            backend_stats[name] = backend.get_performance_stats()

        return {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "failed_tasks": failed_tasks,
            "success_rate": completed_tasks / max(1, total_tasks),
            "avg_execution_time": avg_execution_time,
            "throughput": throughput,  # tasks per second
            "active_tasks": total_tasks - completed_tasks,
            "backends": backend_stats,
            "load_balancing": self.load_balancer.get_load_balancing_stats()
        }

    async def _process_task_queue(self):
        """Background task to process queued tasks"""
        while self._processing:
            try:
                # Get next task from queue
                task = await self.task_queue.get()

                # Select optimal backend
                backend_name = await self.load_balancer.select_backend(task)

                if backend_name:
                    backend = self.load_balancer.backends[backend_name]

                    # Submit task to selected backend
                    await backend.submit_task(task)

                    # Mark queue task as processed
                    self.task_queue.task_done()
                else:
                    # No backend available, put back in queue
                    await asyncio.sleep(1)
                    await self.task_queue.put(task)

            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Task processing error: {e}")
                await asyncio.sleep(1)

    async def shutdown(self):
        """Shutdown parallel processor"""
        self._processing = False
        if self._processing_task:
            self._processing_task.cancel()
            try:
                await self._processing_task
            except asyncio.CancelledError:
                pass


# Global parallel processor instance
_parallel_processor = None

def get_parallel_processor(limit_kernel: Optional[LimitKernelEngine] = None) -> ParallelProcessor:
    """Get global parallel processor instance"""
    global _parallel_processor
    if _parallel_processor is None:
        if limit_kernel is None:
            limit_kernel = LimitKernelEngine()
        _parallel_processor = ParallelProcessor(limit_kernel)
    return _parallel_processor


# Decorator for automatic parallel execution
def parallel(estimated_complexity: float = 1.0, priority: int = 0):
    """
    Decorator for automatic parallel function execution.

    Args:
        estimated_complexity: Estimated computational complexity
        priority: Task priority
    """
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            processor = get_parallel_processor()

            # Submit task for parallel execution
            task_id = await processor.submit_task(
                func, args, kwargs,
                estimated_complexity=estimated_complexity,
                priority=priority
            )

            # Wait for result
            result = await processor.get_result(task_id)
            return result

        return wrapper
    return decorator
