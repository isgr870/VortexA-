#!/usr/bin/env python3
"""
VortexA — one entry point for phone, laptop, and desktop lab.
No Termux-specific paths. Works anywhere Python 3.10+ runs.

  python launch_vortexa.py
  # or after chmod +x: ./launch_vortexa.py
"""
from __future__ import annotations
import os, sys, time, socket, threading, webbrowser, subprocess
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

HOST = os.environ.get("VORTEXA_HOST", "127.0.0.1")
WS_PORT = int(os.environ.get("VORTEXA_PORT", "8766"))
HTTP_PORT = int(os.environ.get("HTTP_PORT", "8080"))
NO_BROWSER = os.environ.get("VORTEXA_NO_BROWSER", "").lower() in ("1", "true", "yes")

def version() -> str:
    try:
        return (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    except Exception:
        return "dev"

def port_free(host: str, port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind((host, port))
            return True
        except OSError:
            return False

class RootHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)
    def log_message(self, fmt, *args):
        pass  # quiet for labs

def main() -> int:
    if not (ROOT / "index.html").exists():
        print("ERROR: index.html missing — incomplete install at", ROOT)
        return 1
    if not (ROOT / "server.py").exists():
        print("ERROR: server.py missing — incomplete install at", ROOT)
        return 1

    ver = version()
    if not port_free(HOST, WS_PORT):
        print(f"WARN: port {WS_PORT} in use — stop other VortexA instances or set VORTEXA_PORT")
    if not port_free(HOST, HTTP_PORT):
        print(f"WARN: port {HTTP_PORT} in use — set HTTP_PORT to another value")

    httpd = ThreadingHTTPServer((HOST, HTTP_PORT), RootHandler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    vq = ver.replace(".", "")
    url = f"http://{HOST}:{HTTP_PORT}/?v={vq}"
    print(f"VortexA Studio v{ver}")
    print(f"  UI  → {url}")
    print(f"  WS  → ws://{HOST}:{WS_PORT}")
    print("  Stop → Ctrl+C")
    print("  Offline-first · local-only by default · MIT")

    if not NO_BROWSER:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()

    os.environ.setdefault("VORTEXA_HOST", HOST)
    os.environ.setdefault("VORTEXA_PORT", str(WS_PORT))
    try:
        import asyncio
        import server as vortexa_server
        asyncio.run(vortexa_server.main())
    except KeyboardInterrupt:
        print("\nVortexA stopped.")
    finally:
        try:
            httpd.shutdown()
        except Exception:
            pass
    return 0

if __name__ == "__main__":
    sys.exit(main())
