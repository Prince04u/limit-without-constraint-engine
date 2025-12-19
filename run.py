#!/usr/bin/env python3
"""
LWCE Run Script
===============

Unified entry point for running the complete LWCE system.
This script provides easy commands to:
- Start the full system
- Run individual components
- Execute tests
- Perform maintenance tasks
- Monitor system health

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

import os
import sys
import argparse
import subprocess
import time
import signal
import threading
from pathlib import Path
from typing import Dict, Any, List, Optional
import webbrowser
import requests


class LWCERunner:
    """LWCE system runner and manager"""

    def __init__(self):
        self.project_root = Path(__file__).parent
        self.processes: Dict[str, subprocess.Popen] = {}
        self.threads: List[threading.Thread] = []

        # Service configurations
        self.services = {
            "backend": {
                "command": [sys.executable, "-m", "backend.main"],
                "cwd": self.project_root,
                "env": self._get_backend_env(),
                "health_check": "http://localhost:8000/health",
                "description": "LWCE Backend API Server"
            },
            "frontend": {
                "command": ["npm", "start"],
                "cwd": self.project_root / "frontend",
                "env": self._get_frontend_env(),
                "health_check": "http://localhost:3000",
                "description": "LWCE Frontend Dashboard"
            },
            "monitoring": {
                "command": ["docker-compose", "up"],
                "cwd": self.project_root,
                "env": os.environ.copy(),
                "health_check": "http://localhost:9090",
                "description": "Monitoring Stack (Prometheus, Grafana, Jaeger)"
            },
            "database": {
                "command": ["docker-compose", "up", "lwce-postgres", "lwce-redis"],
                "cwd": self.project_root,
                "env": os.environ.copy(),
                "health_check": "http://localhost:5432",
                "description": "Database Services (PostgreSQL, Redis)"
            }
        }

    def _get_backend_env(self) -> Dict[str, str]:
        """Get environment for backend service"""
        env = os.environ.copy()
        env.update({
            "PYTHONPATH": str(self.project_root / "backend"),
            "LWCE_ENV": "development",
            "LWCE_DEBUG": "true",
            "LWCE_HOST": "0.0.0.0",
            "LWCE_PORT": "8000",
        })
        return env

    def _get_frontend_env(self) -> Dict[str, str]:
        """Get environment for frontend service"""
        env = os.environ.copy()
        env.update({
            "REACT_APP_API_URL": "http://localhost:8000",
            "REACT_APP_WS_URL": "ws://localhost:8002",
        })
        return env

    def run_command(self, args):
        """Run LWCE commands"""
        if not args.command:
            self.show_help()
            return

        command = args.command[0]

        commands = {
            "all": self.run_all,
            "backend": lambda: self.run_service("backend"),
            "frontend": lambda: self.run_service("frontend"),
            "monitoring": lambda: self.run_service("monitoring"),
            "database": lambda: self.run_service("database"),
            "demo": self.run_demo,
            "test": self.run_tests,
            "health": self.check_health,
            "status": self.show_status,
            "stop": self.stop_all,
            "clean": self.clean_system,
            "setup": self.run_setup,
        }

        if command in commands:
            try:
                commands[command]()
            except KeyboardInterrupt:
                print("\n🛑 Operation interrupted by user")
                self.stop_all()
            except Exception as e:
                print(f"❌ Command failed: {e}")
                sys.exit(1)
        else:
            print(f"❌ Unknown command: {command}")
            self.show_help()

    def run_all(self):
        """Run the complete LWCE system"""
        print("🚀 Starting complete LWCE system...")
        print("=" * 50)

        # Start services in order
        services_to_start = ["database", "monitoring", "backend", "frontend"]

        for service_name in services_to_start:
            print(f"Starting {service_name}...")
            try:
                self.start_service_background(service_name)
                print(f"✅ {service_name} started")
            except Exception as e:
                print(f"❌ Failed to start {service_name}: {e}")
                continue

        print("\n🎉 LWCE system started!")
        print("\n🌐 Service URLs:")
        print("  Frontend Dashboard: http://localhost:3000")
        print("  Backend API: http://localhost:8000")
        print("  API Documentation: http://localhost:8000/docs")
        print("  Health Check: http://localhost:8000/health")
        print("  Prometheus: http://localhost:9090")
        print("  Grafana: http://localhost:3000 (admin/admin)")
        print("  Jaeger: http://localhost:16686")
        print("  Kibana: http://localhost:5601")
        print("\n📊 Real-time Metrics: http://localhost:8001/metrics")
        print("🔍 WebSocket Streaming: ws://localhost:8002/limits")
        print("\n💡 Press Ctrl+C to stop all services")

        # Open browser
        try:
            webbrowser.open("http://localhost:3000")
        except:
            pass  # Browser open may fail in some environments

        # Wait for interrupt
        try:
            while True:
                time.sleep(1)
                # Check if services are still running
                self._check_service_health()
        except KeyboardInterrupt:
            pass

        print("\n🛑 Stopping LWCE system...")
        self.stop_all()

    def start_service_background(self, service_name: str):
        """Start a service in the background"""
        if service_name not in self.services:
            raise ValueError(f"Unknown service: {service_name}")

        service_config = self.services[service_name]

        # Check if service is already running
        if service_name in self.processes:
            print(f"⚠️  {service_name} is already running")
            return

        print(f"🔄 Starting {service_name}...")

        # Start the process
        process = subprocess.Popen(
            service_config["command"],
            cwd=service_config.get("cwd", self.project_root),
            env=service_config.get("env", os.environ.copy()),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            preexec_fn=os.setsid if os.name != 'nt' else None
        )

        self.processes[service_name] = process

        # Wait for service to be ready
        self._wait_for_service(service_config.get("health_check"))

    def run_service(self, service_name: str):
        """Run a specific service"""
        if service_name not in self.services:
            raise ValueError(f"Unknown service: {service_name}")

        service_config = self.services[service_name]
        print(f"🚀 Starting {service_config['description']}")
        print("=" * 50)

        try:
            subprocess.run(
                service_config["command"],
                cwd=service_config.get("cwd", self.project_root),
                env=service_config.get("env", os.environ.copy()),
                check=True
            )
        except subprocess.CalledProcessError as e:
            print(f"❌ Service failed with exit code {e.returncode}")
            sys.exit(1)

    def run_demo(self):
        """Run the LWCE demonstration"""
        print("🎬 Running LWCE demonstration...")
        print("=" * 50)

        demo_script = self.project_root / "simple_demo.py"
        if not demo_script.exists():
            print("❌ Demo script not found")
            sys.exit(1)

        subprocess.run([sys.executable, str(demo_script)], check=True)

    def run_tests(self):
        """Run LWCE test suite"""
        print("🧪 Running LWCE test suite...")
        print("=" * 50)

        # Run pytest
        result = subprocess.run([
            sys.executable, "-m", "pytest",
            "tests/",
            "-v",
            "--tb=short",
            "--cov=backend",
            "--cov-report=html",
            "--cov-report=term"
        ], cwd=self.project_root)

        if result.returncode == 0:
            print("✅ All tests passed!")
        else:
            print(f"❌ Tests failed with exit code {result.returncode}")
            sys.exit(result.returncode)

    def check_health(self):
        """Check system health"""
        print("🏥 LWCE System Health Check")
        print("=" * 50)

        health_checks = {
            "Backend API": "http://localhost:8000/health",
            "Frontend": "http://localhost:3000",
            "Prometheus": "http://localhost:9090",
            "Grafana": "http://localhost:3000",
            "Jaeger": "http://localhost:16686",
        }

        all_healthy = True

        for service_name, url in health_checks.items():
            try:
                if url.startswith("http"):
                    response = requests.get(url, timeout=5)
                    if response.status_code == 200:
                        print(f"✅ {service_name}: Healthy")
                    else:
                        print(f"❌ {service_name}: HTTP {response.status_code}")
                        all_healthy = False
                else:
                    # For services without HTTP health checks, just check if process is running
                    print(f"⚠️  {service_name}: Status unknown (no health check)")
            except Exception as e:
                print(f"❌ {service_name}: Unhealthy ({str(e)})")
                all_healthy = False

        print()
        if all_healthy:
            print("🎉 All services are healthy!")
        else:
            print("⚠️  Some services are unhealthy. Check the output above.")
            sys.exit(1)

    def show_status(self):
        """Show system status"""
        print("📊 LWCE System Status")
        print("=" * 50)

        # Show running processes
        print("Running Processes:")
        if self.processes:
            for name, process in self.processes.items():
                status = "Running" if process.poll() is None else f"Exited ({process.returncode})"
                print(f"  {name}: {status} (PID: {process.pid})")
        else:
            print("  No processes currently managed by this runner")

        print()

        # Show Docker containers
        try:
            result = subprocess.run(
                ["docker-compose", "ps"],
                cwd=self.project_root,
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                print("Docker Services:")
                print(result.stdout)
            else:
                print("Docker Services: Unable to check")
        except FileNotFoundError:
            print("Docker Services: Docker not available")

    def stop_all(self):
        """Stop all running services"""
        print("🛑 Stopping all LWCE services...")

        # Stop managed processes
        for name, process in self.processes.items():
            try:
                if process.poll() is None:
                    print(f"Stopping {name}...")
                    if os.name == 'nt':
                        process.terminate()
                    else:
                        os.killpg(os.getpgid(process.pid), signal.SIGTERM)
                    process.wait(timeout=10)
                    print(f"✅ {name} stopped")
            except Exception as e:
                print(f"❌ Error stopping {name}: {e}")
                try:
                    process.kill()
                except:
                    pass

        self.processes.clear()

        # Stop Docker services
        try:
            print("Stopping Docker services...")
            subprocess.run(
                ["docker-compose", "down"],
                cwd=self.project_root,
                check=True
            )
            print("✅ Docker services stopped")
        except Exception as e:
            print(f"❌ Error stopping Docker services: {e}")

        print("🛑 All services stopped")

    def clean_system(self):
        """Clean the system (remove containers, volumes, etc.)"""
        print("🧹 Cleaning LWCE system...")
        print("⚠️  This will remove all containers, volumes, and cached data!")

        if input("Are you sure? (y/N): ").lower() != 'y':
            print("Cancelled.")
            return

        try:
            # Stop and remove containers
            subprocess.run([
                "docker-compose", "down", "-v", "--remove-orphans"
            ], cwd=self.project_root, check=True)

            # Remove Docker images
            subprocess.run([
                "docker", "image", "rm", "lwce-backend", "lwce-frontend"
            ], cwd=self.project_root)

            # Clean Python cache
            subprocess.run([
                sys.executable, "-m", "pyclean", "."
            ], cwd=self.project_root)

            # Remove logs and temp files
            for path in ["logs", "temp", "__pycache__", "*.pyc"]:
                subprocess.run(["rm", "-rf", path], cwd=self.project_root)

            print("✅ System cleaned successfully")

        except Exception as e:
            print(f"❌ Clean failed: {e}")

    def run_setup(self):
        """Run the setup script"""
        print("🔧 Running LWCE setup...")
        setup_script = self.project_root / "setup.py"
        if not setup_script.exists():
            print("❌ Setup script not found")
            sys.exit(1)

        subprocess.run([sys.executable, str(setup_script), "--all"], check=True)

    def _wait_for_service(self, health_url: Optional[str], timeout: int = 60):
        """Wait for a service to become healthy"""
        if not health_url:
            time.sleep(2)  # Basic wait
            return

        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                if health_url.startswith("http"):
                    response = requests.get(health_url, timeout=2)
                    if response.status_code == 200:
                        return
                else:
                    # For TCP services, just wait
                    time.sleep(1)
                    return
            except:
                pass
            time.sleep(1)

        print(f"⚠️  Service at {health_url} did not become healthy within {timeout}s")

    def _check_service_health(self):
        """Check health of running services"""
        unhealthy_services = []

        for name, process in self.processes.items():
            if process.poll() is not None:
                unhealthy_services.append(name)

        if unhealthy_services:
            print(f"⚠️  Services stopped unexpectedly: {', '.join(unhealthy_services)}")
            for name in unhealthy_services:
                del self.processes[name]

    def show_help(self):
        """Show help information"""
        print("LWCE Runner - Complete System Management")
        print("=" * 50)
        print()
        print("Run the complete LWCE system with a single command.")
        print()
        print("Usage:")
        print("  python run.py <command>")
        print()
        print("Commands:")
        print("  all        - Start complete LWCE system")
        print("  backend    - Start backend API server only")
        print("  frontend   - Start frontend dashboard only")
        print("  monitoring - Start monitoring stack only")
        print("  database   - Start database services only")
        print("  demo       - Run LWCE demonstration")
        print("  test       - Run test suite")
        print("  health     - Check system health")
        print("  status     - Show system status")
        print("  stop       - Stop all services")
        print("  clean      - Clean system (removes containers/volumes)")
        print("  setup      - Run initial setup")
        print()
        print("Examples:")
        print("  python run.py all      # Start everything")
        print("  python run.py backend  # Start just backend")
        print("  python run.py test     # Run tests")
        print("  python run.py health   # Check health")
        print()
        print("For more information, see the README.md file.")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="LWCE System Runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
LWCE (Limit-Without-Constraint Engine) - 10× ULTRA SCALE

Core Principle: Limits act as structural pressure, not prohibition.
Nothing is ever blocked. Termination occurs only via limit saturation.

Quick Start:
  python run.py setup  # Initial setup
  python run.py all    # Start complete system
        """
    )
    parser.add_argument("command", nargs="*", help="Command to run")

    args = parser.parse_args()

    try:
        runner = LWCERunner()
        runner.run_command(args)
    except KeyboardInterrupt:
        print("\n🛑 Interrupted by user")
        runner.stop_all()
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
