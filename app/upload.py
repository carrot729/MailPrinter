#!/usr/bin/env python3
"""
Called by the CUPS backend to process a print job.
Converts PostScript to PDF and submits to Epson Connect.
"""

import os
import subprocess
import sys

import config
from epson_api import submit_print_job, _map_cups_options_to_settings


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


def detect_print_mode(file_path):
    """Detect print mode based on file content/type."""
    ext = os.path.splitext(file_path)[1].lower()
    if ext in (".jpg", ".jpeg", ".png"):
        return "photo"
    return config.DEFAULT_PRINT_MODE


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

    # Build print settings from CUPS options
    print_settings = _map_cups_options_to_settings(options, copies)
    print_mode = detect_print_mode(ps_file)

    # Truncate title to 256 chars (Epson API limit)
    job_name = title[:256] if title else f"job_{job_id}"

    try:
        result_job_id = submit_print_job(
            job_name, print_mode, print_settings, pdf_file
        )
        print(f"Job {job_id} submitted to Epson Connect as {result_job_id}",
              file=sys.stderr)
    except Exception as e:
        print(f"Failed to submit to Epson Connect: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        # Clean up converted PDF if we created it
        if pdf_file != ps_file and os.path.exists(pdf_file):
            os.remove(pdf_file)


if __name__ == "__main__":
    main()
