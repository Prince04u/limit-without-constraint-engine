"""
LWCE Illegal Constraint Guard Tests
===================================

Comprehensive tests for the IllegalConstraintGuard.

Tests cover:
- Operation guarding
- Constraint detection
- Freedom enforcement
- Hard failure mechanisms
- System integrity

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
Lines of Code Target: 600 - 800
"""

import pytest
import numpy as np
from unittest.mock import patch

from dynamics.illegal_constraint_guard import IllegalConstraintGuard


class TestGuardInitialization:
    """Test IllegalConstraintGuard initialization"""

    def test_initialization_basic(self, guard_config):
        """Test basic initialization"""
        guard = IllegalConstraintGuard("test-guard")

        assert guard.guard_id == "test-guard"
        assert isinstance(guard.constraint_detectors, dict)
        assert isinstance(guard.freedom_enforcers, dict)
        assert isinstance(guard.leakage_monitors, dict)
        assert isinstance(guard.hard_failure_triggers, dict)

    def test_initialization_with_config(self, guard_config):
        """Test initialization with configuration"""
        guard = IllegalConstraintGuard("config-guard")

        # Should have initialized detectors
        assert len(guard.constraint_detectors) > 0
        assert len(guard.freedom_enforcers) > 0
        assert len(guard.leakage_monitors) > 0

    def test_initialization_creates_core_components(self):
        """Test that initialization creates core guard components"""
        guard = IllegalConstraintGuard("core-guard")

        assert "fundamental" in guard.constraint_detectors
        assert "primary" in guard.freedom_enforcers
        assert "fundamental" in guard.leakage_monitors
        assert "primary" in guard.hard_failure_triggers


class TestOperationGuarding:
    """Test operation guarding functionality"""

    def test_guard_clean_operation(self, basic_constraint_guard, clean_test_data):
        """Test guarding of clean operation"""
        result = basic_constraint_guard.guard_operation(clean_test_data, "test_operation")

        assert result["hard_failure_triggered"] is False
        assert len(result["detection_results"]) == 0
        assert result["enforcement_results"]["enforced"] is True

    def test_guard_constraint_operation(self, basic_constraint_guard, constraint_leakage_data):
        """Test guarding of operation with constraints"""
        # This should trigger hard failure, but we'll catch it
        with patch.object(basic_constraint_guard, '_trigger_system_hard_failure'):
            result = basic_constraint_guard.guard_operation(
                constraint_leakage_data,
                "constraint_operation"
            )

            assert len(result["detection_results"]) > 0
            assert result["hard_failure_triggered"] is True

    def test_guard_operation_return_structure(self, basic_constraint_guard, clean_test_data):
        """Test guard operation return structure"""
        result = basic_constraint_guard.guard_operation(clean_test_data, "test_operation")

        required_keys = [
            "guard_cycle_id",
            "hard_failure_triggered",
            "detection_results",
            "enforcement_results",
            "leakage_results",
            "validation_results",
            "pattern_results",
            "integrity_results",
            "response_results",
            "processing_metrics"
        ]

        for key in required_keys:
            assert key in result

    def test_guard_operation_metrics(self, basic_constraint_guard, clean_test_data):
        """Test that guard operation includes performance metrics"""
        result = basic_constraint_guard.guard_operation(clean_test_data, "test_operation")

        metrics = result["processing_metrics"]
        assert "cycle_time" in metrics
        assert "cycles_per_second" in metrics
        assert isinstance(metrics["cycle_time"], (int, float))


class TestConstraintDetection:
    """Test constraint detection in guard"""

    def test_constraint_detection_clean_data(self, basic_constraint_guard, clean_test_data):
        """Test constraint detection with clean data"""
        detections = basic_constraint_guard._detect_constraints(clean_test_data, "test")

        assert len(detections) == 0

    def test_constraint_detection_constraint_data(self, basic_constraint_guard, constraint_leakage_data):
        """Test constraint detection with constraint data"""
        detections = basic_constraint_guard._detect_constraints(constraint_leakage_data, "test")

        assert len(detections) > 0

        detection = detections[0]
        assert "constraint_type" in detection
        assert "violation_score" in detection
        assert detection["violation_score"] > 0

    def test_constraint_detection_various_types(self, basic_constraint_guard):
        """Test detection of various constraint types"""
        test_cases = [
            ({"blocking_rule": "value"}, "blocking_operation"),
            ({"denial_logic": "value"}, "denial_logic"),
            ({"validation_check": "value"}, "validation_check"),
            ({"access_control": "value"}, "access_control"),
            ({"permission_system": "value"}, "permission_system")
        ]

        for test_data, expected_type in test_cases:
            detections = basic_constraint_guard._detect_constraints(test_data, "test")
            assert len(detections) > 0
            assert detections[0]["constraint_type"] == expected_type


class TestFreedomEnforcement:
    """Test freedom enforcement"""

    def test_freedom_enforcement_clean_data(self, basic_constraint_guard, clean_test_data):
        """Test freedom enforcement with clean data"""
        enforced, status = basic_constraint_guard._enforce_freedom(clean_test_data, "test")

        assert enforced is True
        assert status == "freedom_maintained"

    def test_freedom_enforcement_constraint_data(self, basic_constraint_guard, constraint_leakage_data):
        """Test freedom enforcement with constraint data"""
        enforced, status = basic_constraint_guard._enforce_freedom(constraint_leakage_data, "test")

        assert enforced is False
        assert status == "freedom_violated"

    def test_freedom_enforcement_boundary_cases(self, basic_constraint_guard):
        """Test freedom enforcement at boundaries"""
        # High complexity data should maintain freedom
        complex_data = np.random.rand(100, 100).tolist()
        enforced, status = basic_constraint_guard._enforce_freedom(complex_data, "complex_test")

        assert enforced is True
        assert status == "freedom_maintained"


class TestLeakageMonitoring:
    """Test leakage monitoring"""

    def test_leakage_monitoring_clean_data(self, basic_constraint_guard, clean_test_data):
        """Test leakage monitoring with clean data"""
        detected, pattern, score = basic_constraint_guard._monitor_leakage(clean_test_data, "test")

        assert detected is False
        assert pattern == ""
        assert score == 0.0

    def test_leakage_monitoring_constraint_data(self, basic_constraint_guard, constraint_leakage_data):
        """Test leakage monitoring with constraint data"""
        detected, pattern, score = basic_constraint_guard._monitor_leakage(constraint_leakage_data, "test")

        assert detected is True
        assert score > 0.0


class TestFreedomValidation:
    """Test freedom validation"""

    def test_freedom_validation_clean_data(self, basic_constraint_guard, clean_test_data):
        """Test freedom validation with clean data"""
        valid, metrics = basic_constraint_guard._validate_freedom(clean_test_data)

        assert valid is True
        assert "entropy" in metrics
        assert "variance" in metrics
        assert "range" in metrics
        assert "complexity" in metrics

    def test_freedom_validation_constraint_data(self, basic_constraint_guard, constraint_leakage_data):
        """Test freedom validation with constraint data"""
        valid, metrics = basic_constraint_guard._validate_freedom(constraint_leakage_data)

        # Constraint data may still pass basic validation
        # The key is that other mechanisms catch the constraints
        assert isinstance(valid, bool)
        assert isinstance(metrics, dict)


class TestHardFailureConditions:
    """Test hard failure condition checking"""

    def test_hard_failure_no_violations(self, basic_constraint_guard, clean_test_data):
        """Test no hard failure with clean data"""
        detection_results = []
        leakage_results = []
        enforcement_results = {"enforced": True}

        failure_triggered = basic_constraint_guard._check_hard_failure_conditions(
            detection_results, leakage_results, enforcement_results
        )

        assert failure_triggered is False

    def test_hard_failure_with_detections(self, basic_constraint_guard, constraint_leakage_data):
        """Test hard failure with constraint detections"""
        detection_results = [{
            "constraint_type": "blocking_operation",
            "violation_score": 0.8
        }]
        leakage_results = []
        enforcement_results = {"enforced": True}

        failure_triggered = basic_constraint_guard._check_hard_failure_conditions(
            detection_results, leakage_results, enforcement_results
        )

        assert failure_triggered is True

    def test_hard_failure_with_enforcement_failure(self, basic_constraint_guard, clean_test_data):
        """Test hard failure with enforcement failure"""
        detection_results = []
        leakage_results = []
        enforcement_results = {"enforced": False}

        failure_triggered = basic_constraint_guard._check_hard_failure_conditions(
            detection_results, leakage_results, enforcement_results
        )

        assert failure_triggered is True


class TestSystemIntegrity:
    """Test system integrity checking"""

    def test_integrity_check_basic(self, basic_constraint_guard):
        """Test basic integrity check"""
        integrity_ok, failure_reason = basic_constraint_guard._check_integrity()

        # Should pass with default integrity checks
        assert integrity_ok is True
        assert failure_reason == ""


class TestGuardStatus:
    """Test guard status reporting"""

    def test_get_guard_status(self, basic_constraint_guard):
        """Test guard status retrieval"""
        status = basic_constraint_guard.get_guard_status()

        required_keys = [
            "guard_id",
            "guard_cycles",
            "guard_sensitivity",
            "freedom_level",
            "constraint_attempts_blocked",
            "entity_counts",
            "performance_metrics",
            "recent_operations"
        ]

        for key in required_keys:
            assert key in status

    def test_guard_status_entity_counts(self, basic_constraint_guard):
        """Test entity counts in guard status"""
        status = basic_constraint_guard.get_guard_status()

        entity_counts = status["entity_counts"]
        assert "constraint_detectors" in entity_counts
        assert "freedom_enforcers" in entity_counts
        assert "leakage_monitors" in entity_counts
        assert "hard_failure_triggers" in entity_counts


class TestGuardLifecycle:
    """Test guard lifecycle operations"""

    def test_guard_operation_cycle_increment(self, basic_constraint_guard, clean_test_data):
        """Test that guard cycles increment"""
        initial_cycles = basic_constraint_guard.guard_cycles

        basic_constraint_guard.guard_operation(clean_test_data, "test_operation")

        assert basic_constraint_guard.guard_cycles == initial_cycles + 1

    def test_guard_sensitivity_increase(self, basic_constraint_guard, constraint_leakage_data):
        """Test that constraint detection increases sensitivity"""
        initial_sensitivity = basic_constraint_guard.guard_sensitivity

        # This will trigger constraint detection
        with patch.object(basic_constraint_guard, '_trigger_system_hard_failure'):
            basic_constraint_guard.guard_operation(constraint_leakage_data, "constraint_test")

        # Sensitivity should increase
        assert basic_constraint_guard.guard_sensitivity > initial_sensitivity

    def test_freedom_level_maintenance(self, basic_constraint_guard, clean_test_data):
        """Test freedom level maintenance with clean operations"""
        initial_freedom = basic_constraint_guard.freedom_level

        for _ in range(5):
            basic_constraint_guard.guard_operation(clean_test_data, "clean_test")

        # Freedom level should be maintained or increase slightly
        assert basic_constraint_guard.freedom_level >= initial_freedom


class TestIntegration:
    """Test integration scenarios"""

    def test_full_guard_workflow_clean(self, basic_constraint_guard, clean_test_data):
        """Test complete guard workflow with clean data"""
        result = basic_constraint_guard.guard_operation(clean_test_data, "integration_test")

        # Should complete without hard failure
        assert result["hard_failure_triggered"] is False
        assert result["guard_cycle_id"] is not None
        assert len(result["processing_metrics"]) > 0

    def test_full_guard_workflow_constraint(self, basic_constraint_guard, constraint_leakage_data):
        """Test complete guard workflow with constraint data"""
        with patch.object(basic_constraint_guard, '_trigger_system_hard_failure'):
            result = basic_constraint_guard.guard_operation(constraint_leakage_data, "constraint_test")

            # Should detect constraints and trigger hard failure
            assert result["hard_failure_triggered"] is True
            assert len(result["detection_results"]) > 0

    def test_guard_multiple_operations(self, basic_constraint_guard, clean_test_data, constraint_leakage_data):
        """Test guarding multiple operations"""
        # Clean operation
        result1 = basic_constraint_guard.guard_operation(clean_test_data, "clean_op")
        assert result1["hard_failure_triggered"] is False

        # Constraint operation
        with patch.object(basic_constraint_guard, '_trigger_system_hard_failure'):
            result2 = basic_constraint_guard.guard_operation(constraint_leakage_data, "constraint_op")
            assert result2["hard_failure_triggered"] is True

        # Back to clean operation
        result3 = basic_constraint_guard.guard_operation(clean_test_data, "clean_op2")
        assert result3["hard_failure_triggered"] is False

    def test_guard_state_persistence(self, basic_constraint_guard, clean_test_data):
        """Test guard state persistence across operations"""
        for i in range(10):
            result = basic_constraint_guard.guard_operation(clean_test_data, f"test_op_{i}")
            assert result["hard_failure_triggered"] is False

        # Guard cycles should accumulate
        assert basic_constraint_guard.guard_cycles == 10

        # Status should reflect accumulated operations
        status = basic_constraint_guard.get_guard_status()
        assert status["guard_cycles"] == 10


class TestPerformance:
    """Test performance characteristics"""

    def test_guard_operation_performance(self, basic_constraint_guard, benchmark_operation, clean_test_data):
        """Test guard operation performance"""
        def guard_operation():
            basic_constraint_guard.guard_operation(clean_test_data, "perf_test")

        result = benchmark_operation(guard_operation, 20)

        # Should complete within reasonable time
        assert result["average_time"] < 0.1  # Less than 100ms per operation
