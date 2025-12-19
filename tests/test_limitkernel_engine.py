"""
LWCE Limit Kernel Engine Tests
==============================

Comprehensive tests for the LimitKernel engine.

Tests cover:
- Limit registration and management
- Structural pressure application
- Saturation detection
- Constraint freedom validation
- Performance and scaling
- Error handling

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
Version: 10× ULTRA SCALE
Lines of Code Target: 800 - 1,200
"""

import pytest
import numpy as np
from unittest.mock import Mock, patch

from core.limitkernel_engine import LimitKernel


class TestLimitKernelInitialization:
    """Test LimitKernel initialization"""

    def test_initialization_basic(self, sample_limit_config):
        """Test basic initialization"""
        kernel = LimitKernel(sample_limit_config)

        assert kernel.config == sample_limit_config
        assert isinstance(kernel.current_state, dict)
        assert isinstance(kernel.limit_registry, dict)
        assert isinstance(kernel.pressure_field, np.ndarray)
        assert kernel.saturation_level == 0.0
        assert kernel.max_saturation == sample_limit_config["max_saturation"]

    def test_initialization_field_dimensions(self, sample_limit_config):
        """Test initialization with field dimensions"""
        kernel = LimitKernel(sample_limit_config)

        expected_shape = sample_limit_config["field_dimensions"]
        assert kernel.pressure_field.shape == expected_shape

    def test_initialization_constraint_validation(self, constraint_leakage_data):
        """Test that initialization validates constraints"""
        with pytest.raises(ValueError, match="CONSTRAINT LEAKAGE DETECTED"):
            LimitKernel(constraint_leakage_data)

    def test_initialization_without_config(self):
        """Test initialization without explicit config"""
        kernel = LimitKernel({})

        assert kernel.config == {}
        assert kernel.pressure_field.shape == (100, 100)  # default
        assert kernel.max_saturation == 1.0  # default


class TestLimitRegistration:
    """Test limit registration functionality"""

    def test_register_limit_basic(self, basic_limit_kernel, sample_limit_definition):
        """Test basic limit registration"""
        kernel = basic_limit_kernel

        kernel.register_limit("TestLimit", sample_limit_definition["properties"])

        assert "TestLimit" in kernel.limit_registry
        assert kernel.limit_registry["TestLimit"] == sample_limit_definition["properties"]

    def test_register_limit_constraint_validation(self, basic_limit_kernel, constraint_leakage_data):
        """Test that limit registration validates constraints"""
        kernel = basic_limit_kernel

        with pytest.raises(ValueError, match="CONSTRAINT LEAKAGE DETECTED"):
            kernel.register_limit("ForbiddenLimit", constraint_leakage_data)

    def test_register_multiple_limits(self, basic_limit_kernel):
        """Test registering multiple limits"""
        kernel = basic_limit_kernel

        limits = {
            "Limit1": {"INTENSITY": "HIGH", "CURVATURE": "WIDE"},
            "Limit2": {"INTENSITY": "MEDIUM", "CURVATURE": "NORMAL"},
            "Limit3": {"INTENSITY": "LOW", "CURVATURE": "NARROW"}
        }

        for name, definition in limits.items():
            kernel.register_limit(name, definition)

        assert len(kernel.limit_registry) == 3
        for name in limits.keys():
            assert name in kernel.limit_registry

    def test_register_limit_with_constants(self, basic_limit_kernel):
        """Test limit registration with constant resolution"""
        kernel = basic_limit_kernel

        limit_def = {
            "INTENSITY": "HIGH",  # Should resolve to 1.0
            "CURVATURE": "NORMAL",  # Should resolve to 1.0
            "VALUE": 42.5
        }

        kernel.register_limit("ConstantLimit", limit_def)

        assert kernel.limit_registry["ConstantLimit"]["INTENSITY"] == "HIGH"
        assert kernel.limit_registry["ConstantLimit"]["CURVATURE"] == "NORMAL"


class TestStructuralPressureApplication:
    """Test structural pressure application"""

    def test_apply_limits_to_state_basic(self, basic_limit_kernel, sample_limit_definition):
        """Test basic limit application to system state"""
        kernel = basic_limit_kernel

        # Register a limit
        kernel.register_limit("TestLimit", sample_limit_definition["properties"])

        # Apply to system state
        system_state = {"data_volume": 1000, "active_processes": 50}
        result = kernel.apply_limits_to_state(system_state)

        assert "structural_pressure" in result
        assert "saturation_level" in result
        assert isinstance(result["structural_pressure"], list)
        assert isinstance(result["saturation_level"], float)

    def test_apply_limits_constraint_validation(self, basic_limit_kernel, constraint_leakage_data):
        """Test that limit application validates constraints"""
        kernel = basic_limit_kernel

        with pytest.raises(ValueError, match="CONSTRAINT LEAKAGE DETECTED"):
            kernel.apply_limits_to_state(constraint_leakage_data)

    def test_apply_limits_saturation_accumulation(self, basic_limit_kernel):
        """Test saturation level accumulation over multiple applications"""
        kernel = basic_limit_kernel

        # Register high-intensity limit
        kernel.register_limit("HighLimit", {"INTENSITY": "HIGH", "CURVATURE": "WIDE"})

        initial_saturation = kernel.saturation_level

        # Apply multiple times
        system_state = {"data_volume": 1000, "active_processes": 50}
        for _ in range(5):
            kernel.apply_limits_to_state(system_state)

        # Saturation should increase
        assert kernel.saturation_level > initial_saturation

    def test_apply_limits_pressure_field_modification(self, basic_limit_kernel):
        """Test that limit application modifies pressure field"""
        kernel = basic_limit_kernel

        initial_pressure = kernel.pressure_field.copy()

        kernel.register_limit("TestLimit", {"INTENSITY": "MEDIUM", "CURVATURE": "NORMAL"})

        system_state = {"data_volume": 1000, "active_processes": 50}
        kernel.apply_limits_to_state(system_state)

        # Pressure field should be modified
        assert not np.array_equal(kernel.pressure_field, initial_pressure)


class TestSaturationDetection:
    """Test saturation detection and termination"""

    def test_saturation_detection_basic(self, basic_limit_kernel):
        """Test basic saturation detection"""
        kernel = basic_limit_kernel

        # Set saturation level below threshold
        kernel.saturation_level = 0.5
        assert not kernel.check_for_termination()

        # Set saturation level above threshold
        kernel.saturation_level = 0.96  # Above max_saturation of 0.95
        assert kernel.check_for_termination()

    def test_saturation_level_capping(self, basic_limit_kernel):
        """Test that saturation level is capped at max_saturation"""
        kernel = basic_limit_kernel

        # Register high-intensity limit and apply multiple times
        kernel.register_limit("HighLimit", {"INTENSITY": "HIGH", "CURVATURE": "WIDE"})

        system_state = {"data_volume": 10000, "active_processes": 500}

        # Apply many times to build saturation
        for _ in range(50):
            kernel.apply_limits_to_state(system_state)

        # Saturation should not exceed max_saturation
        assert kernel.saturation_level <= kernel.max_saturation

    def test_termination_message(self, basic_limit_kernel, caplog):
        """Test termination message logging"""
        kernel = basic_limit_kernel

        kernel.saturation_level = 1.0  # Above threshold
        kernel.check_for_termination()

        # Check that termination message was logged
        assert "TERMINATION IMMINENT" in caplog.text


class TestPressureFieldOperations:
    """Test pressure field operations"""

    def test_get_pressure_field(self, basic_limit_kernel):
        """Test pressure field retrieval"""
        kernel = basic_limit_kernel

        field = kernel.get_current_pressure_field()

        assert isinstance(field, np.ndarray)
        assert field.shape == kernel.pressure_field.shape

    def test_get_saturation_level(self, basic_limit_kernel):
        """Test saturation level retrieval"""
        kernel = basic_limit_kernel

        saturation = kernel.get_saturation_level()

        assert isinstance(saturation, float)
        assert 0.0 <= saturation <= kernel.max_saturation

    def test_get_limit_registry(self, basic_limit_kernel, sample_limit_definition):
        """Test limit registry retrieval"""
        kernel = basic_limit_kernel

        kernel.register_limit("TestLimit", sample_limit_definition["properties"])
        registry = kernel.get_limit_registry()

        assert isinstance(registry, dict)
        assert "TestLimit" in registry


class TestConstraintValidation:
    """Test constraint validation mechanisms"""

    def test_constraint_detection_keywords(self, basic_limit_kernel):
        """Test detection of constraint keywords"""
        kernel = basic_limit_kernel

        forbidden_data = {
            "blocking_rule": "true",
            "denial_logic": "enabled",
            "constraint_check": "required"
        }

        with pytest.raises(ValueError, match="CONSTRAINT LEAKAGE DETECTED"):
            kernel._validate_no_constraints(forbidden_data)

    def test_constraint_detection_nested(self, basic_limit_kernel):
        """Test detection of nested constraint keywords"""
        kernel = basic_limit_kernel

        nested_data = {
            "limit": {
                "properties": {
                    "rule": "forbidden",
                    "check": "required"
                }
            }
        }

        with pytest.raises(ValueError, match="CONSTRAINT LEAKAGE DETECTED"):
            kernel._validate_no_constraints(nested_data)

    def test_valid_data_passes_validation(self, basic_limit_kernel, clean_test_data):
        """Test that valid data passes constraint validation"""
        kernel = basic_limit_kernel

        # Should not raise an exception
        kernel._validate_no_constraints(clean_test_data)


class TestPerformance:
    """Test performance characteristics"""

    def test_limit_registration_performance(self, basic_limit_kernel, benchmark_operation):
        """Test limit registration performance"""
        kernel = basic_limit_kernel

        def register_operation():
            kernel.register_limit(f"PerfLimit_{np.random.randint(1000)}",
                                {"INTENSITY": "MEDIUM", "CURVATURE": "NORMAL"})

        result = benchmark_operation(register_operation, 100)

        # Should complete within reasonable time
        assert result["average_time"] < 0.01  # Less than 10ms per operation

    def test_limit_application_performance(self, basic_limit_kernel, benchmark_operation):
        """Test limit application performance"""
        kernel = basic_limit_kernel

        # Register some limits
        for i in range(10):
            kernel.register_limit(f"PerfLimit{i}",
                                {"INTENSITY": "MEDIUM", "CURVATURE": "NORMAL"})

        system_state = {"data_volume": 1000, "active_processes": 50}

        def apply_operation():
            kernel.apply_limits_to_state(system_state)

        result = benchmark_operation(apply_operation, 50)

        # Should complete within reasonable time
        assert result["average_time"] < 0.1  # Less than 100ms per operation


class TestErrorHandling:
    """Test error handling"""

    def test_invalid_config_handling(self):
        """Test handling of invalid configuration"""
        invalid_config = {
            "field_dimensions": "invalid",  # Should be tuple
            "max_saturation": "invalid"     # Should be float
        }

        # Should handle gracefully or raise appropriate error
        with pytest.raises((TypeError, ValueError)):
            LimitKernel(invalid_config)

    def test_empty_limit_definition(self, basic_limit_kernel):
        """Test handling of empty limit definition"""
        kernel = basic_limit_kernel

        # Should handle empty definition
        kernel.register_limit("EmptyLimit", {})

        assert "EmptyLimit" in kernel.limit_registry

    def test_none_input_handling(self, basic_limit_kernel):
        """Test handling of None inputs"""
        kernel = basic_limit_kernel

        # Should handle None input gracefully
        with pytest.raises((TypeError, AttributeError)):
            kernel.apply_limits_to_state(None)


class TestIntegration:
    """Test integration scenarios"""

    def test_full_limit_lifecycle(self, basic_limit_kernel, sample_limit_definition):
        """Test complete limit lifecycle"""
        kernel = basic_limit_kernel

        # 1. Register limit
        kernel.register_limit("LifecycleLimit", sample_limit_definition["properties"])
        assert "LifecycleLimit" in kernel.limit_registry

        # 2. Apply limit multiple times
        system_state = {"data_volume": 1000, "active_processes": 50}
        for _ in range(10):
            result = kernel.apply_limits_to_state(system_state)
            assert "structural_pressure" in result
            assert "saturation_level" in result

        # 3. Check saturation accumulation
        assert kernel.saturation_level > 0

        # 4. Verify pressure field modification
        initial_field = np.zeros_like(kernel.pressure_field)
        assert not np.array_equal(kernel.pressure_field, initial_field)

    def test_multiple_limits_interaction(self, basic_limit_kernel):
        """Test interaction between multiple limits"""
        kernel = basic_limit_kernel

        # Register multiple limits with different intensities
        limits = [
            {"name": "LowLimit", "intensity": "LOW", "curvature": "NARROW"},
            {"name": "MedLimit", "intensity": "MEDIUM", "curvature": "NORMAL"},
            {"name": "HighLimit", "intensity": "HIGH", "curvature": "WIDE"}
        ]

        for limit in limits:
            kernel.register_limit(limit["name"], {
                "INTENSITY": limit["intensity"],
                "CURVATURE": limit["curvature"]
            })

        # Apply limits
        system_state = {"data_volume": 1000, "active_processes": 50}
        result = kernel.apply_limits_to_state(system_state)

        # Should have combined effect
        assert result["saturation_level"] > 0
        assert len(result["structural_pressure"]) > 0

    def test_constraint_free_operation(self, basic_limit_kernel, clean_test_data):
        """Test that operations remain constraint-free"""
        kernel = basic_limit_kernel

        # Register clean limit
        kernel.register_limit("CleanLimit", clean_test_data)

        # Apply to clean system state
        result = kernel.apply_limits_to_state(clean_test_data)

        # Validate LWCE operation
        from conftest import validate_lwce_operation
        assert validate_lwce_operation(result)

        # Check that result contains no constraint keywords
        from conftest import assert_no_constraint_leakage
        assert_no_constraint_leakage(result, "limit_application_result")
