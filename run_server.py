"""Start Cash Compass — accessible from any device on your network."""

import socket
import subprocess
import sys
from pathlib import Path

PORT = 8000
APP_NAME = "Cash Compass"


def get_network_ips() -> list[str]:
    ips: set[str] = set()
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            ips.add(s.getsockname()[0])
    except OSError:
        pass

    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if not ip.startswith("127."):
                ips.add(ip)
    except OSError:
        pass

    return sorted(ips)


def try_open_firewall() -> bool:
    if sys.platform != "win32":
        return False
    try:
        check = subprocess.run(
            [
                "netsh", "advfirewall", "firewall", "show", "rule",
                f"name={APP_NAME} Port {PORT}",
            ],
            capture_output=True,
            text=True,
        )
        if "No rules" not in check.stdout and check.returncode == 0:
            return True

        result = subprocess.run(
            [
                "netsh", "advfirewall", "firewall", "add", "rule",
                f"name={APP_NAME} Port {PORT}",
                "dir=in", "action=allow", "protocol=TCP", f"localport={PORT}",
            ],
            capture_output=True,
            text=True,
        )
        return result.returncode == 0
    except Exception:
        return False


def main() -> None:
    backend = Path(__file__).parent / "backend"
    ips = get_network_ips()
    firewall_ok = try_open_firewall()

    print()
    print("=" * 52)
    print(f"  {APP_NAME} — Financial Advisor")
    print("=" * 52)
    print()
    print("  Open from THIS computer:")
    print(f"    http://localhost:{PORT}")
    print(f"    http://127.0.0.1:{PORT}")
    print()
    print("  Open from PHONE / TABLET / other PC (same WiFi):")
    if ips:
        for ip in ips:
            print(f"    http://{ip}:{PORT}")
    else:
        print("    (Could not detect IP — check ipconfig)")
    print()
    print("  Tips:")
    print("  • Phone and PC must be on the same WiFi network")
    print("  • On mobile: Add to Home Screen for app-like experience")
    if sys.platform == "win32":
        if firewall_ok:
            print("  • Windows Firewall: port allowed")
        else:
            print("  • If other devices cannot connect, run start.bat as Administrator")
    print()
    print("  Press Ctrl+C to stop the server")
    print("=" * 52)
    print()

    subprocess.run(
        [
            sys.executable, "-m", "uvicorn", "app:app",
            "--host", "0.0.0.0",
            "--port", str(PORT),
            "--reload",
        ],
        cwd=backend,
    )


if __name__ == "__main__":
    main()
