#!/usr/bin/env python3
"""
SSH Authorized Keys Expiry Manager
Automatically removes expired SSH keys from authorized_keys files
Author: Group 8
Course: CSCI 593 - Operating Systems
"""

import os
import sys
import re
import time
from datetime import datetime
from pathlib import Path
import shutil
import argparse
import tempfile


def parse_expiry_time(expiry_str):
    """
    Parse OpenSSH expiry-time format (YYYYMMDDHHMMSS)
    Returns timestamp or None if no expiry
    """
    # Look for expiry-time="YYYYMMDDHHMMSS" format
    match = re.search(r'expiry-time="(\d{14})"', expiry_str)
    if not match:
        return None
    
    # Convert to datetime object
    time_str = match.group(1)
    try:
        dt = datetime.strptime(time_str, "%Y%m%d%H%M%S")
        return dt.timestamp()
    except ValueError:
        return None


def is_key_expired(line):
    """
    Check if an SSH key line contains an expired expiry-time
    Returns True if expired, False if valid or no expiry
    """
    # Parse the expiry time from the line
    expiry_timestamp = parse_expiry_time(line)
    
    if expiry_timestamp is None:
        # No expiry time means permanent key
        return False
    
    # Compare with current time
    current_time = time.time()
    return current_time > expiry_timestamp


def process_authorized_keys(input_path, output_path=None, dry_run=False):
    """
    Read authorized_keys file, remove expired entries, write back
    Returns tuple: (total_keys, expired_keys, kept_keys)
    """
    # Read the file
    try:
        with open(input_path, 'r') as f:
            lines = f.readlines()
    except FileNotFoundError:
        print(f"Error: File not found: {input_path}")
        return (0, 0, 0)
    except PermissionError:
        print(f"Error: Permission denied: {input_path}")
        return (0, 0, 0)
    
    total_keys = 0
    expired_keys = 0
    kept_lines = []
    
    # Process each line
    for line in lines:
        stripped = line.strip()
        
        # Keep empty lines and comments
        if not stripped or stripped.startswith('#'):
            kept_lines.append(line)
            continue
        
        # Check if this is a key line (not just whitespace/comment)
        if stripped:
            total_keys += 1
            
            # Check if expired
            if is_key_expired(line):
                expired_keys += 1
                print(f"Removing expired key: {stripped[:50]}...")
            else:
                kept_lines.append(line)
    
    kept_keys = total_keys - expired_keys
    
    # If dry-run, skip writing and return results
    if dry_run:
        return (total_keys, expired_keys, kept_keys)
    
    # Write to output file (or back to original)
    if output_path is None:
        output_path = input_path
    
    # Create backup before modifying
    if os.path.exists(input_path) and output_path == input_path:
        backup_path = f"{input_path}.backup"
        shutil.copy2(input_path, backup_path)
        print(f"Created backup: {backup_path}")
    
    # Write the cleaned keys atomically
    temp_path = f"{output_path}.tmp"
    try:
        with open(temp_path, 'w') as f:
            f.writelines(kept_lines)
        
        # Atomic rename
        os.replace(temp_path, output_path)
        
        # Preserve original permissions if overwriting
        if output_path == input_path:
            os.chmod(output_path, 0o600)
            
    except Exception as e:
        print(f"Error writing file: {e}")
        if os.path.exists(temp_path):
            os.remove(temp_path)
        return (total_keys, expired_keys, kept_keys)
    
    return (total_keys, expired_keys, kept_keys)


def main():
    """
    Main entry point for the script
    """
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description='Remove expired SSH keys from authorized_keys file'
    )
    parser.add_argument(
        'input_file',
        help='Path to authorized_keys file'
    )
    parser.add_argument(
        '-o', '--output',
        help='Output file path (default: overwrite input)',
        default=None
    )
    parser.add_argument(
        '-d', '--dry-run',
        action='store_true',
        help='Show what would be removed without making changes'
    )
    
    args = parser.parse_args()
    
    # Display header
    print("=" * 60)
    print("SSH Authorized Keys Expiry Manager")
    print("=" * 60)
    print(f"Processing: {args.input_file}")
    print(f"Current time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 60)
    
    # Process the file
    if args.dry_run:
        print("\n[DRY RUN MODE - No changes will be made]\n")
        total, expired, kept = process_authorized_keys(args.input_file, dry_run=True)
    else:
        total, expired, kept = process_authorized_keys(args.input_file, args.output)
    
    # Display results
    print("-" * 60)
    print(f"Total keys processed: {total}")
    print(f"Expired keys removed: {expired}")
    print(f"Valid keys retained: {kept}")
    print("=" * 60)
    
    if expired > 0 and not args.dry_run:
        print(f"\nSuccessfully removed {expired} expired key(s)")
    elif expired == 0:
        print("\nNo expired keys found")
    
    return 0 if expired >= 0 else 1

if __name__ == "__main__":
    sys.exit(main())