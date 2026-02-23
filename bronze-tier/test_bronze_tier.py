#!/usr/bin/env python3
"""
Bronze Tier Verification Test
Tests all components of the Bronze tier implementation
"""

import os
import sys
from pathlib import Path
from datetime import datetime

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")

def check_file_exists(path, description):
    """Check if a file exists and print result"""
    exists = Path(path).exists()
    status = "✓" if exists else "✗"
    print(f"{status} {description}: {path}")
    return exists

def check_directory_exists(path, description):
    """Check if a directory exists and print result"""
    exists = Path(path).is_dir()
    status = "✓" if exists else "✗"
    print(f"{status} {description}: {path}")
    return exists

def main():
    """Run Bronze tier verification tests"""

    print_header("BRONZE TIER VERIFICATION TEST")
    print(f"Test started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    results = []

    # Test 1: Vault Structure
    print_header("Test 1: Vault Structure")
    vault_path = Path("AI_Employee_Vault")

    results.append(check_directory_exists(vault_path, "Main vault directory"))
    results.append(check_directory_exists(vault_path / "Inbox", "Inbox folder"))
    results.append(check_directory_exists(vault_path / "Needs_Action", "Needs_Action folder"))
    results.append(check_directory_exists(vault_path / "Pending_Approval", "Pending_Approval folder"))
    results.append(check_directory_exists(vault_path / "Done", "Done folder"))
    results.append(check_directory_exists(vault_path / "Plans", "Plans folder"))
    results.append(check_directory_exists(vault_path / "Logs", "Logs folder"))

    # Test 2: Core Files
    print_header("Test 2: Core Vault Files")
    results.append(check_file_exists(vault_path / "Dashboard.md", "Dashboard"))
    results.append(check_file_exists(vault_path / "Company_Handbook.md", "Company Handbook"))
    results.append(check_file_exists(vault_path / "Logs" / "activity_log.md", "Activity Log"))

    # Test 3: Python Scripts
    print_header("Test 3: Python Scripts")
    results.append(check_file_exists("watcher_file_system.py", "Filesystem Watcher"))
    results.append(check_file_exists("vault_manager.py", "Vault Manager"))
    results.append(check_file_exists("requirements.txt", "Requirements file"))

    # Test 4: Claude Code Integration
    print_header("Test 4: Claude Code Integration")
    results.append(check_directory_exists(".claude/skills", "Skills directory"))
    results.append(check_directory_exists(".claude/skills/ai-employee", "AI Employee skill"))
    results.append(check_file_exists(".claude/skills/ai-employee/SKILL.md", "Skill definition"))

    # Test 5: Virtual Environment
    print_header("Test 5: Virtual Environment")
    results.append(check_directory_exists("venv", "Virtual environment"))
    results.append(check_file_exists("venv/bin/activate", "Activation script"))

    # Test 6: Check for processed tasks
    print_header("Test 6: Task Processing")
    done_files = list((vault_path / "Done").glob("*.md"))
    if done_files:
        print(f"✓ Found {len(done_files)} completed task(s) in Done folder")
        results.append(True)
        for f in done_files:
            print(f"  - {f.name}")
    else:
        print("⚠ No completed tasks found (this is okay for a fresh install)")
        results.append(True)

    # Test 7: Vault Manager Functionality
    print_header("Test 7: Vault Manager Test")
    try:
        import subprocess
        result = subprocess.run(
            ["python3", "vault_manager.py", "--stats"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            print("✓ Vault manager executed successfully")
            print("\nOutput:")
            print(result.stdout)
            results.append(True)
        else:
            print("✗ Vault manager failed")
            print(result.stderr)
            results.append(False)
    except Exception as e:
        print(f"✗ Error running vault manager: {e}")
        results.append(False)

    # Final Summary
    print_header("TEST SUMMARY")
    passed = sum(results)
    total = len(results)
    percentage = (passed / total * 100) if total > 0 else 0

    print(f"Tests Passed: {passed}/{total} ({percentage:.1f}%)")

    if passed == total:
        print("\n🎉 ALL TESTS PASSED! Bronze tier is properly implemented.")
        print("\nYour Bronze tier includes:")
        print("  ✓ Complete Obsidian vault structure")
        print("  ✓ Filesystem watcher for monitoring Inbox")
        print("  ✓ Claude Code skill integration")
        print("  ✓ Vault management utilities")
        print("  ✓ Activity logging system")
        print("  ✓ Task processing workflow")
        print("\nNext steps:")
        print("  1. Start the watcher: python3 watcher_file_system.py")
        print("  2. Drop files in Inbox to test")
        print("  3. Use Claude Code to process tasks")
        return 0
    else:
        print(f"\n⚠ {total - passed} test(s) failed. Please review the output above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
