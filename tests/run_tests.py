#!/usr/bin/env python3
"""
LWCE Test Runner
================

Comprehensive test runner for the Limit-Without-Constraint Engine.

Features:
- Automated test discovery and execution
- Performance benchmarking
- Coverage reporting
- Constraint freedom validation
- Integration testing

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
"""

import sys
import os
import subprocess
import argparse
import time
from pathlib import Path
from typing import Dict, List, Optional


class LWCETestRunner:
    """LWCE Test Runner"""

    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.tests_dir = self.project_root / "tests"
        self.results = {}

    def run_all_tests(self, verbose: bool = False, coverage: bool = True) -> Dict:
        """Run all LWCE tests"""
        print("🚀 LWCE Test Runner - 10× ULTRA SCALE")
        print("=" * 50)

        # Change to project root
        os.chdir(self.project_root)

        # Build pytest command
        cmd = ["python", "-m", "pytest"]

        if verbose:
            cmd.append("-v")
        else:
            cmd.append("-q")

        if coverage:
            cmd.extend([
                "--cov=backend",
                "--cov=frontend/src",
                "--cov-report=term-missing",
                "--cov-report=html:htmlcov",
                "--cov-fail-under=80"
            ])

        cmd.extend([
            "tests/",
            "--tb=short",
            "--strict-markers"
        ])

        # Run tests
        print("Executing test suite...")
        start_time = time.time()

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

            end_time = time.time()
            execution_time = end_time - start_time

            # Store results
            self.results = {
                "return_code": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "execution_time": execution_time,
                "success": result.returncode == 0
            }

            # Print results
            self._print_results()

            return self.results

        except subprocess.TimeoutExpired:
            print("❌ Tests timed out after 300 seconds")
            return {"success": False, "error": "timeout"}

        except Exception as e:
            print(f"❌ Test execution failed: {e}")
            return {"success": False, "error": str(e)}

    def run_specific_tests(self, test_pattern: str, verbose: bool = False) -> Dict:
        """Run specific tests by pattern"""
        os.chdir(self.project_root)

        cmd = ["python", "-m", "pytest", "-k", test_pattern]

        if verbose:
            cmd.append("-v")

        cmd.extend(["--tb=short", "tests/"])

        print(f"Running tests matching: {test_pattern}")

        result = subprocess.run(cmd, capture_output=True, text=True)

        return {
            "return_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "success": result.returncode == 0
        }

    def run_performance_tests(self) -> Dict:
        """Run performance-focused tests"""
        return self.run_specific_tests("performance", verbose=True)

    def run_integration_tests(self) -> Dict:
        """Run integration tests"""
        return self.run_specific_tests("integration", verbose=True)

    def run_constraint_free_tests(self) -> Dict:
        """Run constraint freedom validation tests"""
        return self.run_specific_tests("constraint_free", verbose=True)

    def validate_constraint_freedom(self) -> bool:
        """Validate system-wide constraint freedom"""
        print("🔍 Validating LWCE Constraint Freedom...")

        # Run constraint freedom tests
        result = self.run_specific_tests("constraint_free")

        if result["success"]:
            print("✅ All constraint freedom tests passed")
            return True
        else:
            print("❌ Constraint freedom validation failed")
            print(result["stderr"])
            return False

    def _print_results(self):
        """Print test results"""
        if not self.results:
            print("No test results available")
            return

        print("\n" + "=" * 50)
        print("TEST RESULTS SUMMARY")
        print("=" * 50)

        if self.results["success"]:
            print("✅ ALL TESTS PASSED")
        else:
            print("❌ SOME TESTS FAILED")

        print(".2f")
        print(f"Return Code: {self.results['return_code']}")

        if self.results.get("stdout"):
            print("\nSTDOUT:")
            print(self.results["stdout"])

        if self.results.get("stderr"):
            print("\nSTDERR:")
            print(self.results["stderr"])

    def generate_test_report(self, output_file: str = "test_report.html"):
        """Generate detailed test report"""
        report_path = self.tests_dir / output_file

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>LWCE Test Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .success {{ color: green; }}
                .failure {{ color: red; }}
                .header {{ background-color: #f0f0f0; padding: 10px; }}
                pre {{ background-color: #f8f8f8; padding: 10px; overflow-x: auto; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>LWCE Test Report - 10× ULTRA SCALE</h1>
                <p>Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>

            <h2>Test Results</h2>
            <p class="{'success' if self.results.get('success') else 'failure'}">
                Status: {'PASSED' if self.results.get('success') else 'FAILED'}
            </p>

            <p>Execution Time: {self.results.get('execution_time', 0):.2f} seconds</p>
            <p>Return Code: {self.results.get('return_code', 'N/A')}</p>

            <h3>Standard Output</h3>
            <pre>{self.results.get('stdout', 'No output')}</pre>

            <h3>Standard Error</h3>
            <pre>{self.results.get('stderr', 'No errors')}</pre>
        </body>
        </html>
        """

        with open(report_path, 'w') as f:
            f.write(html_content)

        print(f"📄 Test report generated: {report_path}")


def main():
    """Main test runner entry point"""
    parser = argparse.ArgumentParser(description="LWCE Test Runner")
    parser.add_argument("--project-root", default=".",
                       help="Path to LWCE project root")
    parser.add_argument("--verbose", "-v", action="store_true",
                       help="Verbose test output")
    parser.add_argument("--no-coverage", action="store_true",
                       help="Skip coverage reporting")
    parser.add_argument("--pattern", "-k",
                       help="Run tests matching pattern")
    parser.add_argument("--performance", action="store_true",
                       help="Run performance tests only")
    parser.add_argument("--integration", action="store_true",
                       help="Run integration tests only")
    parser.add_argument("--constraint-free", action="store_true",
                       help="Run constraint freedom tests only")
    parser.add_argument("--validate-freedom", action="store_true",
                       help="Validate system constraint freedom")
    parser.add_argument("--report", type=str,
                       help="Generate HTML test report")

    args = parser.parse_args()

    # Initialize test runner
    runner = LWCETestRunner(args.project_root)

    try:
        if args.validate_freedom:
            # Constraint freedom validation only
            success = runner.validate_constraint_freedom()
            sys.exit(0 if success else 1)

        elif args.performance:
            # Performance tests
            result = runner.run_performance_tests()
            sys.exit(0 if result["success"] else 1)

        elif args.integration:
            # Integration tests
            result = runner.run_integration_tests()
            sys.exit(0 if result["success"] else 1)

        elif args.constraint_free:
            # Constraint freedom tests
            result = runner.run_constraint_free_tests()
            sys.exit(0 if result["success"] else 1)

        elif args.pattern:
            # Specific test pattern
            result = runner.run_specific_tests(args.pattern, args.verbose)
            sys.exit(0 if result["success"] else 1)

        else:
            # Run all tests
            result = runner.run_all_tests(
                verbose=args.verbose,
                coverage=not args.no_coverage
            )

            # Generate report if requested
            if args.report:
                runner.generate_test_report(args.report)

            sys.exit(0 if result["success"] else 1)

    except KeyboardInterrupt:
        print("\n🛑 Test execution interrupted by user")
        sys.exit(130)

    except Exception as e:
        print(f"❌ Test runner error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
