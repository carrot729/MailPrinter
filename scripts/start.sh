#!/bin/bash
set -e

echo "=========================================="
echo " Mail Printer - Email-based Print Bridge"
echo "=========================================="

# Ensure data directory exists
mkdir -p /data

# Start CUPS
echo "Starting CUPS..."
cupsd -f &
CUPS_PID=$!
sleep 2

# Verify CUPS is running
if ! kill -0 $CUPS_PID 2>/dev/null; then
    echo "ERROR: CUPS failed to start"
    exit 1
fi
echo "CUPS started (PID $CUPS_PID)"

# Register the virtual printer
echo "Setting up printer..."
/scripts/setup_printer.sh

# Validate email configuration
echo ""
echo "Validating email configuration..."
python3 -c "
import sys
sys.path.insert(0, '/app')
from auth import wait_for_config
wait_for_config()
"

echo ""
echo "=========================================="
echo " Printer is ready!"
echo " IPP endpoint: ipp://localhost:631/printers/MailPrinter"
echo " Emails will be sent to: ${TO_EMAIL:-<not set>}"
echo "=========================================="
echo ""

# Keep container running - wait for CUPS
wait $CUPS_PID
