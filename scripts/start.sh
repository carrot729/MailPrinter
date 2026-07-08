#!/bin/bash
set -e

echo "=========================================="
echo " Epson Connect Virtual Printer Bridge"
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

# Handle authorization
echo ""
echo "Checking Epson Connect authorization..."
python3 -c "
import sys
sys.path.insert(0, '/app')
from auth import wait_for_authorization
wait_for_authorization()
"

echo ""
echo "=========================================="
echo " Printer is ready!"
echo " IPP endpoint: ipp://localhost:631/printers/EpsonConnect"
echo "=========================================="
echo ""

# Keep container running - wait for CUPS
wait $CUPS_PID
