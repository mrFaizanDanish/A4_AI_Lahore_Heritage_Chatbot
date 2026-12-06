import json
import textwrap
import urllib.error
import urllib.request

from dotenv import dotenv_values

TOKEN = dotenv_values(".env").get("HF_TOKEN", "")
CHECKS = [
    ("Inference API (embedding)",
     "https://router.huggingface.co/hf-inference/models/sentence-transformers/all-MiniLM-L6-v2/pipeline/feature-extraction",
     {"inputs": "Who built the Badshahi Mosque and when?"}),
    ("Docker Space (free CPU)",
     "https://huggingface.co/api/repos/create",
     {"type": "space", "name": "lahore-heritage-chatbot", "sdk": "docker", "private": False}),
]


def post(url, body):
    request = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={
        "Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json",
        "User-Agent": "check-hf-free/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return response.status, "OK"
    except urllib.error.HTTPError as error:
        text = error.read().decode("utf-8", errors="replace")
        try:
            text = json.loads(text).get("error", text)
        except ValueError:
            pass
        return error.code, " ".join(text.split())


def main():
    print("Hugging Face free plan check")
    print("-" * 100)
    for name, url, body in CHECKS:
        status, message = post(url, body)
        print(f"{name:<28}HTTP {status}")
        print(textwrap.indent(textwrap.fill(message, width=96), " " * 4))
    print("-" * 100)


if __name__ == "__main__":
    main()
