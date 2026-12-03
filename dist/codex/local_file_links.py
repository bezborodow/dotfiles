#!/usr/bin/env python3
"""Issue click-to-open links through a local stdio MCP connection."""

import argparse
from dataclasses import dataclass
from fnmatch import fnmatchcase
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from secrets import compare_digest, token_urlsafe
import stat
import subprocess
import sys
from threading import Lock, Thread
from time import monotonic
import tomllib
from urllib.parse import parse_qs


PROTOCOL_VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
LINK_LIFETIME = 600
MAX_PENDING_LINKS = 128
TOOL = {
    "name": "make_open_link",
    "description": (
        "Create a link to a local confirmation page for an allowed document or media file. "
        "Present the returned URL as a Markdown link for the user to click. "
        "Only the confirmation button opens the file in the desktop's default application."
    ),
    "inputSchema": {
        "type": "object",
        "properties": {"path": {"type": "string", "description": "Absolute local file path."}},
        "required": ["path"],
        "additionalProperties": False,
    },
}


def file_identity(path):
    metadata = path.stat()
    if not stat.S_ISREG(metadata.st_mode):
        raise ValueError("The path must resolve to a regular file.")
    return (metadata.st_dev, metadata.st_ino, metadata.st_size,
            metadata.st_mtime_ns, metadata.st_ctime_ns)


def validate_file(raw_path, allowlist):
    path = Path(raw_path)
    if not path.is_absolute():
        raise ValueError("Specify an absolute local file path.")
    path = path.resolve(strict=True)
    identity = file_identity(path)
    try:
        result = subprocess.run(
            ["file", "--brief", "--mime-type", "--", str(path)],
            capture_output=True, text=True, check=True, timeout=5,
        )
    except FileNotFoundError:
        raise ValueError("Install the 'file' command to detect file types.") from None
    except subprocess.SubprocessError:
        raise ValueError("Could not detect the file type.") from None
    if not any(fnmatchcase(path.name.lower(), pattern.lower())
               for pattern in allowlist.get(result.stdout.strip(), ())):
        raise ValueError("The file type and filename must match the local allowlist.")
    if identity != file_identity(path):
        raise ValueError("The file changed during validation.")
    return path, identity


def open_in_desktop(path):
    try:
        opener = subprocess.Popen(
            ["xdg-open", str(path)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, start_new_session=True,
        )
    except FileNotFoundError:
        raise ValueError("Install xdg-utils to open files in the desktop session.") from None
    try:
        status = opener.wait(timeout=1)
    except subprocess.TimeoutExpired:
        # Some desktop handlers keep the opener alive until the application closes.
        Thread(target=opener.wait, daemon=True).start()
    else:
        if status != 0:
            raise ValueError(f"The desktop opener failed with exit status {status}.")


@dataclass(frozen=True)
class OpenLink:
    path: Path
    identity: tuple
    expires: float
    confirmation: str


class LinkServer(ThreadingHTTPServer):
    def __init__(self, allowlist):
        super().__init__(("127.0.0.1", 0), LinkPage)
        self.host = f"127.0.0.1:{self.server_port}"
        self.origin = f"http://{self.host}"
        self.allowlist = allowlist
        self.links = {}
        self.lock = Lock()

    def make_link(self, raw_path):
        path, identity = validate_file(raw_path, self.allowlist)
        token = token_urlsafe(24)
        now = monotonic()
        with self.lock:
            self.links = {key: link for key, link in self.links.items() if link.expires > now}
            if len(self.links) >= MAX_PENDING_LINKS:
                raise ValueError("Use an existing link or wait for it to expire.")
            self.links[token] = OpenLink(path, identity, now + LINK_LIFETIME, token_urlsafe(24))
        return {"url": f"{self.origin}/open/{token}", "filename": path.name}


class LinkPage(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Keep single-use links out of request logs.
        pass

    def address(self):
        if self.headers.get("Host") != self.server.host or not self.path.startswith("/open/"):
            return None
        return self.path.removeprefix("/open/")

    def page(self, status, title, body=""):
        payload = (f"<!doctype html><html lang='en'><meta charset='utf-8'>"
                   f"<title>{escape(title)}</title><h1>{escape(title)}</h1>{body}</html>")
        payload = payload.encode(errors="replace")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header("Content-Security-Policy", "default-src 'none'; form-action 'self'; "
                         "frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        with self.server.lock:
            link = self.server.links.get(self.address())
        if link is None or link.expires <= monotonic():
            self.page(404, "This link has expired or has already been used.")
            return
        self.page(200, "Open Local File", f"<p>{escape(link.path.name)}</p>"
                  f"<form method='post'><input type='hidden' name='confirmation' "
                  f"value='{link.confirmation}'><button>Open in Default App</button></form>")

    def do_POST(self):
        token = self.address()
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if (token is None or self.headers.get("Origin") != self.server.origin
                    or not 0 < size <= 128):
                raise ValueError
            self.connection.settimeout(3)
            form = parse_qs(self.rfile.read(size).decode("ascii"))
            confirmation = form.get("confirmation", [""])[0].encode("ascii")
        except (UnicodeError, ValueError, OSError):
            self.page(403, "Open the link in your browser and use the confirmation button.")
            return

        with self.server.lock:
            link = self.server.links.get(token)
            if (link is None or link.expires <= monotonic()
                    or not compare_digest(confirmation, link.confirmation.encode("ascii"))):
                link = None
            else:
                del self.server.links[token]
        if link is None:
            self.page(404, "This confirmation is invalid or has expired.")
            return

        try:
            path, identity = validate_file(link.path, self.server.allowlist)
            if path != link.path or identity != link.identity:
                raise ValueError("The file changed. Ask Codex for a new link.")
            open_in_desktop(path)
        except (OSError, ValueError, RuntimeError) as error:
            self.page(409, "Could Not Open File", f"<p>{escape(str(error))}</p>")
            return
        self.page(200, "Open Request Sent", f"<p>{escape(path.name)}</p>")


def rpc_reply(server, request):
    if not isinstance(request, dict) or request.get("jsonrpc") != "2.0":
        return {"id": None, "error": {"code": -32600, "message": "Invalid request"}}
    if "id" not in request:
        return None
    reply = {"id": request["id"]}
    params = request.get("params", {})
    if not isinstance(params, dict):
        return reply | {"error": {"code": -32602, "message": "Invalid parameters"}}
    match request.get("method"):
        case "initialize":
            version = params.get("protocolVersion")
            result = {
                "protocolVersion": version if version in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0],
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "local_file_links", "version": "1.0.0"},
            }
        case "ping":
            result = {}
        case "tools/list":
            result = {"tools": [TOOL]}
        case "tools/call":
            arguments = params.get("arguments")
            if params.get("name") != TOOL["name"] or not isinstance(arguments, dict):
                return reply | {"error": {"code": -32602, "message": "Invalid tool call"}}
            if set(arguments) != {"path"} or not isinstance(arguments["path"], str):
                return reply | {"error": {"code": -32602, "message": "Supply a file path"}}
            try:
                link = server.make_link(arguments["path"])
            except (OSError, ValueError, RuntimeError) as error:
                result = {"isError": True, "content": [{"type": "text", "text": str(error)}]}
            else:
                result = {"content": [{"type": "text", "text": json.dumps(link)}]}
        case _:
            return reply | {"error": {"code": -32601, "message": "Method not found"}}
    return reply | {"result": result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allowlist", type=Path, required=True)
    options = parser.parse_args()
    try:
        policy = options.allowlist.open("rb")
    except FileNotFoundError:
        policy = Path(__file__).resolve().with_name("local_file_types.toml").open("rb")
    with policy:
        allowlist = tomllib.load(policy)
    if any(not isinstance(patterns, list) or any(not isinstance(pattern, str) for pattern in patterns)
           for patterns in allowlist.values()):
        parser.error("Each allowlist entry must map a MIME type to a list of filename patterns.")

    with LinkServer(allowlist) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        for line in sys.stdin.buffer:
            try:
                reply = rpc_reply(server, json.loads(line))
            except (ValueError, UnicodeError):
                reply = {"id": None, "error": {"code": -32700, "message": "Parse error"}}
            if reply is not None:
                print(json.dumps({"jsonrpc": "2.0"} | reply), flush=True)


if __name__ == "__main__":
    main()
