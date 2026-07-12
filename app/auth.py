import smtplib
import sys

import config


def check_config():
    """Validate that all required email config is set."""
    missing = []
    if not config.SMTP_HOST:
        missing.append("SMTP_HOST")
    if not config.SMTP_PORT:
        missing.append("SMTP_PORT")
    if not config.SMTP_USER:
        missing.append("SMTP_USER")
    if not config.SMTP_PASS:
        missing.append("SMTP_PASS")
    if not config.FROM_EMAIL:
        missing.append("FROM_EMAIL")
    if not config.TO_EMAIL:
        missing.append("TO_EMAIL")

    if missing:
        raise RuntimeError(
            f"Missing required configuration: {', '.join(missing)}"
        )


def test_smtp_connection():
    """Test SMTP connection and authentication."""
    check_config()

    print(f"  Testing SMTP connection to {config.SMTP_HOST}:{config.SMTP_PORT}...",
          file=sys.stderr)

    try:
        if config.SMTP_USE_TLS:
            server = smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=15)
            server.ehlo()
            server.starttls()
            server.ehlo()
        else:
            server = smtplib.SMTP_SSL(config.SMTP_HOST, config.SMTP_PORT, timeout=15)

        server.login(config.SMTP_USER, config.SMTP_PASS)
        server.quit()

        print("  SMTP connection successful!", file=sys.stderr)
        return True

    except smtplib.SMTPAuthenticationError:
        print("  ERROR: SMTP authentication failed. Check SMTP_USER and SMTP_PASS.",
              file=sys.stderr)
        raise
    except (smtplib.SMTPException, OSError) as e:
        print(f"  ERROR: Could not connect to SMTP server: {e}",
              file=sys.stderr)
        raise


def wait_for_config():
    """Called at startup - validates email config is ready."""
    try:
        check_config()
        print("Email configuration loaded.", file=sys.stderr)
        test_smtp_connection()
    except RuntimeError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        print("Please set all required environment variables and restart.",
              file=sys.stderr)
        raise