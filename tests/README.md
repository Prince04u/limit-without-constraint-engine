# LWCE Test Suite

## Overview

The LWCE (Limit-Without-Constraint Engine) test suite provides comprehensive testing for the entire LWCE system, ensuring constraint freedom, performance, and correctness across all components.

## Key Features

- **Constraint Freedom Validation**: Hard-fail detection of any constraint keywords or logic
- **Performance Benchmarking**: Automated performance testing and regression detection
- **Integration Testing**: End-to-end workflow validation
- **Coverage Reporting**: 80% minimum code coverage requirement
- **Component Testing**: Isolated testing of all LWCE engines and components

## Core Principles

### ABSOLUTE NON-NEGOTIABLE RULES
- Constraints MUST NOT exist anywhere
- No rules, checks, validation, or enforcement
- No "allowed / forbidden / denied" logic
- Limits influence structure WITHOUT blocking behavior
- Any constraint leakage must hard-fail immediately

### PRIMARY COMPUTATIONAL AXIOM
Limits act as structural pressure, not prohibition. Nothing is ever blocked. Termination occurs only via limit saturation.

## Test Structure

```
tests/
├── conftest.py              # Test fixtures and utilities
├── pytest.ini              # Pytest configuration
├── run_tests.py            # Test runner script
├── requirements.txt        # Test dependencies
├── README.md              # This file
├── test_lwce_integration.py    # End-to-end integration tests
├── test_limitkernel_engine.py  # Limit kernel engine tests
├── test_lwl_dsl.py            # LWL DSL tests
├── test_constraint_void_engine.py  # Constraint void engine tests
└── test_illegal_constraint_guard.py  # Constraint guard tests
```

## Running Tests

### All Tests
```bash
python tests/run_tests.py
```

### Specific Test Categories
```bash
# Performance tests
python tests/run_tests.py --performance

# Integration tests
python tests/run_tests.py --integration

# Constraint freedom validation
python tests/run_tests.py --constraint-free
```

### Custom Test Patterns
```bash
# Run tests matching a pattern
python tests/run_tests.py --pattern "constraint"

# Verbose output
python tests/run_tests.py --verbose
```

### Constraint Freedom Validation
```bash
# Validate system constraint freedom
python tests/run_tests.py --validate-freedom
```

## Test Fixtures

### Core Fixtures
- `sample_limit_config`: Basic limit kernel configuration
- `basic_limit_kernel`: Initialized LimitKernel instance
- `constraint_void_config`: Constraint void engine configuration
- `basic_constraint_void`: Initialized ConstraintVoidEngine
- `guard_config`: Constraint guard configuration
- `basic_constraint_guard`: Initialized IllegalConstraintGuard

### Data Fixtures
- `clean_test_data`: Constraint-free test data
- `constraint_leakage_data`: Data containing constraint keywords (should trigger hard-fail)
- `sample_limit_definition`: Valid limit definition
- `sample_lwl_source`: Sample LWL DSL source code

## Test Categories

### Unit Tests
- Component isolation testing
- Function-level validation
- Error condition handling

### Integration Tests
- Cross-component interaction
- End-to-end workflows
- Data flow validation

### Performance Tests
- Benchmarking operations
- Memory usage validation
- Throughput testing

### Constraint Freedom Tests
- Keyword detection validation
- Hard-fail mechanism testing
- System integrity checking

## Writing Tests

### Test Naming Convention
- Files: `test_<component>_engine.py`
- Classes: `Test<ComponentName>`
- Methods: `test_<descriptive_name>`

### Constraint Validation
Always validate constraint freedom in tests:
```python
from conftest import assert_no_constraint_leakage, validate_lwce_operation

# Validate test data
assert_no_constraint_leakage(test_data, "test_context")

# Validate LWCE operation results
assert validate_lwce_operation(result)
```

### Performance Testing
Use benchmarking utilities:
```python
from conftest import benchmark_operation

def test_operation_performance(benchmark_operation, fixture):
    def operation():
        # Code to benchmark
        pass

    result = benchmark_operation(operation, iterations=100)
    assert result["average_time"] < 0.01  # Less than 10ms
```

## Coverage Requirements

- Minimum 80% code coverage
- All critical paths tested
- Error conditions covered
- Edge cases included

## Constraint Detection

The test suite includes comprehensive constraint detection that will hard-fail on:

- Keywords: `constraint`, `rule`, `block`, `forbid`, `deny`, `allow`, `restrict`, `validate`, `check`
- Logic patterns implying constraints
- Any form of blocking or limiting behavior

## Performance Benchmarks

Key performance targets:
- Limit kernel operations: < 50ms average
- Constraint guard operations: < 20ms average
- LWL compilation: < 100ms average
- Integration workflows: < 1s total

## Integration Testing

End-to-end tests cover:
- LWL → Limit Kernel pipeline
- Multi-component orchestration
- Large-scale operations
- System recovery scenarios

## Continuous Integration

The test suite is designed for CI/CD integration:
- Automated test execution
- Coverage reporting
- Performance regression detection
- Constraint freedom validation

## Debugging Tests

### Verbose Output
```bash
python tests/run_tests.py --verbose
```

### Specific Test Debugging
```bash
python -m pytest tests/test_specific_component.py::TestClass::test_method -v -s
```

### Coverage Analysis
```bash
python tests/run_tests.py  # Generates HTML coverage report in htmlcov/
```

## Test Data

### Clean Test Data
All test data must be constraint-free. Use the `clean_test_data` fixture or create similar structures.

### Constraint Test Data
Use `constraint_leakage_data` fixture for testing constraint detection mechanisms.

## Error Handling

Tests should validate proper error handling:
- Constraint detection triggers hard-fail
- Invalid inputs handled gracefully
- System recovery after failures
- No constraint leakage in error messages

## Best Practices

1. **Always validate constraint freedom** in test results
2. **Use fixtures** for common test data and component initialization
3. **Include performance benchmarks** for critical operations
4. **Test error conditions** and edge cases
5. **Document test intent** clearly in docstrings
6. **Keep tests focused** and isolated
7. **Use descriptive naming** for test methods and variables

## Reporting

### Test Reports
Generate HTML test reports:
```bash
python tests/run_tests.py --report test_report.html
```

### Coverage Reports
Coverage reports are automatically generated in `htmlcov/` directory.

## Maintenance

- Keep test dependencies updated
- Review and update performance benchmarks regularly
- Add new tests for new components
- Validate constraint freedom after any system changes

## Support

For test-related issues or questions, refer to the main LWCE documentation or contact the LWCE Core Team.
