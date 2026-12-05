import json
import time
import urllib.error
import urllib.request

URL = "http://127.0.0.1:5000/ask"
QUESTIONS = [
    "Who built the Badshahi Mosque and when?",
    "Which gates of the Walled City are still standing?",
    "How many fountains are in Shalimar Gardens?",
    "What is the capital of France?",
    "",
]


def ask(question):
    body = json.dumps({"question": question}).encode("utf-8")
    request = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"})
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            status, data = response.status, json.loads(response.read())
    except urllib.error.HTTPError as error:
        status, data = error.code, json.loads(error.read())
    return status, time.perf_counter() - start, data


def main():
    times = []
    print(f"{'Question':<52}{'Status':<8}{'Time (s)':<10}Sources")
    print("-" * 100)
    for number, question in enumerate(QUESTIONS):
        status, seconds, data = ask(question)
        if number < 4:
            times.append(seconds)
        sources = ", ".join(data.get("sources", [])) or data.get("error", "-")
        shown = question if question else "(empty question)"
        print(f"{shown:<52}{status:<8}{seconds:<10.2f}{sources}")
    print("-" * 100)
    print(f"Average time of the first four questions: {sum(times) / len(times):.2f} s")


if __name__ == "__main__":
    main()
