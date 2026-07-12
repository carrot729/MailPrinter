import os

# SMTP settings for sending print jobs via email
SMTP_HOST = os.environ.get("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
SMTP_USER = os.environ.get("SMTP_USER", "")
SMTP_PASS = os.environ.get("SMTP_PASS", "")
SMTP_USE_TLS = os.environ.get("SMTP_USE_TLS", "true").lower() == "true"

# Sender (user's email) and recipient (printer's email)
FROM_EMAIL = os.environ.get("FROM_EMAIL", "")
TO_EMAIL = os.environ.get("TO_EMAIL", "")

# Print settings passed in email subject (printer-dependent)
SUBJECT_PREFIX = os.environ.get("SUBJECT_PREFIX", "[Print]")

# Spool
SPOOL_DIR = os.environ.get("SPOOL_DIR", "/var/spool/cups-epson")