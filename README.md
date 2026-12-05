# Lahore Heritage Guide - RAG Chatbot (Assignment 04)

The University of Lahore | Artificial Intelligence | Section 5J

| Member | Roll No. |
|---|---|
| Faizan Danish | 70171972 |
| Fahad Hadi | 70171997 |
| Soban Anees | 70173109 |

This project extends Assignment 03 into a web chatbot. A question typed on the web page is sent
to the Flask `/ask` API. The question is turned into a vector with all-MiniLM-L6-v2 and the
3 closest chunks are found in the Astra DB collection `course_docs`. The Groq model
`openai/gpt-oss-120b` then writes an answer only from these chunks. The page shows the answer
and the source files.

## System Flow

HTML page → Flask /ask API → question embedding → Astra DB top 3 chunks → Groq LLM → answer
and sources on the HTML page

## Files

| File or folder | Purpose |
|---|---|
| `app.py` | Flask routes: `GET /` shows the page and `POST /ask` returns the answer |
| `rag.py` | Retrieval of the top 3 chunks and answer generation with Groq |
| `ingest.py` | From Assignment 03: loads, splits, encodes and saves the documents |
| `evaluate.py` | From Assignment 03: measures retrieval accuracy |
| `check_access.py` | Extra: tests if Groq, Hugging Face and Astra DB can be reached from the server |
| `show_chunks.py` | Extra: prints the 3 chunks that `retrieve()` returns for a question |
| `timing.py` | Extra: measures the response time of `/ask` (standard library only) |
| `screenshots/` | Extra screenshots of the local tests |
| `templates/index.html` | Chatbot page with HTML, CSS and JavaScript |
| `data/` | The five text files |
| `requirements.txt` | Libraries with exact versions |
| `.env.example` | Template of `.env` with placeholder values |
| `.gitignore` | Files that must not be shared |

The real `.env` file is kept only on the local computer and on the server. It is not uploaded.

## Setup

1. Install the libraries:

   ```
   pip install -r requirements.txt
   ```

2. Create a Groq API key at console.groq.com/keys.
3. Copy `.env.example` to `.env` and fill in the Astra DB endpoint, the Astra DB token and the
   Groq API key.
4. The Astra DB collection `course_docs` must already hold the chunks. If it is empty run:

   ```
   python ingest.py
   ```

## Run Locally

```
python app.py
```

Open http://127.0.0.1:5000 and type a question.

The API can also be called directly:

```
POST /ask
Request:  {"question": "Who built the Badshahi Mosque and when?"}
Response: {"answer": "...", "sources": ["badshahi_mosque.txt"]}
```

An empty question returns the error "Please type a question." with status 400.

## Deployment

The app is made for PythonAnywhere. The WSGI file loads `.env` and imports `app` from
`app.py`. `app.run()` is inside `if __name__ == "__main__":` so the server does not start a
second time.
