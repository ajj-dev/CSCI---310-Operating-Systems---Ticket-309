#!/usr/bin/env python3
"""
Test script for SSH Key Expiry Manager
Runs basic functionality tests with fixture data
"""

import os
import shutil
import sys
from pathlib import Path

# Test file paths
TEST_DIR = Path("test_keys")
TEST_INPUT = TEST_DIR / "authorized_keys.test"
TEST_OUTPUT = TEST_DIR / "authorized_keys.cleaned"
TEST_BACKUP = TEST_DIR / "authorized_keys.test.backup"


def setup_test_environment():
    """
    Create test directory and copy fixture file
    """
    print("Setting up test environment...")
    
    # Create test directory
    TEST_DIR.mkdir(exist_ok=True)
    
    # Copy the fixture file to test location
    fixture_path = Path("keys") / "authorized_keys"
    if not fixture_path.exists():
        print(f"Error: Fixture file not found at {fixture_path}")
        print("Please ensure keys/authorized_keys exists")
        return False
    
    shutil.copy(fixture_path, TEST_INPUT)
    print(f"Created test file: {TEST_INPUT}")
    return True


def cleanup_test_environment():
    """
    Remove test directory and files
    """
    print("\nCleaning up test environment...")
    if TEST_DIR.exists():
        shutil.rmtree(TEST_DIR)
        print("Test directory removed")


def count_keys_in_file(filepath):
    """
    Count non-comment, non-empty lines in authorized_keys file
    """
    count = 0
    try:
        with open(filepath, 'r') as f:
            for line in f:
                stripped = line.strip()
                if stripped and not stripped.startswith('#'):
                    count += 1
    except FileNotFoundError:
        return 0
    return count


def run_dry_run_test():
    """
    Test dry-run mode to see what would be removed
    """
    print("\n" + "="*60)
    print("TEST 1: Dry Run Mode")
    print("="*60)
    
    # Count keys before
    before_count = count_keys_in_file(TEST_INPUT)
    print(f"Keys in original file: {before_count}")
    
    # Run in dry-run mode
    print("\nRunning manage_keys.py in dry-run mode...")
    os.system(f"python3 src/manage_keys.py {TEST_INPUT} --dry-run")
    
    # Verify file wasn't modified
    after_count = count_keys_in_file(TEST_INPUT)
    if before_count == after_count:
        print("\n✓ PASS: File was not modified in dry-run mode")
        return True
    else:
        print("\n✗ FAIL: File was modified in dry-run mode")
        return False


def run_removal_test():
    """
    Test actual removal of expired keys
    """
    print("\n" + "="*60)
    print("TEST 2: Expired Key Removal")
    print("="*60)
    
    # Count keys before
    before_count = count_keys_in_file(TEST_INPUT)
    print(f"Keys before removal: {before_count}")
    
    # Run the script
    print("\nRunning manage_keys.py...")
    os.system(f"python3 src/manage_keys.py {TEST_INPUT}")
    
    # Count keys after
    after_count = count_keys_in_file(TEST_INPUT)
    print(f"\nKeys after removal: {after_count}")
    
    # Verify backup was created
    backup_exists = TEST_BACKUP.exists()
    if backup_exists:
        print("✓ Backup file created")
    else:
        print("✗ No backup file created")
    
    # Check if some keys were removed (we expect 3 expired keys)
    if after_count < before_count:
        removed = before_count - after_count
        print(f"✓ PASS: Removed {removed} expired key(s)")
        return True
    else:
        print("✗ FAIL: No keys were removed")
        return False


def run_output_test():
    """
    Test writing to a different output file
    """
    print("\n" + "="*60)
    print("TEST 3: Output to Different File")
    print("="*60)
    
    # Reset test input
    setup_test_environment()
    
    # Run with output flag
    print("\nRunning manage_keys.py with custom output...")
    os.system(f"python3 src/manage_keys.py {TEST_INPUT} -o {TEST_OUTPUT}")
    
    # Verify output file exists
    if TEST_OUTPUT.exists():
        output_count = count_keys_in_file(TEST_OUTPUT)
        original_count = count_keys_in_file(TEST_INPUT)
        print(f"\nOriginal file keys: {original_count}")
        print(f"Output file keys: {output_count}")
        
        if output_count < original_count:
            print("✓ PASS: Output file created with expired keys removed")
            return True
        else:
            print("✗ FAIL: Output file has same number of keys")
            return False
    else:
        print("✗ FAIL: Output file not created")
        return False


def main():
    """
    Run all tests
    """
    print("="*60)
    print("SSH Key Expiry Manager - Test Suite")
    print("="*60)
    
    # Setup
    if not setup_test_environment():
        return 1
    
    # Run tests
    tests_passed = 0
    tests_total = 3
    
    try:
        if run_dry_run_test():
            tests_passed += 1
        
        if run_removal_test():
            tests_passed += 1
        
        if run_output_test():
            tests_passed += 1
        
    finally:
        # Always cleanup
        cleanup_test_environment()
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Tests passed: {tests_passed}/{tests_total}")
    
    if tests_passed == tests_total:
        print("✓ All tests passed!")
        return 0
    else:
        print(f"✗ {tests_total - tests_passed} test(s) failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())