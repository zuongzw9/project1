"""Read-only smoke check for the loopback VPS deployment."""
import json
import os
from urllib.error import HTTPError
from urllib.request import urlopen


def read(path):
    with urlopen("http://127.0.0.1:" + os.getenv("PORTAL_PORT", "8080") + path, timeout=8) as response:
        return response.read()


def check():
    if b'id="root"' not in read("/"):
        raise SystemExit("Dashboard missing")
    health = json.loads(read("/health"))
    for service in ("mongodb", "redis"):
        if health["services"].get(service) != "connected":
            raise SystemExit(service + " unavailable")
    try:
        read("/api/v1/events?room=test&live=test")
    except HTTPError as exc:
        if exc.code not in (401, 503):
            raise
        print("Anonymous event access denied:", exc.code)
    else:
        raise SystemExit("Private event endpoint exposed")
    state = json.loads(read("/api/v1/live"))
    print("Portal ready. Source:", state.get("error") or "last update " + str(state.get("updated")))


if __name__ == "__main__":
    check()
