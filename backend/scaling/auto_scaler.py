"""
LWCE Auto-Scaling System
========================

Intelligent auto-scaling using limit processing for optimal resource allocation
and performance optimization.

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
import time
import threading
import statistics
from typing import Dict, List, Any, Optional, Union, Callable
from dataclasses import dataclass, field
from enum import Enum
import numpy as np
import psutil

from ..core.limitkernel_engine import LimitKernelEngine


class ScalingDirection(Enum):
    """Scaling direction"""
    UP = "up"
    DOWN = "down"
    STABLE = "stable"


class ResourceType(Enum):
    """Types of resources that can be scaled"""
    CPU_CORES = "cpu_cores"
    MEMORY = "memory"
    GPU_INSTANCES = "gpu_instances"
    WORKER_PROCESSES = "worker_processes"
    CACHE_SIZE = "cache_size"
    CONNECTION_POOL = "connection_pool"
    THREAD_POOL = "thread_pool"


@dataclass
class ScalingMetrics:
    """Metrics used for scaling decisions"""
    timestamp: float = field(default_factory=time.time)
    cpu_usage: float = 0.0
    memory_usage: float = 0.0
    request_rate: float = 0.0
    response_time: float = 0.0
    queue_depth: int = 0
    error_rate: float = 0.0
    throughput: float = 0.0
    custom_metrics: Dict[str, float] = field(default_factory=dict)

    def to_array(self) -> np.ndarray:
        """Convert metrics to numpy array for limit processing"""
        return np.array([
            self.cpu_usage,
            self.memory_usage,
            self.request_rate,
            self.response_time,
            self.queue_depth,
            self.error_rate,
            self.throughput,
            *self.custom_metrics.values()
        ])


@dataclass
class ScalingDecision:
    """Auto-scaling decision"""
    resource_type: ResourceType
    direction: ScalingDirection
    magnitude: float  # How much to scale (e.g., 1.5 = 50% increase)
    confidence: float  # Confidence in decision (0.0 to 1.0)
    reasoning: str
    timestamp: float = field(default_factory=time.time)
    metrics_snapshot: ScalingMetrics = None


@dataclass
class ScalingPolicy:
    """Auto-scaling policy configuration"""
    name: str
    resource_type: ResourceType
    min_capacity: float
    max_capacity: float
    target_utilization: float  # Target utilization level (0.0 to 1.0)
    scale_up_threshold: float  # Threshold for scaling up
    scale_down_threshold: float  # Threshold for scaling down
    cooldown_period: int  # Seconds to wait between scaling actions
    evaluation_period: int  # Number of metrics periods to evaluate
    enabled: bool = True

    def should_scale_up(self, current_utilization: float) -> bool:
        """Check if should scale up"""
        return current_utilization > self.scale_up_threshold

    def should_scale_down(self, current_utilization: float) -> bool:
        """Check if should scale down"""
        return current_utilization < self.scale_down_threshold

    def calculate_target_capacity(self, current_capacity: float, utilization: float) -> float:
        """Calculate target capacity based on utilization"""
        if utilization > self.target_utilization:
            # Scale up proportionally
            scale_factor = utilization / self.target_utilization
            target = current_capacity * scale_factor
        elif utilization < self.target_utilization:
            # Scale down proportionally
            scale_factor = utilization / self.target_utilization
            target = current_capacity * scale_factor
        else:
            target = current_capacity

        # Clamp to min/max bounds
        return max(self.min_capacity, min(self.max_capacity, target))


class IntelligentAutoScaler:
    """
    AI-powered auto-scaler using limit processing for optimal scaling decisions
    """

    def __init__(self, limit_kernel: LimitKernelEngine):
        self.limit_kernel = limit_kernel
        self.policies: Dict[str, ScalingPolicy] = {}
        self.metrics_history: List[ScalingMetrics] = []
        self.decisions_history: List[ScalingDecision] = []
        self.last_scaling_actions: Dict[ResourceType, float] = {}
        self.current_capacities: Dict[ResourceType, float] = {}

        # Initialize with default capacities
        self._initialize_default_capacities()

        # Start scaling evaluation loop
        self._scaling_task = asyncio.create_task(self._scaling_evaluation_loop())
        self._metrics_collection_task = asyncio.create_task(self._collect_metrics_loop())

    def _initialize_default_capacities(self):
        """Initialize default resource capacities"""
        self.current_capacities = {
            ResourceType.CPU_CORES: psutil.cpu_count(logical=True),
            ResourceType.MEMORY: psutil.virtual_memory().total / (1024 * 1024 * 1024),  # GB
            ResourceType.WORKER_PROCESSES: 4,
            ResourceType.CACHE_SIZE: 512,  # MB
            ResourceType.CONNECTION_POOL: 20,
            ResourceType.THREAD_POOL: 10
        }

    def add_policy(self, policy: ScalingPolicy):
        """Add scaling policy"""
        self.policies[policy.name] = policy

    def remove_policy(self, policy_name: str):
        """Remove scaling policy"""
        self.policies.pop(policy_name, None)

    def update_capacity(self, resource_type: ResourceType, new_capacity: float):
        """Update current capacity for a resource type"""
        self.current_capacities[resource_type] = new_capacity

    async def get_scaling_decision(self, metrics: ScalingMetrics) -> List[ScalingDecision]:
        """
        Get scaling decisions based on current metrics using limit processing intelligence

        Args:
            metrics: Current system metrics

        Returns:
            List of scaling decisions
        """
        decisions = []

        for policy in self.policies.values():
            if not policy.enabled:
                continue

            # Check cooldown period
            last_action = self.last_scaling_actions.get(policy.resource_type, 0)
            if time.time() - last_action < policy.cooldown_period:
                continue

            # Get current utilization for this resource type
            utilization = self._get_resource_utilization(policy.resource_type, metrics)

            # Use limit processing to analyze scaling decision
            decision = await self._analyze_scaling_decision(policy, metrics, utilization)

            if decision and decision.direction != ScalingDirection.STABLE:
                decisions.append(decision)
                self.decisions_history.append(decision)
                self.last_scaling_actions[policy.resource_type] = time.time()

        return decisions

    async def _analyze_scaling_decision(self,
                                       policy: ScalingPolicy,
                                       metrics: ScalingMetrics,
                                       utilization: float) -> Optional[ScalingDecision]:
        """
        Analyze scaling decision using limit processing intelligence
        """
        # Create comprehensive input for limit processing
        recent_metrics = self.metrics_history[-policy.evaluation_period:] if self.metrics_history else [metrics]

        # Aggregate metrics over evaluation period
        avg_metrics = ScalingMetrics(
            cpu_usage=statistics.mean(m.cpu_usage for m in recent_metrics),
            memory_usage=statistics.mean(m.memory_usage for m in recent_metrics),
            request_rate=statistics.mean(m.request_rate for m in recent_metrics),
            response_time=statistics.mean(m.response_time for m in recent_metrics),
            queue_depth=int(statistics.mean(m.queue_depth for m in recent_metrics)),
            error_rate=statistics.mean(m.error_rate for m in recent_metrics),
            throughput=statistics.mean(m.throughput for m in recent_metrics)
        )

        # Create limit processing input
        limit_input = np.concatenate([
            avg_metrics.to_array(),
            np.array([utilization, policy.target_utilization, policy.scale_up_threshold, policy.scale_down_threshold])
        ])

        try:
            # Process through limit kernel
            result = await self.limit_kernel.process_limit_cycle(limit_input)

            # Analyze limit processing result for scaling decision
            if hasattr(result, 'structural_pressure') and result.structural_pressure.size >= 3:
                pressure_values = result.structural_pressure

                # Interpret pressure as scaling signals
                scale_up_pressure = pressure_values[0]  # Pressure for scaling up
                scale_down_pressure = pressure_values[1]  # Pressure for scaling down
                stability_pressure = pressure_values[2]   # Pressure for maintaining stability

                # Determine scaling decision
                max_pressure = max(scale_up_pressure, scale_down_pressure, stability_pressure)

                current_capacity = self.current_capacities.get(policy.resource_type, policy.min_capacity)

                if max_pressure == scale_up_pressure and policy.should_scale_up(utilization):
                    target_capacity = policy.calculate_target_capacity(current_capacity, utilization)
                    magnitude = target_capacity / current_capacity

                    return ScalingDecision(
                        resource_type=policy.resource_type,
                        direction=ScalingDirection.UP,
                        magnitude=magnitude,
                        confidence=min(1.0, scale_up_pressure),
                        reasoning=f"High utilization ({utilization:.2%}) detected, scaling up to meet demand",
                        metrics_snapshot=avg_metrics
                    )

                elif max_pressure == scale_down_pressure and policy.should_scale_down(utilization):
                    target_capacity = policy.calculate_target_capacity(current_capacity, utilization)
                    magnitude = current_capacity / target_capacity  # Down-scaling factor

                    return ScalingDecision(
                        resource_type=policy.resource_type,
                        direction=ScalingDirection.DOWN,
                        magnitude=magnitude,
                        confidence=min(1.0, scale_down_pressure),
                        reasoning=f"Low utilization ({utilization:.2%}) detected, scaling down to optimize costs",
                        metrics_snapshot=avg_metrics
                    )

                else:
                    # Stable or uncertain
                    return ScalingDecision(
                        resource_type=policy.resource_type,
                        direction=ScalingDirection.STABLE,
                        magnitude=1.0,
                        confidence=stability_pressure,
                        reasoning=f"System operating within optimal utilization range ({utilization:.2%})",
                        metrics_snapshot=avg_metrics
                    )

        except Exception as e:
            print(f"Scaling analysis error: {e}")

        return None

    def _get_resource_utilization(self, resource_type: ResourceType, metrics: ScalingMetrics) -> float:
        """Get utilization for specific resource type"""
        if resource_type == ResourceType.CPU_CORES:
            return metrics.cpu_usage
        elif resource_type == ResourceType.MEMORY:
            return metrics.memory_usage
        elif resource_type == ResourceType.WORKER_PROCESSES:
            # Estimate based on queue depth and throughput
            if metrics.request_rate > 0:
                return min(1.0, metrics.queue_depth / (metrics.request_rate * 10))  # Rough estimate
            return 0.0
        else:
            # Default to CPU usage for unknown types
            return metrics.cpu_usage

    async def _scaling_evaluation_loop(self):
        """Background loop for continuous scaling evaluation"""
        while True:
            try:
                await asyncio.sleep(60)  # Evaluate every minute

                if not self.metrics_history:
                    continue

                # Get latest metrics
                latest_metrics = self.metrics_history[-1]

                # Make scaling decisions
                decisions = await self.get_scaling_decision(latest_metrics)

                # Execute scaling decisions
                for decision in decisions:
                    await self._execute_scaling_decision(decision)

            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Scaling evaluation error: {e}")

    async def _collect_metrics_loop(self):
        """Background loop for metrics collection"""
        while True:
            try:
                await asyncio.sleep(10)  # Collect every 10 seconds

                # Collect current system metrics
                metrics = ScalingMetrics(
                    cpu_usage=psutil.cpu_percent() / 100.0,
                    memory_usage=psutil.virtual_memory().percent / 100.0,
                    request_rate=0.0,  # Would be populated from application metrics
                    response_time=0.0,  # Would be populated from application metrics
                    queue_depth=0,      # Would be populated from application metrics
                    error_rate=0.0,     # Would be populated from application metrics
                    throughput=0.0      # Would be populated from application metrics
                )

                # Keep only recent metrics (last 10 minutes)
                self.metrics_history.append(metrics)
                if len(self.metrics_history) > 60:  # 60 * 10 seconds = 10 minutes
                    self.metrics_history = self.metrics_history[-60:]

            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Metrics collection error: {e}")

    async def _execute_scaling_decision(self, decision: ScalingDecision):
        """Execute a scaling decision"""
        try:
            if decision.direction == ScalingDirection.UP:
                await self._scale_up(decision.resource_type, decision.magnitude)
            elif decision.direction == ScalingDirection.DOWN:
                await self._scale_down(decision.resource_type, decision.magnitude)

            print(f"Executed scaling decision: {decision.resource_type.value} {decision.direction.value} by {decision.magnitude:.2f}x")

        except Exception as e:
            print(f"Scaling execution error: {e}")

    async def _scale_up(self, resource_type: ResourceType, magnitude: float):
        """Scale up a resource"""
        current = self.current_capacities.get(resource_type, 1.0)
        new_capacity = current * magnitude

        # Apply resource-specific scaling logic
        if resource_type == ResourceType.WORKER_PROCESSES:
            # In a real implementation, this would adjust process pool size
            self.current_capacities[resource_type] = min(new_capacity, 50)  # Max 50 workers
        elif resource_type == ResourceType.CACHE_SIZE:
            # Adjust cache size
            self.current_capacities[resource_type] = min(new_capacity, 2048)  # Max 2GB cache
        # Add other resource types as needed

    async def _scale_down(self, resource_type: ResourceType, magnitude: float):
        """Scale down a resource"""
        current = self.current_capacities.get(resource_type, 1.0)
        new_capacity = current / magnitude  # magnitude > 1 means scale down

        # Apply resource-specific scaling logic
        if resource_type == ResourceType.WORKER_PROCESSES:
            self.current_capacities[resource_type] = max(new_capacity, 1)  # Min 1 worker
        elif resource_type == ResourceType.CACHE_SIZE:
            self.current_capacities[resource_type] = max(new_capacity, 64)  # Min 64MB cache
        # Add other resource types as needed

    def get_scaling_stats(self) -> Dict[str, Any]:
        """Get comprehensive scaling statistics"""
        total_decisions = len(self.decisions_history)

        if total_decisions == 0:
            return {"total_decisions": 0}

        scale_up_decisions = sum(1 for d in self.decisions_history if d.direction == ScalingDirection.UP)
        scale_down_decisions = sum(1 for d in self.decisions_history if d.direction == ScalingDirection.DOWN)
        stable_decisions = sum(1 for d in self.decisions_history if d.direction == ScalingDirection.STABLE)

        avg_confidence = statistics.mean(d.confidence for d in self.decisions_history)

        # Resource type breakdown
        resource_breakdown = {}
        for decision in self.decisions_history:
            resource = decision.resource_type.value
            if resource not in resource_breakdown:
                resource_breakdown[resource] = {"up": 0, "down": 0, "stable": 0}
            resource_breakdown[resource][decision.direction.value] += 1

        return {
            "total_decisions": total_decisions,
            "scale_up_decisions": scale_up_decisions,
            "scale_down_decisions": scale_down_decisions,
            "stable_decisions": stable_decisions,
            "average_confidence": avg_confidence,
            "resource_breakdown": resource_breakdown,
            "current_capacities": self.current_capacities.copy(),
            "active_policies": len([p for p in self.policies.values() if p.enabled])
        }

    def create_default_policies(self):
        """Create default scaling policies"""
        policies = [
            ScalingPolicy(
                name="cpu_scaling",
                resource_type=ResourceType.CPU_CORES,
                min_capacity=1,
                max_capacity=psutil.cpu_count(logical=True) * 2,
                target_utilization=0.7,
                scale_up_threshold=0.8,
                scale_down_threshold=0.4,
                cooldown_period=300,  # 5 minutes
                evaluation_period=3
            ),
            ScalingPolicy(
                name="memory_scaling",
                resource_type=ResourceType.MEMORY,
                min_capacity=1.0,  # 1 GB
                max_capacity=psutil.virtual_memory().total / (1024 * 1024 * 1024),  # Total system memory
                target_utilization=0.8,
                scale_up_threshold=0.85,
                scale_down_threshold=0.6,
                cooldown_period=300,
                evaluation_period=3
            ),
            ScalingPolicy(
                name="worker_scaling",
                resource_type=ResourceType.WORKER_PROCESSES,
                min_capacity=1,
                max_capacity=20,
                target_utilization=0.7,
                scale_up_threshold=0.8,
                scale_down_threshold=0.5,
                cooldown_period=180,  # 3 minutes
                evaluation_period=5
            )
        ]

        for policy in policies:
            self.add_policy(policy)


class AdaptiveScalingController:
    """
    Adaptive scaling controller that learns and optimizes scaling behavior over time
    """

    def __init__(self, auto_scaler: IntelligentAutoScaler):
        self.auto_scaler = auto_scaler
        self.scaling_history: List[Dict[str, Any]] = []
        self.performance_model = None

        # Start learning loop
        self._learning_task = asyncio.create_task(self._adaptive_learning_loop())

    async def record_scaling_outcome(self,
                                   decision: ScalingDecision,
                                   success: bool,
                                   performance_impact: Dict[str, float]):
        """
        Record the outcome of a scaling decision for learning

        Args:
            decision: The scaling decision made
            success: Whether the scaling was successful
            performance_impact: Performance metrics before/after scaling
        """
        outcome = {
            "decision": decision,
            "success": success,
            "performance_impact": performance_impact,
            "timestamp": time.time(),
            "metrics_snapshot": decision.metrics_snapshot.to_array().tolist() if decision.metrics_snapshot else []
        }

        self.scaling_history.append(outcome)

        # Keep only recent history
        if len(self.scaling_history) > 1000:
            self.scaling_history = self.scaling_history[-1000:]

    async def _adaptive_learning_loop(self):
        """Background loop for adaptive learning"""
        while True:
            try:
                await asyncio.sleep(3600)  # Learn every hour

                if len(self.scaling_history) < 10:
                    continue  # Need more data

                # Analyze scaling patterns and adjust policies
                await self._analyze_and_adapt_policies()

            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Adaptive learning error: {e}")

    async def _analyze_and_adapt_policies(self):
        """Analyze scaling history and adapt policies"""
        # Group outcomes by resource type and decision type
        analysis = {}

        for outcome in self.scaling_history[-100:]:  # Last 100 outcomes
            decision = outcome["decision"]
            resource = decision.resource_type.value
            direction = decision.direction.value

            if resource not in analysis:
                analysis[resource] = {"up": [], "down": []}

            analysis[resource][direction].append(outcome)

        # Adjust policies based on success rates
        for resource, directions in analysis.items():
            for direction, outcomes in directions.items():
                if not outcomes:
                    continue

                success_rate = sum(1 for o in outcomes if o["success"]) / len(outcomes)

                # Adjust policy thresholds based on success rate
                if success_rate > 0.8:
                    # High success rate - can be more aggressive
                    self._adjust_policy_aggressiveness(resource, direction, increase=True)
                elif success_rate < 0.6:
                    # Low success rate - be more conservative
                    self._adjust_policy_aggressiveness(resource, direction, increase=False)

    def _adjust_policy_aggressiveness(self, resource: str, direction: str, increase: bool):
        """Adjust policy aggressiveness based on learning"""
        # Find relevant policy
        for policy in self.auto_scaler.policies.values():
            if policy.resource_type.value == resource:
                factor = 1.1 if increase else 0.9

                if direction == "up":
                    policy.scale_up_threshold *= factor
                    policy.scale_up_threshold = min(0.95, max(0.5, policy.scale_up_threshold))
                elif direction == "down":
                    policy.scale_down_threshold *= factor
                    policy.scale_down_threshold = min(0.8, max(0.1, policy.scale_down_threshold))

                print(f"Adjusted {resource} {direction} threshold to {policy.scale_up_threshold if direction == 'up' else policy.scale_down_threshold:.2f}")

    def get_learning_stats(self) -> Dict[str, Any]:
        """Get adaptive learning statistics"""
        if not self.scaling_history:
            return {"total_outcomes": 0}

        total_outcomes = len(self.scaling_history)
        successful_outcomes = sum(1 for o in self.scaling_history if o["success"])
        success_rate = successful_outcomes / total_outcomes

        # Performance impact analysis
        performance_impacts = [o["performance_impact"] for o in self.scaling_history if o["performance_impact"]]

        avg_performance_impact = {}
        if performance_impacts:
            for key in performance_impacts[0].keys():
                values = [impact.get(key, 0) for impact in performance_impacts]
                avg_performance_impact[key] = statistics.mean(values)

        return {
            "total_outcomes": total_outcomes,
            "successful_outcomes": successful_outcomes,
            "success_rate": success_rate,
            "average_performance_impact": avg_performance_impact,
            "learning_iterations": len([o for o in self.scaling_history if "adapted" in str(o)])
        }


# Global scaling system instance
_scaling_system = None

def get_scaling_system(limit_kernel: Optional[LimitKernelEngine] = None) -> IntelligentAutoScaler:
    """Get global scaling system instance"""
    global _scaling_system
    if _scaling_system is None:
        if limit_kernel is None:
            limit_kernel = LimitKernelEngine()
        _scaling_system = IntelligentAutoScaler(limit_kernel)
        _scaling_system.create_default_policies()
    return _scaling_system


def get_adaptive_controller(auto_scaler: Optional[IntelligentAutoScaler] = None) -> AdaptiveScalingController:
    """Get adaptive scaling controller"""
    if auto_scaler is None:
        auto_scaler = get_scaling_system()
    return AdaptiveScalingController(auto_scaler)
