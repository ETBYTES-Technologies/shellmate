#!/usr/bin/env python3
"""
Quick verification script for E.T.O.S ShellMate
Run this to check if all modules can be imported.
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    print("=" * 60)
    print("E.T.O.S ShellMate - Module Verification")
    print("=" * 60)
    print()

    errors = []

    # Test all module imports
    modules = [
        "display", "banner", "settings", "ai_core", "voice",
        "shell", "code_gen", "debugger", "review", "file_manager",
        "git_assistant", "termux_mgmt", "history", "menu"
    ]

    for mod in modules:
        try:
            __import__(f"modules.{mod}", fromlist=[''])
            print(f"  [OK] {mod}.py")
        except Exception as e:
            print(f"  [ERROR] {mod}.py - {e}")
            errors.append((mod, str(e)))

    print()
    if errors:
        print(f"Found {len(errors)} errors:")
        for mod, err in errors:
            print(f"  - {mod}: {err}")
        return 1
    else:
        print("All modules imported successfully!")
        return 0

if __name__ == "__main__":
    sys.exit(main())
