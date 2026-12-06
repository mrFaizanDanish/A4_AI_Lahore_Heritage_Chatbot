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
| `README.md` | Setup and usage guide |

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

## Results

The three test questions gave these answers on the page:

| Question | Answer shown on the page | Source file |
|---|---|---|
| Who built the Badshahi Mosque and when? | Built by the Mughal emperor Aurangzeb. Construction started in 1671 and finished in about 1673. | `badshahi_mosque.txt` |
| Which gates of the Walled City are still standing? | Bhati Gate, Delhi Gate, Kashmiri Gate, Lohari Gate, Roshnai Gate and Sheranwala Gate | `walled_city.txt` |
| How many fountains are in Shalimar Gardens? | More than 400 fountains | `shalimar_gardens.txt` |

- The unrelated question "What is the capital of France?" got the answer "This information is
  not available in the Lahore Heritage Guide documents." with no sources.
- An empty question is rejected with status 400 and the message "Please type a question."
- The average response time of the first four questions was 1.03 seconds (measured
  with `timing.py` on the running server).

## Deployment

The app is made for PythonAnywhere. The WSGI file loads `.env` and imports `app` from
`app.py`. `app.run()` is inside `if __name__ == "__main__":` so the server does not start a
second time.

Public URL: https://70171972.pythonanywhere.com. On the free PythonAnywhere plan the app cannot answer because the proxy blocks Astra DB (403 Forbidden) and PyTorch is larger than the 512 MiB disk limit. The working local demo and the error evidence are in the report.

## Screenshots

- `screenshots/fig_a4_answer1_badshahi.png`: Answer to "Who built the Badshahi Mosque and when?" with its source
- `screenshots/fig_a4_answer2_walled_city.png`: Answer to "Which gates of the Walled City are still standing?" with its source
- `screenshots/fig_a4_answer3_shalimar.png`: Answer to "How many fountains are in Shalimar Gardens?" with its source
- `screenshots/fig_a4_direct_ask_calls.png`: Direct calls to `/ask` from PowerShell: a valid question and an empty question
- `screenshots/fig_a4_empty_question.png`: Empty question rejected on the page
- `screenshots/fig_a4_groq_keys.png`: API key on the Groq console (key hidden)
- `screenshots/fig_a4_grounding_badshahi.png`: Source sentence of answer 1 selected in `badshahi_mosque.txt`
- `screenshots/fig_a4_grounding_shalimar.png`: Source sentence of answer 3 selected in `shalimar_gardens.txt`
- `screenshots/fig_a4_grounding_walled_city.png`: Source sentence of answer 2 selected in `walled_city.txt`
- `screenshots/fig_a4_loading.png`: Loading message with the Ask button disabled
- `screenshots/fig_a4_network_error.png`: Error message on the page when the Flask server is stopped
- `screenshots/fig_a4_pa_system_site_packages.png`: Second PythonAnywhere attempt with system packages and `check_access.py`
- `screenshots/fig_a4_page_start.png`: Chatbot page before a question is asked
- `screenshots/fig_a4_project_tree.png`: Files and folders of the project
- `screenshots/fig_a4_response_times.png`: Output of `timing.py` on the running server
- `screenshots/fig_a4_retrieved_chunks.png`: The 3 chunks returned by `retrieve()` (output of `show_chunks.py`)
- `screenshots/fig_a4_server_log.png`: Server log of `python app.py` during the tests
- `screenshots/fig_a4_unrelated_question.png`: Answer to the unrelated question with no sources
