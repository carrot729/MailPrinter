import json
import os
import sys
import time
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

import requests

import config


class TokenStore:
    def __init__(self):
        self.device_token = None
        self.refresh_token = None
        self.token_expiry = 0

    def load(self):
        if not os.path.exists(config.TOKEN_FILE):
            return False
        try:
            with open(config.TOKEN_FILE) as f:
                data = json.load(f)
            self.device_token = data.get("device_token")
            self.refresh_token = data.get("refresh_token")
            self.token_expiry = data.get("token_expiry", 0)
            return bool(self.device_token)
        except (json.JSONDecodeError, KeyError):
            return False

    def save(self):
        os.makedirs(os.path.dirname(config.TOKEN_FILE), exist_ok=True)
        with open(config.TOKEN_FILE, "w") as f:
            json.dump({
                "device_token": self.device_token,
                "refresh_token": self.refresh_token,
                "token_expiry": self.token_expiry,
            }, f)

    def is_valid(self):
        return self.device_token and time.time() < self.token_expiry - 60

    def needs_refresh(self):
        return (self.device_token
                and self.refresh_token
                and time.time() >= self.token_expiry - 60)


store = TokenStore()


def get_authorization_url():
    params = {
        "response_type": "code",
        "client_id": config.EPSON_CLIENT_ID,
        "redirect_uri": config.REDIRECT_URI,
        "scope": "device",
    }
    query = "&".join(f"{k}={v}" for k, v in params.items())
    return f"{config.EPSON_AUTH_URL}/authorize?{query}"


def exchange_code(code):
    data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": config.REDIRECT_URI,
        "client_id": config.EPSON_CLIENT_ID,
        "client_secret": config.EPSON_CLIENT_SECRET,
    }
    resp = requests.post(f"{config.EPSON_AUTH_URL}/token", data=data)
    resp.raise_for_status()
    result = resp.json()

    store.device_token = result["access_token"]
    store.refresh_token = result.get("refresh_token")
    expires_in = result.get("expires_in", 3600)
    store.token_expiry = time.time() + expires_in
    store.save()
    return result


def refresh_device_token():
    if not store.refresh_token:
        raise RuntimeError("No refresh token available")

    data = {
        "grant_type": "refresh_token",
        "refresh_token": store.refresh_token,
        "client_id": config.EPSON_CLIENT_ID,
        "client_secret": config.EPSON_CLIENT_SECRET,
    }
    resp = requests.post(f"{config.EPSON_AUTH_URL}/token", data=data)
    resp.raise_for_status()
    result = resp.json()

    store.device_token = result["access_token"]
    store.refresh_token = result.get("refresh_token", store.refresh_token)
    expires_in = result.get("expires_in", 3600)
    store.token_expiry = time.time() + expires_in
    store.save()
    return result


def ensure_token():
    if store.is_valid():
        return
    if store.needs_refresh():
        print("Refreshing device token...", file=sys.stderr)
        refresh_device_token()
        return
    raise RuntimeError(
        "No valid token. Run the authorization flow first."
    )


class CallbackHandler(BaseHTTPRequestHandler):
    auth_code = None
    error = None

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/callback":
            params = parse_qs(parsed.query)
            if "code" in params:
                CallbackHandler.auth_code = params["code"][0]
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.end_headers()
                self.wfile.write(
                    b"<html><body><h1>Authorization successful!</h1>"
                    b"<p>You can close this window.</p></body></html>"
                )
            elif "error" in params:
                CallbackHandler.error = params.get(
                    "error_description", params["error"]
                )[0]
                self.send_response(400)
                self.send_header("Content-Type", "text/html")
                self.end_headers()
                self.wfile.write(
                    f"<html><body><h1>Authorization failed</h1>"
                    f"<p>{CallbackHandler.error}</p></body></html>".encode()
                )
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        print(f"  auth-callback: {format % args}", file=sys.stderr)


def run_authorization_flow():
    if not config.EPSON_CLIENT_ID or not config.EPSON_CLIENT_SECRET:
        raise RuntimeError(
            "EPSON_CLIENT_ID and EPSON_CLIENT_SECRET must be set. "
            "Register your application at https://developer.epsonconnect.com"
        )

    auth_url = get_authorization_url()
    print("=" * 60, file=sys.stderr)
    print("EPSON CONNECT AUTHORIZATION REQUIRED", file=sys.stderr)
    print("=" * 60, file=sys.stderr)
    print(f"\nOpen this URL in your browser:\n\n  {auth_url}\n",
          file=sys.stderr)
    print(f"Waiting for callback on port {config.CALLBACK_PORT}...",
          file=sys.stderr)

    server = HTTPServer(
        (config.CALLBACK_HOST, config.CALLBACK_PORT), CallbackHandler
    )
    server.timeout = 300

    while CallbackHandler.auth_code is None and CallbackHandler.error is None:
        server.handle_request()
        if CallbackHandler.auth_code is None and CallbackHandler.error is None:
            print("Still waiting for authorization...", file=sys.stderr)

    server.server_close()

    if CallbackHandler.error:
        raise RuntimeError(f"Authorization failed: {CallbackHandler.error}")

    print("Authorization code received, exchanging for token...",
          file=sys.stderr)
    exchange_code(CallbackHandler.auth_code)
    print("Device token obtained and saved!", file=sys.stderr)


def wait_for_authorization():
    """Called at startup - runs auth flow if no token exists."""
    if store.load() and store.is_valid():
        print("Loaded existing device token.", file=sys.stderr)
        return
    if store.load() and store.needs_refresh():
        try:
            print("Refreshing expired device token...", file=sys.stderr)
            refresh_device_token()
            print("Token refreshed successfully.", file=sys.stderr)
            return
        except Exception as e:
            print(f"Token refresh failed: {e}", file=sys.stderr)

    run_authorization_flow()
