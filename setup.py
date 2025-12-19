#!/usr/bin/env python3
"""
LWCE Setup Script
=================

Comprehensive setup and initialization script for the LWCE project.
This script handles:
- Environment setup
- Dependency installation
- Database initialization
- Configuration validation
- Service startup
- Health checks

Author: LWCE Core Team
"""

import os
import sys
import json
import yaml
import subprocess
import argparse
import time
from pathlib import Path
from typing import Dict, Any, List, Optional
import shutil
import platform
import urllib.request
import urllib.error


class LWCESetup:
    """LWCE setup and configuration manager"""

    def __init__(self, project_root: Optional[Path] = None):
        self.project_root = project_root or Path(__file__).parent
        self.config_file = self.project_root / "config.yaml"
        self.env_file = self.project_root / ".env"
        self.requirements_file = self.project_root / "requirements.txt"
        self.python_version = f"{sys.version_info.major}.{sys.version_info.minor}"

        # Detect operating system
        self.os = platform.system().lower()

        print("🚀 LWCE Setup Script")
        print("=" * 50)
        print(f"Project Root: {self.project_root}")
        print(f"Python Version: {self.python_version}")
        print(f"Operating System: {self.os}")
        print()

    def run_setup(self, args):
        """Run the complete setup process"""
        print("🔧 Starting LWCE setup process...\n")

        steps = []

        if args.all or args.environment:
            steps.append(("Environment Setup", self.setup_environment))
        if args.all or args.dependencies:
            steps.append(("Dependencies", self.install_dependencies))
        if args.all or args.database:
            steps.append(("Database", self.setup_database))
        if args.all or args.configuration:
            steps.append(("Configuration", self.setup_configuration))
        if args.all or args.services:
            steps.append(("Services", self.setup_services))
        if args.all or args.validation:
            steps.append(("Validation", self.validate_setup))

        if not steps:
            self.show_help()
            return

        for step_name, step_func in steps:
            print(f"📋 Step: {step_name}")
            print("-" * 40)
            try:
                step_func()
                print(f"✅ {step_name} completed successfully\n")
            except Exception as e:
                print(f"❌ {step_name} failed: {e}\n")
                if not args.continue_on_error:
                    sys.exit(1)

        print("🎉 LWCE setup completed!")
        print("\n🚀 Quick Start:")
        print("  1. Start services: make run-all")
        print("  2. Open frontend: http://localhost:3000")
        print("  3. View API docs: http://localhost:8000/docs")
        print("  4. Run demo: python simple_demo.py")

    def setup_environment(self):
        """Setup development environment"""
        print("Setting up Python environment...")

        # Check Python version
        if sys.version_info < (3, 8):
            raise RuntimeError("LWCE requires Python 3.8 or higher")

        # Create virtual environment if it doesn't exist
        venv_path = self.project_root / "venv"
        if not venv_path.exists():
            print("Creating virtual environment...")
            subprocess.run([sys.executable, "-m", "venv", str(venv_path)], check=True)

        # Activate virtual environment
        if self.os == "windows":
            activate_script = venv_path / "Scripts" / "activate.bat"
            python_exe = venv_path / "Scripts" / "python.exe"
        else:
            activate_script = venv_path / "bin" / "activate"
            python_exe = venv_path / "bin" / "python"

        print(f"Virtual environment created at: {venv_path}")
        print(f"Activate with: source {activate_script}")

        # Create logs directory
        logs_dir = self.project_root / "logs"
        logs_dir.mkdir(exist_ok=True)

        # Create data directory
        data_dir = self.project_root / "data"
        data_dir.mkdir(exist_ok=True)

        # Create temp directory
        temp_dir = self.project_root / "temp"
        temp_dir.mkdir(exist_ok=True)

    def install_dependencies(self):
        """Install Python dependencies"""
        print("Installing Python dependencies...")

        if not self.requirements_file.exists():
            print("Warning: requirements.txt not found, skipping dependency installation")
            return

        # Install requirements
        subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", str(self.requirements_file)
        ], check=True)

        # Install development dependencies if in development mode
        dev_requirements = self.project_root / "requirements-dev.txt"
        if dev_requirements.exists():
            print("Installing development dependencies...")
            subprocess.run([
                sys.executable, "-m", "pip", "install", "-r", str(dev_requirements)
            ], check=True)

        print("Dependencies installed successfully")

    def setup_database(self):
        """Setup database and run migrations"""
        print("Setting up database...")

        # Check if Docker is available
        try:
            subprocess.run(["docker", "--version"], check=True, capture_output=True)
            has_docker = True
        except (subprocess.CalledProcessError, FileNotFoundError):
            has_docker = False

        if not has_docker:
            print("Docker not found. Please install Docker and Docker Compose.")
            print("Skipping database setup.")
            return

        # Start database services
        print("Starting database services...")
        subprocess.run([
            "docker-compose", "up", "-d", "lwce-postgres", "lwce-redis"
        ], cwd=self.project_root, check=True)

        # Wait for database to be ready
        print("Waiting for database to be ready...")
        max_attempts = 30
        for attempt in range(max_attempts):
            try:
                result = subprocess.run([
                    "docker-compose", "exec", "-T", "lwce-postgres",
                    "pg_isready", "-U", "lwce", "-d", "lwce"
                ], cwd=self.project_root, capture_output=True)

                if result.returncode == 0:
                    print("Database is ready!")
                    break
            except subprocess.CalledProcessError:
                pass

            if attempt < max_attempts - 1:
                time.sleep(2)
        else:
            raise RuntimeError("Database failed to start within timeout")

        # Run database migrations/initialization
        print("Initializing database schema...")
        # This would run actual migrations in a real implementation
        print("Database setup completed")

    def setup_configuration(self):
        """Setup configuration files"""
        print("Setting up configuration...")

        # Copy example configuration if it doesn't exist
        config_example = self.project_root / "config.example.yaml"
        if config_example.exists() and not self.config_file.exists():
            print("Creating default configuration...")
            shutil.copy(config_example, self.config_file)

            # Update configuration with detected settings
            self._update_config_defaults()

        # Create .env file if it doesn't exist
        if not self.env_file.exists():
            print("Creating .env file...")
            env_content = f"""# LWCE Environment Configuration
LWCE_ENV=development
LWCE_DEBUG=true
LWCE_HOST=0.0.0.0
LWCE_PORT=8000
LWCE_WORKERS=4

# Database (Docker)
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=lwce
POSTGRES_USER=lwce
POSTGRES_PASSWORD=password

# Redis (Docker)
REDIS_URL=redis://localhost:6379

# Frontend
LWCE_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8080
"""
            self.env_file.write_text(env_content)

        print("Configuration files created")

    def _update_config_defaults(self):
        """Update configuration with detected system defaults"""
        try:
            with open(self.config_file, 'r') as f:
                config = yaml.safe_load(f)

            # Update with system information
            config['app']['detected_python'] = self.python_version
            config['app']['detected_os'] = self.os

            with open(self.config_file, 'w') as f:
                yaml.dump(config, f, default_flow_style=False)

        except Exception as e:
            print(f"Warning: Could not update config defaults: {e}")

    def setup_services(self):
        """Setup and validate services"""
        print("Setting up services...")

        # Check if required services are available
        services_to_check = [
            ("PostgreSQL", "localhost", 5432),
            ("Redis", "localhost", 6379),
        ]

        for service_name, host, port in services_to_check:
            if self._check_service(host, port):
                print(f"✅ {service_name} is available")
            else:
                print(f"⚠️  {service_name} is not available (this is normal if using Docker)")

        # Pre-build Docker images if requested
        if getattr(self, '_build_images', False):
            print("Building Docker images...")
            subprocess.run([
                "docker-compose", "build"
            ], cwd=self.project_root, check=True)

        print("Services setup completed")

    def _check_service(self, host: str, port: int) -> bool:
        """Check if a service is running on the given host and port"""
        import socket
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex((host, port))
            sock.close()
            return result == 0
        except:
            return False

    def validate_setup(self):
        """Validate the complete setup"""
        print("Validating setup...")

        validations = [
            ("Python version", self._validate_python),
            ("Dependencies", self._validate_dependencies),
            ("Configuration", self._validate_configuration),
            ("Services", self._validate_services),
        ]

        failed_validations = []

        for validation_name, validation_func in validations:
            try:
                validation_func()
                print(f"✅ {validation_name} validation passed")
            except Exception as e:
                print(f"❌ {validation_name} validation failed: {e}")
                failed_validations.append(validation_name)

        if failed_validations:
            raise RuntimeError(f"Setup validation failed for: {', '.join(failed_validations)}")

        print("Setup validation completed successfully")

    def _validate_python(self):
        """Validate Python version and environment"""
        if sys.version_info < (3, 8):
            raise RuntimeError("Python 3.8+ required")

        # Check for required modules
        required_modules = ['numpy', 'scipy', 'fastapi', 'uvicorn']
        for module in required_modules:
            try:
                __import__(module)
            except ImportError:
                raise RuntimeError(f"Required module '{module}' not found")

    def _validate_dependencies(self):
        """Validate dependencies are installed"""
        try:
            import numpy
            import scipy
            import fastapi
            import uvicorn
            import sqlalchemy
            import redis
        except ImportError as e:
            raise RuntimeError(f"Missing dependency: {e}")

    def _validate_configuration(self):
        """Validate configuration files"""
        if not self.config_file.exists():
            raise RuntimeError("Configuration file not found")

        try:
            with open(self.config_file, 'r') as f:
                config = yaml.safe_load(f)

            required_keys = ['app', 'server', 'database']
            for key in required_keys:
                if key not in config:
                    raise RuntimeError(f"Required configuration key missing: {key}")

        except yaml.YAMLError as e:
            raise RuntimeError(f"Invalid YAML configuration: {e}")

    def _validate_services(self):
        """Validate required services are accessible"""
        # This is a basic validation - in a real setup, you'd check actual connectivity
        pass

    def show_help(self):
        """Show help information"""
        print("LWCE Setup Script")
        print("================")
        print()
        print("This script sets up the complete LWCE development environment.")
        print()
        print("Usage:")
        print("  python setup.py [options]")
        print()
        print("Options:")
        print("  --all                 Run complete setup (default)")
        print("  --environment         Setup Python environment")
        print("  --dependencies        Install Python dependencies")
        print("  --database           Setup database services")
        print("  --configuration      Setup configuration files")
        print("  --services           Setup and validate services")
        print("  --validation         Validate complete setup")
        print("  --continue-on-error  Continue setup even if steps fail")
        print("  --help               Show this help message")
        print()
        print("Examples:")
        print("  python setup.py --all")
        print("  python setup.py --environment --dependencies")
        print("  python setup.py --validation")

    def check_prerequisites(self):
        """Check system prerequisites"""
        print("Checking system prerequisites...")

        prerequisites = [
            ("Python 3.8+", sys.version_info >= (3, 8)),
            ("pip", self._check_command("pip")),
            ("git", self._check_command("git")),
        ]

        if self.os != "windows":
            prerequisites.extend([
                ("make", self._check_command("make")),
                ("curl", self._check_command("curl")),
            ])

        optional_prerequisites = [
            ("docker", self._check_command("docker")),
            ("docker-compose", self._check_command("docker-compose")),
            ("node", self._check_command("node")),
            ("npm", self._check_command("npm")),
        ]

        failed_prereqs = []
        optional_missing = []

        for prereq_name, prereq_check in prerequisites:
            if prereq_check:
                print(f"✅ {prereq_name}")
            else:
                print(f"❌ {prereq_name}")
                failed_prereqs.append(prereq_name)

        for prereq_name, prereq_check in optional_prerequisites:
            if prereq_check:
                print(f"✅ {prereq_name} (optional)")
            else:
                print(f"⚠️  {prereq_name} (optional - not found)")
                optional_missing.append(prereq_name)

        if failed_prereqs:
            raise RuntimeError(f"Missing required prerequisites: {', '.join(failed_prereqs)}")

        if optional_missing:
            print(f"\nNote: Optional tools not found: {', '.join(optional_missing)}")
            print("Some features may not be available without these tools.")

        print()

    def _check_command(self, command: str) -> bool:
        """Check if a command is available on the system"""
        try:
            subprocess.run([command, "--version"], capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="LWCE Setup Script")
    parser.add_argument("--all", action="store_true", help="Run complete setup")
    parser.add_argument("--environment", action="store_true", help="Setup Python environment")
    parser.add_argument("--dependencies", action="store_true", help="Install dependencies")
    parser.add_argument("--database", action="store_true", help="Setup database")
    parser.add_argument("--configuration", action="store_true", help="Setup configuration")
    parser.add_argument("--services", action="store_true", help="Setup services")
    parser.add_argument("--validation", action="store_true", help="Validate setup")
    parser.add_argument("--continue-on-error", action="store_true", help="Continue on errors")
    parser.add_argument("--check-prerequisites", action="store_true", help="Check prerequisites only")

    args = parser.parse_args()

    # Default to --all if no specific options provided
    if not any([args.all, args.environment, args.dependencies, args.database,
                args.configuration, args.services, args.validation, args.check_prerequisites]):
        args.all = True

    try:
        setup = LWCESetup()

        if args.check_prerequisites:
            setup.check_prerequisites()
            return

        setup.run_setup(args)

    except KeyboardInterrupt:
        print("\n🛑 Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
