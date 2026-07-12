#!/usr/bin/env python3
"""
Called by the CUPS backend to process a print job.
Converts PostScript to PDF and sends via email to the printer.
"""

import os
import subprocess
import sys

import config
from email_sender import send_print_email


def convert_ps_to_pdf(ps_path, pdf_path):
    """Convert PostScript to PDF using ghostscript."""
    cmd = [
        "gs",
        "-q",
        "-dNOPAUSE",
        "-dBATCH",
        "-dSAFER",
        "-sDEVICE=pdfwrite",
        "-dCompatibilityLevel=1.5",
        "-dPDFSETTINGS=/prepress",
        f"-sOutputFile={pdf_path}",
        ps_path,
    ]
    print(f"  Converting PS to PDF: {os.path.basename(ps_path)}",
          file=sys.stderr)
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  ghostscript error: {result.stderr}", file=sys.stderr)
        raise RuntimeError(f"ghostscript failed: {result.stderr}")
    print(f"  PDF created: {os.path.basename(pdf_path)}", file=sys.stderr)


def main():
    job_id = os.environ.get("EPSON_JOB_ID", "unknown")
    user = os.environ.get("EPSON_USER", "unknown")
    title = os.environ.get("EPSON_TITLE", "Untitled")
    copies = os.environ.get("EPSON_COPIES", "1")
    options = os.environ.get("EPSON_OPTIONS", "")
    ps_file = os.environ.get("EPSON_PS_FILE", "")

    if not ps_file or not os.path.exists(ps_file):
        print("Error: No print data file specified.", file=sys.stderr)
        sys.exit(1)

    print(f"Processing job {job_id}: {title} by {user}", file=sys.stderr)

    # Check if file is already PDF
    ext = os.path.splitext(ps_file)[1].lower()
    if ext == ".pdf":
        pdf_file = ps_file
    else:
        # Convert PostScript to PDF
        pdf_file = ps_file.rsplit(".", 1)[0] + ".pdf"
        try:
            convert_ps_to_pdf(ps_file, pdf_file)
        except RuntimeError as e:
            print(f"Failed to convert: {e}", file=sys.stderr)
            sys.exit(1)

    # Build a descriptive title
    job_name = title[:256] if title else f"MailPrinter_job_{job_id}"
    copies_info = f" x{copies}" if copies and copies != "1" else ""
    if copies_info:
        job_name = f"{job_name}{copies_info}"

    try:
        send_print_email(pdf_file, title=job_name, options_str=options)
        print(f"Job {job_id} sent via email to {config.TO_EMAIL}",
              file=sys.stderr)
    except Exception as e:
        print(f"Failed to send email: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        # Clean up converted PDF if we created it
        if pdf_file != ps_file and os.path.exists(pdf_file):
            os.remove(pdf_file)


if __name__ == "__main__":
    main()