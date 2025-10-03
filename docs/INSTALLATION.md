# Installation Guide

Complete deployment instructions for the SSH Authorized Keys Expiry Manager.

## Table of Contents

1. [Server Deployment](#server-deployment)
2. [Cron Configuration](#cron-configuration)
3. [Systemd Timer Configuration](#systemd-timer-configuration)
4. [Multi-User Setup](#multi-user-setup)
5. [Verification](#verification)

---

## Server Deployment

### Prerequisites

Verify Python 3 and OpenSSH versions:

```bash
python3 --version  # Should be 3.6 or higher
ssh -V             # Should be OpenSSH 7.7 or higher
```

### Installation Steps

1. **Copy script to server**

```bash
# Create installation directory
sudo mkdir -p /opt/ssh-key-manager
sudo chown $USER:$USER /opt/ssh-key-manager

# Copy the script
scp src/manage_keys.py user@server:/opt/ssh-key-manager/
```

2. **Make script executable**

```bash
chmod +x /opt/ssh-key-manager/manage_keys.py
```

3. **Test the script**

```bash
# Dry run to verify it works
python3 /opt/ssh-key-manager/manage_keys.py ~/.ssh/authorized_keys --dry-run
```

---

## Cron Configuration

Cron is the traditional Unix job scheduler. Use this for most Linux systems.

### Option 1: User Crontab (Single User)

Run for the current user's authorized_keys:

```bash
# Edit crontab
crontab -e

# Add this line to run daily at 2:00 AM
0 2 * * * /usr/bin/python3 /opt/ssh-key-manager/manage_keys.py ~/.ssh/authorized_keys >> /var/log/ssh-key-cleanup.log 2>&1
```

### Option 2: System Crontab (All Users)

Run for all users on the system:

```bash
# Edit system crontab
sudo nano /etc/cron.d/ssh-key-cleanup

# Add this content:
# SSH Key Expiry Manager - Runs daily at 2:00 AM
0 2 * * * root /usr/bin/python3 /opt/ssh-key-manager/manage_keys.py /root/.ssh/authorized_keys >> /var/log/ssh-key-cleanup.log 2>&1
```

### Cron Schedule Examples

```bash
# Every day at 2:00 AM
0 2 * * * command

# Every 6 hours
0 */6 * * * command

# Every Monday at 3:00 AM
0 3 * * 1 command

# First day of every month at midnight
0 0 1 * * command
```

### Verify Cron Job

```bash
# List current user's cron jobs
crontab -l

# Check cron logs (Ubuntu/Debian)
grep CRON /var/log/syslog

# Check cron logs (RHEL/CentOS)
grep CRON /var/log/cron
```

---

## Systemd Timer Configuration

Systemd timers are the modern alternative to cron on systemd-based distributions.

### Create Service Unit

Create `/etc/systemd/system/ssh-key-cleanup.service`:

```ini
[Unit]
Description=SSH Authorized Keys Expiry Cleanup
After=network.target

[Service]
Type=oneshot
User=root
ExecStart=/usr/bin/python3 /opt/ssh-key-manager/manage_keys.py /root/.ssh/authorized_keys
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

### Create Timer Unit

Create `/etc/systemd/system/ssh-key-cleanup.timer`:

```ini
[Unit]
Description=Daily SSH Key Cleanup Timer
Requires=ssh-key-cleanup.service

[Timer]
OnCalendar=daily
OnCalendar=02:00
Persistent=true

[Install]
WantedBy=timers.target
```

### Enable and Start Timer

```bash
# Reload systemd to recognize new units
sudo systemctl daemon-reload

# Enable timer to start on boot
sudo systemctl enable ssh-key-cleanup.timer

# Start timer immediately
sudo systemctl start ssh-key-cleanup.timer

# Check timer status
sudo systemctl status ssh-key-cleanup.timer

# List all timers
sudo systemctl list-timers
```

### Manually Trigger Service

```bash
# Run the service immediately for testing
sudo systemctl start ssh-key-cleanup.service

# Check service logs
sudo journalctl -u ssh-key-cleanup.service
```

### Systemd Timer Schedule Examples

```ini
# Daily at 2:00 AM
OnCalendar=daily
OnCalendar=02:00

# Every 6 hours
OnCalendar=*-*-* 00,06,12,18:00:00

# Weekly on Monday at 3:00 AM
OnCalendar=Mon *-*-* 03:00:00

# Monthly on the 1st at midnight
OnCalendar=*-*-01 00:00:00
```

---

## Multi-User Setup

To manage keys for multiple users on a system:

### Bash Script Wrapper

Create `/opt/ssh-key-manager/cleanup-all-users.sh`:

```bash
#!/bin/bash

# SSH Key Cleanup for All Users
# Runs the Python script against all user authorized_keys files

LOG_FILE="/var/log/ssh-key-cleanup-all.log"
SCRIPT="/opt/ssh-key-manager/manage_keys.py"

echo "=== SSH Key Cleanup Started: $(date) ===" >> "$LOG_FILE"

# Process each user's authorized_keys
for user_home in /home/*; do
    username=$(basename "$user_home")
    auth_keys="$user_home/.ssh/authorized_keys"
    
    if [ -f "$auth_keys" ]; then
        echo "Processing: $username" >> "$LOG_FILE"
        /usr/bin/python3 "$SCRIPT" "$auth_keys" >> "$LOG_FILE" 2>&1
    fi
done

# Don't forget root
if [ -f "/root/.ssh/authorized_keys" ]; then
    echo "Processing: root" >> "$LOG_FILE"
    /usr/bin/python3 "$SCRIPT" "/root/.ssh/authorized_keys" >> "$LOG_FILE" 2>&1
fi

echo "=== SSH Key Cleanup Finished: $(date) ===" >> "$LOG_FILE"
echo "" >> "$LOG_FILE"
```

Make it executable:

```bash
chmod +x /opt/ssh-key-manager/cleanup-all-users.sh
```

Update cron or systemd to call this wrapper instead of the Python script directly.

---

## Verification

### Check for Expired Keys

Create a test key with past expiry:

```bash
# Add to authorized_keys
echo 'expiry-time="20200101000000" ssh-rsa AAAAB3NzaC1yc2EAAAADAQAB... test@expired' >> ~/.ssh/authorized_keys

# Run script
python3 /opt/ssh-key-manager/manage_keys.py ~/.ssh/authorized_keys

# Verify key was removed
grep "test@expired" ~/.ssh/authorized_keys  # Should return nothing
```

### Monitor Logs

```bash
# For cron jobs
tail -f /var/log/ssh-key-cleanup.log

# For systemd
sudo journalctl -u ssh-key-cleanup.service -f
```

### Test Scheduled Execution

```bash
# For cron: Wait for scheduled time or manually trigger
sudo run-parts --test /etc/cron.daily

# For systemd: Manually trigger
sudo systemctl start ssh-key-cleanup.service
sudo journalctl -u ssh-key-cleanup.service
```

---

## Troubleshooting

### Script Doesn't Run

**Check permissions:**
```bash
ls -la /opt/ssh-key-manager/manage_keys.py
# Should show execute permissions
```

**Check Python path:**
```bash
which python3
# Update cron/systemd with correct path
```

### No Keys Removed

**Verify expiry format:**
```bash
# Format must be: expiry-time="YYYYMMDDHHMMSS"
grep expiry-time ~/.ssh/authorized_keys
```

**Check current time:**
```bash
date +"%Y%m%d%H%M%S"
# Compare with expiry times in authorized_keys
```

### Permission Errors

**For user keys:**
```bash
chmod 700 ~/.ssh
chmod 600 ~/.ssh/authorized_keys
```

**For system-wide operation:**
```bash
# Run cron job as root
sudo crontab -e
```

---

## Security Notes

1. **Backup Strategy**: Script creates `.backup` files. Consider implementing backup rotation:
   ```bash
   # Keep last 7 backups
   find ~/.ssh -name "authorized_keys.backup*" -mtime +7 -delete
   ```

2. **Audit Logging**: Enable detailed logging:
   ```bash
   python3 /opt/ssh-key-manager/manage_keys.py ~/.ssh/authorized_keys 2>&1 | tee -a /var/log/ssh-key-audit.log
   ```

3. **Test Changes**: Always test in dry-run mode first:
   ```bash
   python3 /opt/ssh-key-manager/manage_keys.py ~/.ssh/authorized_keys --dry-run
   ```

---

## Uninstallation

Remove all components:

```bash
# Remove cron job
crontab -e  # Delete the ssh-key-cleanup line

# OR remove systemd timer
sudo systemctl stop ssh-key-cleanup.timer
sudo systemctl disable ssh-key-cleanup.timer
sudo rm /etc/systemd/system/ssh-key-cleanup.{service,timer}
sudo systemctl daemon-reload

# Remove script
sudo rm -rf /opt/ssh-key-manager

# Remove logs
sudo rm /var/log/ssh-key-cleanup*.log
```

---

## Support

For issues related to the Avatar project:
- GitHub Issues: https://github.com/3C-SCSU/Avatar/issues/309