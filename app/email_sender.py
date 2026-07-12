import os
import smtplib
import sys
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formatdate, formataddr
from email import encoders

import config


def send_print_email(file_path, title="Print Job", options_str=""):
    """Send a PDF file as an email attachment to the printer's email address.

    Args:
        file_path: Path to the PDF file to send.
        title: Print job title, used as email subject.
        options_str: CUPS options string (included in email body for reference).
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    # Build subject
    subject = f"{config.SUBJECT_PREFIX} {title}"

    # Build email body with print options
    body_lines = [f"Print job: {title}"]
    if options_str:
        body_lines.append(f"\nPrint options: {options_str}")
    body = "\n".join(body_lines)

    # Create message
    msg = MIMEMultipart()
    msg["From"] = formataddr((config.SMTP_USER, config.FROM_EMAIL))
    msg["To"] = config.TO_EMAIL
    msg["Subject"] = subject
    msg["Date"] = formatdate(localtime=True)

    # Attach body text
    msg.attach(MIMEText(body, "plain", "utf-8"))

    # Attach PDF file
    filename = os.path.basename(file_path)
    with open(file_path, "rb") as f:
        attachment = MIMEBase("application", "pdf")
        attachment.set_payload(f.read())

    encoders.encode_base64(attachment)
    attachment.add_header(
        "Content-Disposition",
        "attachment",
        filename=filename,
    )
    msg.attach(attachment)

    # Send via SMTP
    print(f"  Sending email: {subject} -> {config.TO_EMAIL}",
          file=sys.stderr)

    try:
        if config.SMTP_USE_TLS:
            server = smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=30)
            server.ehlo()
            server.starttls()
            server.ehlo()
        else:
            server = smtplib.SMTP_SSL(config.SMTP_HOST, config.SMTP_PORT, timeout=30)

        server.login(config.SMTP_USER, config.SMTP_PASS)
        server.sendmail(config.FROM_EMAIL, config.TO_EMAIL, msg.as_string())
        server.quit()

        print(f"  Email sent successfully!", file=sys.stderr)
        return True

    except smtplib.SMTPAuthenticationError:
        print("  ERROR: SMTP authentication failed.", file=sys.stderr)
        raise
    except smtplib.SMTPRecipientsRefused:
        print(f"  ERROR: Recipient refused: {config.TO_EMAIL}",
              file=sys.stderr)
        raise
    except (smtplib.SMTPException, OSError) as e:
        print(f"  ERROR: Failed to send email: {e}", file=sys.stderr)
        raise