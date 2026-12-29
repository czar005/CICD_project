"""Check the user journey, including the answer, not just HTTP status."""
import json
import sys
from urllib.error import URLError
from urllib.request import urlopen


def check(base):
    def get(path):
        with urlopen(base + path, timeout=3) as reply:
            return json.load(reply)

    health = get("/healthz")
    print(f"health = {health}", flush=True)
    if health.get("status") != "ok" or not health.get("release"):
        raise ValueError("unexpected health response")
    quote = get("/quote?kg=2")
    print(f"quote = {quote}", flush=True)
    if quote.get("cost_rub") != 260 or quote.get("release") != health["release"]:
        raise ValueError("expected 260 RUB and a consistent release")


if __name__ == "__main__":
    try:
        check(sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:18080")
    except (URLError, OSError, ValueError, AttributeError) as error:
        sys.exit(f"Smoke check failed: {error}")
