#!/usr/bin/env python3
"""
LWCE Demonstration Script
=========================

Interactive demonstration of the Limit-Without-Constraint Engine (LWCE).

Shows:
- Core limit processing
- LWL DSL compilation
- Constraint freedom validation
- Real-time limit application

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
import time
import json
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from core.limitkernel_engine import LimitKernelEngine as LimitKernel
from core.constraintvoid_engine import ConstraintVoidEngine
from dsl.lwl.src.lwl_compiler import compile_lwl_source
from dsl.lwl.src.lwl_parser import parse_lwl_source

def print_header():
    """Print LWCE header"""
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║              LIMIT-WITHOUT-CONSTRAINT ENGINE                 ║
    ║                     10× ULTRA SCALE                           ║
    ╚══════════════════════════════════════════════════════════════╝

    "Limits act as structural pressure, not prohibition.
     Nothing is ever blocked. Termination occurs only via limit saturation."

    """)

def demonstrate_limit_kernel():
    """Demonstrate the core limit kernel functionality"""
    print("🔬 LIMIT KERNEL ENGINE DEMONSTRATION")
    print("=" * 50)

    # Initialize limit kernel
    kernel = LimitKernel({
        "field_dimensions": (20, 20),
        "max_saturation": 0.95
    })

    print("✓ Limit Kernel initialized")
    print(f"  Field dimensions: {kernel.pressure_field.shape}")
    print(".2f")

    # Register some limits
    limits = [
        ("SoftLimit", {"INTENSITY": "MEDIUM", "CURVATURE": "NORMAL"}),
        ("HardLimit", {"INTENSITY": "HIGH", "CURVATURE": "WIDE"}),
        ("NarrowLimit", {"INTENSITY": "LOW", "CURVATURE": "NARROW"})
    ]

    for name, properties in limits:
        kernel.register_limit(name, properties)
        print(f"✓ Registered limit: {name}")

    print(f"\nRegistered limits: {list(kernel.limit_registry.keys())}")

    # Apply limits to system states
    test_states = [
        {"data_volume": 1000, "active_processes": 50},
        {"data_volume": 5000, "active_processes": 200},
        {"data_volume": 10000, "active_processes": 500}
    ]

    print("\n🧪 APPLYING LIMITS TO SYSTEM STATES")
    print("-" * 40)

    for i, state in enumerate(test_states, 1):
        result = kernel.apply_limits_to_state(state)
        print(f"\nTest State {i}: {state}")
        print(".2f")
        print(f"Structural Pressure Points: {len(result['structural_pressure'])}")
        print(f"Saturation Level: {kernel.saturation_level:.3f}")

        if kernel.saturation_level > 0.8:
            print("⚠️  High saturation detected!")

    print("\n✅ Limit kernel demonstration complete\n")

def demonstrate_lwl_dsl():
    """Demonstrate LWL DSL compilation"""
    print("💻 LWL DSL COMPILATION DEMONSTRATION")
    print("=" * 50)

    # Sample LWL programs
    lwl_programs = [
        """
        LIMIT SimpleLimit {
            INTENSITY: HIGH
            CURVATURE: WIDE
            VALUE: 42.5
        }
        """,
        """
        SOFTLIMIT ComplexLimit {
            INTENSITY: MEDIUM
            CURVATURE: NORMAL
            CONFIG: {
                MODE: "adaptive"
                THRESHOLD: 0.8
                FLAGS: [true, false, true]
            }
        }
        """
    ]

    for i, lwl_source in enumerate(lwl_programs, 1):
        print(f"\n📝 LWL Program {i}:")
        print(lwl_source.strip())

        try:
            # Parse LWL
            ast, parse_errors = parse_lwl_source(lwl_source)
            if parse_errors:
                print(f"❌ Parse errors: {parse_errors}")
                continue

            # Compile LWL
            result = compile_lwl_source(lwl_source)

            if result.compilation_errors:
                print(f"❌ Compilation errors: {result.compilation_errors}")
                continue

            print("✅ Compilation successful!")
            print(f"Compiled limits: {len(result.compiled_limits)}")

            for limit in result.compiled_limits:
                print(f"  - {limit.name}: {limit.limit_type}")
                print(f"    Properties: {limit.properties}")

        except Exception as e:
            print(f"❌ Error: {e}")

    print("\n✅ LWL DSL demonstration complete\n")

def demonstrate_constraint_freedom():
    """Demonstrate constraint freedom validation"""
    print("🛡️ CONSTRAINT FREEDOM VALIDATION")
    print("=" * 50)

    void_engine = ConstraintVoidEngine({})

    # Test clean data
    clean_data = {
        "limit_name": "FreedomTest",
        "intensity": 0.8,
        "curvature": 1.2,
        "properties": {
            "structural_pressure": "high",
            "flow_influence": "wide"
        }
    }

    print("Testing clean (constraint-free) data:")
    print(json.dumps(clean_data, indent=2))

    try:
        void_engine.scan_for_constraints(clean_data)
        signature = void_engine.generate_void_signature(clean_data)
        print(f"✅ Clean data passed validation")
        print(f"   Void signature: {signature[:32]}...")
    except ValueError as e:
        print(f"❌ Unexpected error: {e}")

    # Test constraint data (should fail)
    constraint_data = {
        "limit_name": "ForbiddenTest",
        "blocking_rule": "no_access",
        "denial_logic": "reject_all"
    }

    print("\nTesting constraint-laden data:")
    print(json.dumps(constraint_data, indent=2))

    try:
        void_engine.scan_for_constraints(constraint_data)
        print("❌ Constraint data incorrectly passed validation!")
    except ValueError as e:
        print(f"✅ Constraint data correctly rejected: {e}")

    print("\n✅ Constraint freedom demonstration complete\n")

def demonstrate_real_time_simulation():
    """Demonstrate real-time limit simulation"""
    print("⚡ REAL-TIME LIMIT SIMULATION")
    print("=" * 50)

    kernel = LimitKernel({"field_dimensions": (10, 10)})

    # Register a dynamic limit
    kernel.register_limit("DynamicLimit", {
        "INTENSITY": "HIGH",
        "CURVATURE": "WIDE"
    })

    print("Starting real-time simulation...")
    print("Press Ctrl+C to stop\n")

    try:
        for step in range(20):
            # Simulate varying system load
            system_load = {
                "data_volume": 1000 + (step * 200),
                "active_processes": 50 + (step * 10),
                "network_connections": 100 + (step * 5)
            }

            result = kernel.apply_limits_to_state(system_load)

            # Display real-time metrics
            saturation = kernel.saturation_level
            pressure_points = len(result['structural_pressure'])

            status = "🟢 LOW" if saturation < 0.3 else "🟡 MEDIUM" if saturation < 0.7 else "🔴 HIGH"

            print(f"Step {step+1:2d}: Load={system_load['data_volume']:5d} | "
                  f"Saturation={saturation:.3f} | Pressure={pressure_points:2d} | Status={status}")

            time.sleep(0.1)  # Simulate real-time processing

            if saturation >= kernel.max_saturation:
                print(f"\n🎯 SATURATION REACHED at step {step+1}!")
                break

    except KeyboardInterrupt:
        print("\n🛑 Simulation stopped by user")

    print("\n✅ Real-time simulation complete\n")

def demonstrate_integration():
    """Demonstrate full LWCE integration"""
    print("🔗 FULL LWCE INTEGRATION DEMONSTRATION")
    print("=" * 50)

    print("Creating complete LWCE workflow...")

    # 1. Define limit using LWL
    lwl_limit = """
    LIMIT IntegrationLimit {
        INTENSITY: HIGH
        CURVATURE: WIDE
        DOMAIN: SOFT
        VALUE: 100.0
    }
    """

    print("1. LWL DSL Definition:")
    print(lwl_limit.strip())

    # 2. Compile LWL
    compilation = compile_lwl_source(lwl_limit)
    if compilation.compilation_errors:
        print(f"❌ LWL compilation failed: {compilation.compilation_errors}")
        return

    print("✅ LWL compiled successfully")

    # 3. Load into limit kernel
    kernel = LimitKernel({"field_dimensions": (15, 15)})
    limit = compilation.compiled_limits[0]
    kernel.register_limit(limit.name, limit.properties)

    print(f"✅ Limit loaded: {limit.name}")

    # 4. Validate constraint freedom
    void_engine = ConstraintVoidEngine({})
    try:
        void_engine.scan_for_constraints(limit.properties)
        print("✅ Constraint freedom validated")
    except ValueError as e:
        print(f"❌ Constraint validation failed: {e}")
        return

    # 5. Apply limit in simulation
    print("\n5. Running integration simulation:")
    for i in range(10):
        system_state = {
            "data_volume": 2000 + (i * 300),
            "active_processes": 100 + (i * 15)
        }

        result = kernel.apply_limits_to_state(system_state)
        saturation = kernel.saturation_level

        print(f"   Step {i+1}: Volume={system_state['data_volume']} | "
              f"Saturation={saturation:.3f}")

        if saturation > 0.9:
            print("   🎯 Integration limit reached!")
            break

    print("\n✅ Full LWCE integration demonstration complete")

def main():
    """Main demonstration function"""
    print_header()

    print("🎯 LWCE DEMONSTRATION MENU")
    print("=" * 50)
    print("1. Limit Kernel Engine")
    print("2. LWL DSL Compilation")
    print("3. Constraint Freedom Validation")
    print("4. Real-time Simulation")
    print("5. Full Integration Demo")
    print("6. Run All Demonstrations")
    print("0. Exit")
    print("=" * 50)

    while True:
        try:
            choice = input("\nSelect demonstration (0-6): ").strip()

            if choice == "0":
                print("\n👋 Thank you for exploring LWCE!")
                print("Where limits influence without ever constraining.")
                break
            elif choice == "1":
                demonstrate_limit_kernel()
            elif choice == "2":
                demonstrate_lwl_dsl()
            elif choice == "3":
                demonstrate_constraint_freedom()
            elif choice == "4":
                demonstrate_real_time_simulation()
            elif choice == "5":
                demonstrate_integration()
            elif choice == "6":
                print("\n🚀 Running complete LWCE demonstration suite...\n")
                demonstrate_limit_kernel()
                demonstrate_lwl_dsl()
                demonstrate_constraint_freedom()
                demonstrate_real_time_simulation()
                demonstrate_integration()
                print("\n🎉 All demonstrations completed!")
            else:
                print("❌ Invalid choice. Please select 0-6.")

        except KeyboardInterrupt:
            print("\n\n👋 Demonstration interrupted. Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error during demonstration: {e}")
            print("Continuing...")

if __name__ == "__main__":
    main()
