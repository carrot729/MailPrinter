import os
import sys

import requests

import config
from auth import store, ensure_token


def _headers():
    return {
        "Authorization": f"Bearer {store.device_token}",
        "x-api-key": config.EPSON_API_KEY,
    }


def _map_cups_options_to_settings(options_str, copies):
    """Map CUPS IPP options to Epson Connect print settings."""
    settings = {
        "paperSize": config.DEFAULT_PAPER_SIZE,
        "paperType": config.DEFAULT_PAPER_TYPE,
        "borderless": False,
        "printQuality": config.DEFAULT_PRINT_QUALITY,
        "paperSource": config.DEFAULT_PAPER_SOURCE,
        "colorMode": config.DEFAULT_COLOR_MODE,
        "doubleSided": "none",
        "reverseOrder": False,
        "copies": int(copies) if copies else 1,
        "collate": True,
    }

    if not options_str:
        return settings

    opts = {}
    for pair in options_str.split():
        if "=" in pair:
            k, v = pair.split("=", 1)
            opts[k] = v

    # Paper size
    media = opts.get("media", "").lower()
    size_map = {
        "a4": "ps_a4", "a3": "ps_a3", "a5": "ps_a5",
        "letter": "ps_letter", "legal": "ps_legal",
    }
    for key, val in size_map.items():
        if key in media:
            settings["paperSize"] = val
            break

    # Color mode
    color_model = opts.get("ColorModel", "").lower()
    if color_model in ("gray", "grey"):
        settings["colorMode"] = "mono"
    elif color_model == "rgb":
        settings["colorMode"] = "color"

    # Duplex
    sides = opts.get("sides", "").lower()
    if "two-sided-long" in sides:
        settings["doubleSided"] = "long"
    elif "two-sided-short" in sides:
        settings["doubleSided"] = "short"
    else:
        settings["doubleSided"] = "none"

    # Copies
    num_copies = opts.get("Copies")
    if num_copies:
        settings["copies"] = max(1, min(99, int(num_copies)))

    # Print quality
    resolution = opts.get("Resolution", "").lower()
    if "600" in resolution:
        settings["printQuality"] = "high"
    elif "150" in resolution or "draft" in resolution:
        settings["printQuality"] = "draft"
    else:
        settings["printQuality"] = "normal"

    # Paper type
    media_type = opts.get("MediaType", "").lower()
    if "photo" in media_type:
        settings["paperType"] = "pt_photopaper"
    else:
        settings["paperType"] = "pt_plainpaper"

    return settings


def create_print_job(job_name, print_mode, print_settings):
    """Step 1: Create a print job and get jobId + uploadUri."""
    url = f"{config.EPSON_API_BASE}/printing/jobs"
    payload = {
        "jobName": job_name,
        "printMode": print_mode,
        "printSettings": print_settings,
    }

    print(f"  Creating print job: {job_name}", file=sys.stderr)
    resp = requests.post(url, json=payload, headers=_headers())

    if resp.status_code == 401:
        print("  Token expired, attempting refresh...", file=sys.stderr)
        from auth import refresh_device_token
        refresh_device_token()
        resp = requests.post(url, json=payload, headers=_headers())

    resp.raise_for_status()
    data = resp.json()
    print(f"  Job created: id={data['jobId']}", file=sys.stderr)
    return data["jobId"], data["uploadUri"]


def upload_file(upload_uri, file_path):
    """Step 2: Upload the file to the upload URI."""
    ext = os.path.splitext(file_path)[1].lower()
    mime_map = {
        ".pdf": "application/pdf",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
    }
    content_type = mime_map.get(ext, "application/octet-stream")
    file_param = f"1{ext}"

    print(f"  Uploading file: {os.path.basename(file_path)} "
          f"({content_type})", file=sys.stderr)

    with open(file_path, "rb") as f:
        resp = requests.post(
            upload_uri,
            data=f,
            params={"File": file_param},
            headers={"Content-Type": content_type},
        )

    resp.raise_for_status()
    print("  File uploaded successfully.", file=sys.stderr)


def start_print(job_id):
    """Step 3: Trigger printing."""
    url = f"{config.EPSON_API_BASE}/printing/jobs/{job_id}/print"

    print(f"  Starting print for job {job_id}...", file=sys.stderr)
    resp = requests.post(url, headers=_headers())
    resp.raise_for_status()
    print("  Print started!", file=sys.stderr)


def get_job_status(job_id):
    """Get print job status."""
    url = f"{config.EPSON_API_BASE}/printing/jobs/{job_id}"
    resp = requests.get(url, headers=_headers())
    resp.raise_for_status()
    return resp.json()


def submit_print_job(job_name, print_mode, print_settings, file_path):
    """Full print flow: create job -> upload file -> start print."""
    ensure_token()

    job_id, upload_uri = create_print_job(
        job_name, print_mode, print_settings
    )
    upload_file(upload_uri, file_path)
    start_print(job_id)

    return job_id
