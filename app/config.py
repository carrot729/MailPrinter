import os

# Epson Connect API
EPSON_CLIENT_ID = os.environ.get("EPSON_CLIENT_ID", "")
EPSON_CLIENT_SECRET = os.environ.get("EPSON_CLIENT_SECRET", "")
EPSON_API_KEY = os.environ.get("EPSON_API_KEY", "")

# API endpoints
EPSON_API_BASE = os.environ.get(
    "EPSON_API_BASE", "https://api.epsonconnect.com/api/2"
)
EPSON_AUTH_URL = os.environ.get(
    "EPSON_AUTH_URL", "https://auth.epsonconnect.com/auth"
)
UPLOAD_BASE = os.environ.get(
    "UPLOAD_BASE", "https://upload.epsonconnect.com"
)

# OAuth callback
CALLBACK_PORT = int(os.environ.get("CALLBACK_PORT", "8080"))
CALLBACK_HOST = os.environ.get("CALLBACK_HOST", "0.0.0.0")
REDIRECT_URI = os.environ.get(
    "REDIRECT_URI", "http://localhost:8080/callback"
)

# Token storage
TOKEN_FILE = os.environ.get("TOKEN_FILE", "/data/tokens.json")

# Default print settings
DEFAULT_PRINT_MODE = os.environ.get("DEFAULT_PRINT_MODE", "document")
DEFAULT_PAPER_SIZE = os.environ.get("DEFAULT_PAPER_SIZE", "ps_a4")
DEFAULT_PAPER_TYPE = os.environ.get("DEFAULT_PAPER_TYPE", "pt_plainpaper")
DEFAULT_COLOR_MODE = os.environ.get("DEFAULT_COLOR_MODE", "color")
DEFAULT_PRINT_QUALITY = os.environ.get("DEFAULT_PRINT_QUALITY", "normal")
DEFAULT_PAPER_SOURCE = os.environ.get("DEFAULT_PAPER_SOURCE", "auto")

# Spool
SPOOL_DIR = os.environ.get("SPOOL_DIR", "/var/spool/cups-epson")
