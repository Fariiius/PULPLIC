"""Start Cash Compass with a public URL — accessible worldwide."""

import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

PORT = 8000
ROOT = Path(__file__).parent
BACKEND = ROOT / "backend"
TOOLS = ROOT / "tools"
URL_FILE = ROOT / "PUBLIC_URL.txt"
CLOUDFLARED = TOOLS / ("cloudflared.exe" if sys.platform == "win32" else "cloudflared")
CLOUDFLARED_URL = (
    "https://github.com/cloudflare/cloudflared/releases/latest/download/"
    "cloudflared-windows-amd64.exe"
)


def log(msg: str = "") -> None:
    print(msg, flush=True)


def wait_for_server(timeout: float = 30) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{PORT}/api/health", timeout=2)
            return True
        except Exception:
            time.sleep(0.5)
    return False


def start_server() -> subprocess.Popen:
    return subprocess.Popen(
        [
            sys.executable, "-m", "uvicorn", "app:app",
            "--host", "127.0.0.1",
            "--port", str(PORT),
        ],
        cwd=BACKEND,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def ensure_cloudflared() -> Path:
    TOOLS.mkdir(exist_ok=True)
    if CLOUDFLARED.exists():
        return CLOUDFLARED

    log("  Downloading cloudflared (one-time)...")
    if sys.platform == "win32":
        urllib.request.urlretrieve(CLOUDFLARED_URL, CLOUDFLARED)
    else:
        raise SystemExit("Install cloudflared: https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/install-and-setup/installation/")

    return CLOUDFLARED


def run_tunnel(cf: Path) -> None:
    proc = subprocess.Popen(
        [str(cf), "tunnel", "--url", f"http://127.0.0.1:{PORT}"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )

    url_pattern = re.compile(r"https://[a-z0-9-]+\.trycloudflare\.com")
    public_url = None

    for line in proc.stdout:
        line = line.strip()
        if not line:
            continue
        match = url_pattern.search(line)
        if match and not public_url:
            public_url = match.group(0)
            URL_FILE.write_text(public_url + "\n", encoding="utf-8")
            log()
            log("=" * 56)
            log("  CASH COMPASS — LIVE WORLDWIDE")
            log("=" * 56)
            log()
            log("  Public link (share with anyone, anywhere):")
            log(f"    {public_url}")
            log()
            log("  Also saved to: PUBLIC_URL.txt")
            log("  Works on: mobile, desktop, tablet — any country")
            log("  Keep this window OPEN while people use the site")
            log()
            log("  Press Ctrl+C to stop")
            log("=" * 56)
            log()

    proc.wait()


def main() -> None:
    log()
    log("=" * 56)
    log("  Cash Compass — Starting public access...")
    log("=" * 56)

    server = start_server()
    if not wait_for_server():
        server.terminate()
        log()
        log("  ERROR: Port 8000 is busy. Close other Cash Compass windows and retry.")
        raise SystemExit(1)

    cf = ensure_cloudflared()

    log()
    log("  Waiting for public URL...")

    try:
        run_tunnel(cf)
    except KeyboardInterrupt:
        log("\n  Stopping...")
    finally:
        server.terminate()
        server.wait(timeout=5)


if __name__ == "__main__":
    main()
