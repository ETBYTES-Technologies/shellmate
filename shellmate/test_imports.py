#!/usr/bin/env python3
"""
Test script for E.T.O.S ShellMate
Run this to verify all modules can be imported correctly.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all modules can be imported."""
    print("Testing module imports...")

    modules_to_test = [
        ("display", "Display module - Rich UI"),
        ("banner", "Banner module - Animated startup"),
        ("settings", "Settings module - Configuration"),
        ("ai_core", "AI Core module - Multi-provider AI"),
        ("voice", "Voice module - Voice I/O"),
        ("shell", "Shell module - Interactive shell"),
        ("code_gen", "Code Gen module - Code generation"),
        ("debugger", "Debugger module - Error analysis"),
        ("review", "Review module - Code review"),
        ("file_manager", "File Manager module - File operations"),
        ("git_assistant", "Git Assistant module - Git operations"),
        ("termux_mgmt", "Termux Management module - System mgmt"),
        ("history", "History module - Command history"),
        ("menu", "Menu module - Main navigation"),
    ]

    failed = []
    for module_name, description in modules_to_test:
        try:
            exec(f"from modules import {module_name}")
            print(f"  [OK] {module_name}: {description}")
        except Exception as e:
            print(f"  [FAIL] {module_name}: {e}")
            failed.append((module_name, e))

    return failed


def test_functions():
    """Test that key functions exist."""
    print("\nTesting key functions...")

    tests = [
        ("modules.display", ["two_column_response", "info_panel", "error_panel", "success_panel"]),
        ("modules.settings", ["load_config", "save_config", "set_active_provider"]),
        ("modules.ai_core", ["call_ai", "test_api_connection"]),
        ("modules.shell", ["execute_command", "convert_nl_to_command"]),
        ("modules.history", ["log_command", "search_history"]),
    ]

    failed = []
    for module_name, functions in tests:
        try:
            module = __import__(module_name, fromlist=functions)
            for func_name in functions:
                if hasattr(module, func_name):
                    print(f"  [OK] {module_name}.{func_name}")
                else:
                    print(f"  [FAIL] {module_name}.{func_name} - not found")
                    failed.append((f"{module_name}.{func_name}", "not found"))
        except Exception as e:
            print(f"  [FAIL] {module_name}: {e}")
            failed.append((module_name, e))

    return failed


def main():
    """Run all tests."""
    print("=" * 60)
    print("E.T.O.S ShellMate - Module Verification")
    print("=" * 60)
    print()

    import_failures = test_imports()
    func_failures = test_functions()

    print()
    print("=" * 60)

    if not import_failures and not func_failures:
        print("All tests passed!")
        print("ShellMate is ready to use.")
        return 0
    else:
        print(f"Failed: {len(import_failures)} import errors, {len(func_failures)} function errors")
        return 1


if __name__ == "__main__":
    sys.exit(main())
