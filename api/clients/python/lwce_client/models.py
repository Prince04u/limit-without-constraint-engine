"""
LWCE Client Data Models
=======================

Type-safe data models for LWCE API requests and responses.
All models maintain constraint freedom and provide comprehensive validation.

Author: LWCE Core Team
"""

from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class LimitType(Enum):
    """Limit entity types"""
    SOFTLIMIT = "SOFTLIMIT"
    CONSTRAINTVOID = "CONSTRAINTVOID"
    INVARIANTLOCK = "INVARIANTLOCK"
    COMPRESSIONGRADIENT = "COMPRESSIONGRADIENT"
    FLOWSIMULATION = "FLOWSIMULATION"
    INTERFERENCEPATTERN = "INTERFERENCEPATTERN"
    FLEXURESHEAR = "FLEXURESHEAR"
    LIMITDEBT = "LIMITDEBT"
    FREEDOMBOUNDARY = "FREEDOMBOUNDARY"


class LimitIntensity(Enum):
    """Limit intensity levels"""
    MINIMAL = "MINIMAL"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    EXTREME = "EXTREME"
    SATURATED = "SATURATED"


class LimitCurvature(Enum):
    """Limit curvature patterns"""
    FLAT = "FLAT"
    NARROW = "NARROW"
    WIDE = "WIDE"
    COMPLEX = "COMPLEX"
    FRACTAL = "FRACTAL"


class CompilationTarget(Enum):
    """LWL compilation targets"""
    PYTHON_DICT = "PYTHON_DICT"
    JSON_CONFIG = "JSON_CONFIG"
    YAML_CONFIG = "YAML_CONFIG"
    EXECUTABLE_CODE = "EXECUTABLE_CODE"
    LLVM_IR = "LLVM_IR"
    WEBASSEMBLY = "WEBASSEMBLY"
    CUDA_KERNEL = "CUDA_KERNEL"
    OPENCL_KERNEL = "OPENCL_KERNEL"
    LWCE_ENGINE_CONFIG = "LWCE_ENGINE_CONFIG"


@dataclass
class LimitDefinition:
    """
    Complete limit entity definition.

    Represents a limit with all its structural pressure characteristics.
    """
    id: str
    type: LimitType
    intensity: Optional[LimitIntensity] = None
    curvature: Optional[LimitCurvature] = None
    pressure_coefficient: Optional[float] = None
    deformation_field: Optional[Dict[str, float]] = None
    properties: Optional[Dict[str, Any]] = None

    def __post_init__(self):
        """Validate limit definition maintains constraint freedom"""
        if not self.id or not self.type:
            raise ValueError("Limit must have id and type")

        # Ensure no constraint-like properties
        self._validate_constraint_freedom()

    def _validate_constraint_freedom(self):
        """Validate that limit definition contains no constraints"""
        constraint_keywords = [
            "block", "deny", "forbid", "restrict", "enforce",
            "validate", "check", "rule", "limit", "constraint"
        ]

        def check_value(value):
            if isinstance(value, str):
                value_lower = value.lower()
                if any(keyword in value_lower for keyword in constraint_keywords):
                    raise ValueError(f"Constraint keyword detected in limit definition: {value}")
            elif isinstance(value, dict):
                for v in value.values():
                    check_value(v)
            elif isinstance(value, list):
                for v in value:
                    check_value(v)

        if self.properties:
            check_value(self.properties)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for API requests"""
        data = {
            "id": self.id,
            "type": self.type.value
        }

        if self.intensity:
            data["intensity"] = self.intensity.value
        if self.curvature:
            data["curvature"] = self.curvature.value
        if self.pressure_coefficient is not None:
            data["pressure_coefficient"] = self.pressure_coefficient
        if self.deformation_field:
            data["deformation_field"] = self.deformation_field
        if self.properties:
            data["properties"] = self.properties

        return data


@dataclass
class ProcessingResult:
    """
    Comprehensive limit processing result.

    Contains all outputs from a complete limit processing cycle.
    """
    cycle_id: str
    status: str
    timestamp: str
    structural_pressure: Optional[List[float]] = None
    saturation_level: Optional[float] = None
    constraint_free_verified: Optional[bool] = None
    analytics: Optional[Dict[str, Any]] = None
    predictions: Optional[Dict[str, Any]] = None
    optimizations: Optional[Dict[str, Any]] = None
    processing_time: Optional[float] = None
    memory_usage: Optional[int] = None
    trace_id: Optional[str] = None

    def is_saturated(self) -> bool:
        """Check if processing reached saturation termination"""
        return self.status == "SATURATION_REACHED" or (self.saturation_level or 0) >= 1.0

    def is_constraint_free(self) -> bool:
        """Verify constraint freedom was maintained"""
        return self.constraint_free_verified is True

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Extract performance metrics"""
        return {
            "processing_time": self.processing_time,
            "memory_usage": self.memory_usage,
            "cycle_efficiency": len(self.structural_pressure or []) / (self.processing_time or 1),
            "saturation_rate": self.saturation_level
        }


@dataclass
class LWLSrcCode:
    """
    LWL source code for compilation and execution.
    """
    code: str
    target: CompilationTarget = CompilationTarget.PYTHON_DICT
    optimization_level: int = 1

    def __post_init__(self):
        """Validate LWL code and parameters"""
        if not self.code or not self.code.strip():
            raise ValueError("LWL code cannot be empty")

        if not (0 <= self.optimization_level <= 3):
            raise ValueError("Optimization level must be between 0 and 3")


@dataclass
class CompilationResult:
    """
    LWL compilation result.
    """
    success: bool
    compilation_time: float
    compiled_limits: Optional[List[LimitDefinition]] = None
    errors: Optional[List[str]] = None
    warnings: Optional[List[str]] = None
    optimization_applied: Optional[List[str]] = None
    code_size: Optional[int] = None

    def has_errors(self) -> bool:
        """Check if compilation had errors"""
        return not self.success or bool(self.errors)

    def get_error_summary(self) -> str:
        """Get summary of compilation errors"""
        if not self.errors:
            return "No errors"
        return f"{len(self.errors)} error(s): {', '.join(self.errors[:3])}{'...' if len(self.errors) > 3 else ''}"


@dataclass
class StreamConfig:
    """
    Configuration for real-time data streaming.
    """
    filters: Optional[Dict[str, Any]] = None
    sampling_rate: float = 1.0
    compression: str = "none"
    format: str = "json"

    def __post_init__(self):
        """Validate stream configuration"""
        if not (0.1 <= self.sampling_rate <= 1.0):
            raise ValueError("Sampling rate must be between 0.1 and 1.0")

        valid_compression = ["none", "gzip", "lz4", "zstd"]
        if self.compression not in valid_compression:
            raise ValueError(f"Compression must be one of: {valid_compression}")

        valid_formats = ["json", "protobuf", "msgpack", "cbor"]
        if self.format not in valid_formats:
            raise ValueError(f"Format must be one of: {valid_formats}")


@dataclass
class MetricsSnapshot:
    """
    System metrics snapshot.
    """
    timestamp: str
    system_metrics: Optional[Dict[str, Any]] = None
    performance_metrics: Optional[Dict[str, Any]] = None
    anomaly_scores: Optional[Dict[str, Any]] = None

    def get_cpu_usage(self) -> Optional[float]:
        """Get current CPU usage"""
        return self.system_metrics.get("cpu_usage") if self.system_metrics else None

    def get_memory_usage(self) -> Optional[float]:
        """Get current memory usage"""
        return self.system_metrics.get("memory_usage") if self.system_metrics else None

    def get_constraint_freedom_index(self) -> Optional[float]:
        """Get constraint freedom index"""
        return self.system_metrics.get("constraint_freedom_index") if self.system_metrics else None

    def has_anomalies(self) -> bool:
        """Check if any anomalies are detected"""
        if not self.anomaly_scores:
            return False
        return any(score > 0.5 for score in self.anomaly_scores.values())


@dataclass
class OptimizationSuggestion:
    """
    Optimization suggestion with impact analysis.
    """
    type: str
    priority: str  # "critical", "high", "medium", "low"
    description: str
    estimated_impact: Dict[str, float]
    implementation_effort: str  # "low", "medium", "high"

    def get_impact_score(self) -> float:
        """Calculate overall impact score"""
        impact = self.estimated_impact
        score = (impact.get("performance_gain", 0) * 0.4 +
                impact.get("cost_reduction", 0) * 0.3 +
                impact.get("reliability_improvement", 0) * 0.3)
        return score


@dataclass
class ChaosTestResult:
    """
    Result of chaos engineering test.
    """
    experiment_id: str
    status: str
    start_time: str
    end_time: Optional[str] = None
    duration: Optional[int] = None
    disruptions: Optional[List[Dict[str, Any]]] = None
    system_impact: Optional[Dict[str, Any]] = None
    recovery_metrics: Optional[Dict[str, Any]] = None

    def was_successful(self) -> bool:
        """Check if chaos test revealed system resilience"""
        if not self.system_impact:
            return True  # No negative impact

        # Define success criteria
        max_downtime = 30  # seconds
        max_performance_degradation = 0.5  # 50%

        downtime = self.system_impact.get("downtime_seconds", 0)
        perf_degradation = self.system_impact.get("performance_degradation", 0)

        return downtime <= max_downtime and perf_degradation <= max_performance_degradation


@dataclass
class ConstraintFreedomValidation:
    """
    Result of comprehensive constraint freedom validation.
    """
    constraint_free: bool
    validation_timestamp: str
    violations_detected: int
    violation_details: Optional[List[Dict[str, Any]]] = None
    scan_duration: Optional[float] = None
    scan_coverage: Optional[Dict[str, Any]] = None

    def has_critical_violations(self) -> bool:
        """Check for critical constraint violations"""
        if not self.violation_details:
            return False

        return any(v.get("severity") == "critical" for v in self.violation_details)

    def get_violation_summary(self) -> str:
        """Get summary of constraint violations"""
        if self.violations_detected == 0:
            return "No constraint violations detected"

        critical = sum(1 for v in (self.violation_details or []) if v.get("severity") == "critical")
        high = sum(1 for v in (self.violation_details or []) if v.get("severity") == "high")

        return f"{self.violations_detected} violations ({critical} critical, {high} high)"


# Utility functions for model validation and conversion

def validate_limit_definition(data: Dict[str, Any]) -> LimitDefinition:
    """
    Validate and create LimitDefinition from dictionary.

    Args:
        data: Dictionary containing limit definition

    Returns:
        Validated LimitDefinition instance

    Raises:
        ValueError: If validation fails
    """
    required_fields = ["id", "type"]
    for field in required_fields:
        if field not in data:
            raise ValueError(f"Required field missing: {field}")

    # Convert string values to enums
    if isinstance(data.get("type"), str):
        data["type"] = LimitType(data["type"])
    if isinstance(data.get("intensity"), str):
        data["intensity"] = LimitIntensity(data["intensity"])
    if isinstance(data.get("curvature"), str):
        data["curvature"] = LimitCurvature(data["curvature"])

    return LimitDefinition(**data)


def processing_result_from_dict(data: Dict[str, Any]) -> ProcessingResult:
    """
    Create ProcessingResult from API response dictionary.

    Args:
        data: API response data

    Returns:
        ProcessingResult instance
    """
    # Handle timestamp conversion
    if "timestamp" in data and isinstance(data["timestamp"], str):
        # Keep as string for now, could add datetime conversion if needed
        pass

    return ProcessingResult(**data)


def create_stream_config(filters: Optional[Dict[str, Any]] = None,
                        sampling_rate: float = 1.0,
                        compression: str = "none",
                        format: str = "json") -> StreamConfig:
    """
    Create validated StreamConfig instance.

    Args:
        filters: Data filtering criteria
        sampling_rate: Data sampling rate (0.1 to 1.0)
        compression: Compression method
        format: Data serialization format

    Returns:
        Validated StreamConfig instance
    """
    return StreamConfig(
        filters=filters,
        sampling_rate=sampling_rate,
        compression=compression,
        format=format
    )
