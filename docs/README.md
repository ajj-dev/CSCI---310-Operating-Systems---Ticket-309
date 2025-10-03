# SSH Authorized Keys Expiry Manager

Automatically removes expired SSH keys from `authorized_keys` files on Linux servers.

## Project Overview

This tool addresses GitHub Issue #309 by implementing a scheduled script that:
- Scans `~/.ssh/authorized_keys` files for expired keys
- Removes entries with past `expiry-time` values (OpenSSH 7.7+)
- Preserves permanent keys (no expiry set)
- Creates backups before modifications
- Runs automatically via cron or systemd

## Project Structure

```
Ticket_309/
├── src/
│   └── manage_keys.py          # Main Python script
├── keys/
│   └── authorized_keys         # Test fixture file
├── docs/
│   ├── README.md               # This file
│   └── INSTALLATION.md         # Detailed setup instructions
└── test_key_manager.py         # Automated test suite
```

## Requirements

- Python 3.6 or higher
- Linux/Unix system with OpenSSH 7.7+
- Read/write access to `authorized_keys` files
- `cron` or `systemd` for scheduling (optional)

## Quick Start

### 1. Test Locally

Run the test suite to verify functionality:

```bash
python3 test_key_manager.py
```

### 2. Manual Usage

Run against a specific `authorized_keys` file:

```bash
# Dry run (preview changes without modifying)
python3 src/manage_keys.py ~/.ssh/authorized_keys --dry-run

# Remove expired keys
python3 src/manage_keys.py ~/.ssh/authorized_keys

# Output to different file
python3 src/manage_keys.py ~/.ssh/authorized_keys -o ~/.ssh/authorized_keys.new
```

### 3. Automated Scheduling

See `INSTALLATION.md` for detailed instructions on setting up:
- Cron jobs (traditional scheduling)
- Systemd timers (modern systemd-based systems)

## Usage Examples

### Dry Run Mode

Preview what would be removed without making changes:

```bash
python3 src/manage_keys.py /home/user/.ssh/authorized_keys --dry-run
```

Output:
```
============================================================
SSH Authorized Keys Expiry Manager
============================================================
Processing: /home/user/.ssh/authorized_keys
Current time: 2025-10-02 14:30:00
------------------------------------------------------------

[DRY RUN MODE - No changes will be made]

Removing expired key: expiry-time="20230101000000" ssh-rsa AAAAB3...
------------------------------------------------------------
Total keys processed: 8
Expired keys removed: 3
Valid keys retained: 5
============================================================
```

### Production Run

Remove expired keys and create backup:

```bash
python3 src/manage_keys.py ~/.ssh/authorized_keys
```

Creates:
- `~/.ssh/authorized_keys.backup` (original file)
- Updated `~/.ssh/authorized_keys` (expired keys removed)

## Key Format Support

### Permanent Keys (No Expiry)
```
ssh-rsa AAAAB3NzaC1yc2EAAAADAQAB... user@host
```

### Temporary Keys (With Expiry)
```
expiry-time="20261231235959" ssh-rsa AAAAB3NzaC1yc2EAAAA... temp@host
```

### Comments and Empty Lines
Both are preserved during processing:
```
# Production deployment key
ssh-rsa AAAAB3NzaC1yc2EAAAADAQAB... deploy@prod

# Temporary contractor access (expires Dec 2025)
expiry-time="20251231000000" ssh-rsa AAAAB3... contractor@temp
```

## Command Line Options

```
usage: manage_keys.py [-h] [-o OUTPUT] [-d] input_file

Remove expired SSH keys from authorized_keys file

positional arguments:
  input_file            Path to authorized_keys file

optional arguments:
  -h, --help            show this help message and exit
  -o OUTPUT, --output OUTPUT
                        Output file path (default: overwrite input)
  -d, --dry-run         Show what would be removed without making changes
```

## Security Considerations

1. **File Permissions**: Script sets output file to `0600` (read/write owner only)
2. **Atomic Writes**: Uses temporary files with atomic rename to prevent corruption
3. **Automatic Backups**: Creates `.backup` file before modifying originals
4. **No Network Access**: Script operates entirely on local filesystem

## Troubleshooting

### Permission Denied
```bash
# Ensure you have write access to the authorized_keys file
ls -la ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
```

### Script Not Finding Keys
- Verify file path is correct
- Check that keys use OpenSSH `expiry-time` format
- Run with `--dry-run` to see what would be processed

### No Keys Removed
- Verify current date: `date`
- Check expiry format: `expiry-time="YYYYMMDDHHMMSS"`
- Ensure keys are actually expired

## Testing

The included test suite validates:
1. Dry-run mode (no modifications)
2. Expired key removal
3. Output to custom file location

Run tests:
```bash
python3 test_key_manager.py
```

Expected output:
```
============================================================
SSH Key Expiry Manager - Test Suite
============================================================
Setting up test environment...
Created test file: test_keys/authorized_keys.test

[Tests run...]

============================================================
TEST SUMMARY
============================================================
Tests passed: 3/3
✓ All tests passed!
```

## Contributing

For the Avatar Open Source project, this implementation addresses:
- Issue #309: Automated SSH key management
- Issue #325: Prevention of unauthorized key modification

## License

MIT License - See project root for details

## Authors

- Group 8 - CSCI 593 Operating Systems Midterm
- St. Cloud State University
- Fall 2025

## References

- [OpenSSH authorized_keys Format](https://man.openbsd.org/sshd.8#AUTHORIZED_KEYS_FILE_FORMAT)
- [OpenSSH 7.7 Release Notes](https://www.openssh.com/txt/release-7.7)
- [GitHub Issue #309](https://github.com/3C-SCSU/Avatar/issues/309)