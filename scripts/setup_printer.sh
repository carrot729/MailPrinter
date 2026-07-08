#!/bin/bash
# Register the Epson Connect virtual printer in CUPS

PRINTER_NAME="EpsonConnect"
PRINTER_DISPLAY="Epson Connect Virtual Printer"
PPD_FILE="/etc/cups/ppd/EpsonConnect.ppd"
BACKEND="epson-bridge"

# Check if printer already exists
if lpstat -p "$PRINTER_NAME" &>/dev/null; then
    echo "Printer $PRINTER_NAME already exists."
    exit 0
fi

echo "Registering printer: $PRINTER_NAME"

lpadmin -p "$PRINTER_NAME" \
    -v "${BACKEND}:/" \
    -P "$PPD_FILE" \
    -D "$PRINTER_DISPLAY" \
    -E \
    -o printer-is-accepting-jobs=true \
    -o printer-error-policy=retry-job

# Set as default printer
lpadmin -d "$PRINTER_NAME"

echo "Printer $PRINTER_NAME registered and set as default."
lpstat -p "$PRINTER_NAME" -l
