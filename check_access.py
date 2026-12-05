import os
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlparse


def read_env(path):
    values = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                key, value = line.split("=", 1)
                values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def check(name, url, shown_host=None):
    host = shown_host or urlparse(url).hostname
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "check-access/1.0"})
        with urllib.request.urlopen(request, timeout=20) as response:
            result = f"reachable (HTTP {response.status})"
    except urllib.error.HTTPError as error:
        if error.code == 403 and "proxy" in str(error.headers).lower():
            result = "BLOCKED by the proxy (HTTP 403)"
        else:
            result = f"reachable (HTTP {error.code})"
    except Exception as error:
        result = f"BLOCKED or failed: {type(error).__name__}: {str(error)[:120]}"
    print(f"{name:<14}{host:<45}{result}")


def main():
    env = read_env(Path(__file__).parent / ".env")
    endpoint = env.get("ASTRA_DB_API_ENDPOINT", "")
    astra_host = urlparse(endpoint).hostname if endpoint else None

    print("Outbound access check")
    print("-" * 95)
    check("Groq", "https://api.groq.com/openai/v1/models")
    check("Hugging Face", "https://huggingface.co/api/models/sentence-transformers/all-MiniLM-L6-v2")
    if astra_host:
        check("Astra DB", f"https://{astra_host}/", "endpoint from .env (hidden)")
    else:
        print("Astra DB      ASTRA_DB_API_ENDPOINT is missing in .env")
    print("-" * 95)
    print("HTTPS proxy   :", "set" if os.getenv("https_proxy") or os.getenv("HTTPS_PROXY") else "not set")


if __name__ == "__main__":
    main()
