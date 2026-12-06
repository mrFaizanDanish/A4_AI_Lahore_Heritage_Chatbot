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

**Live chatbot (Render free plan):** https://lahore-heritage-chatbot.onrender.com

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
| `embedding.py` | Extra: runs all-MiniLM-L6-v2 with ONNX Runtime for the Render server (no PyTorch) |
| `check_hf_free.py` | Extra: checks if the Hugging Face Inference API and Docker Spaces are free |
| `screenshots/` | Extra screenshots of the local tests |
| `templates/index.html` | Chatbot page with HTML, CSS and JavaScript |
| `data/` | The five text files |
| `requirements.txt` | Libraries with exact versions |
| `requirements-server.txt` | Libraries for the Render server without PyTorch |
| `.python-version` | Python version 3.13 for Render |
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

### Why it does not run on PythonAnywhere

The app was first deployed at https://70171972.pythonanywhere.com. The page opens but no question
can be answered:

| Problem on PythonAnywhere (free plan) | Result |
|---|---|
| PyTorch (554.6 MB) is larger than the 512 MiB disk limit | Solved with the system PyTorch 2.3.1 and sentence-transformers 3.3.1 |
| The Hugging Face file server `us.aws.cdn.hf.co` is not on the allowlist | Solved by copying the model files to the server |
| The Astra DB endpoint is not on the allowlist (Tunnel connection failed: 403 Forbidden) | Not solvable on the free plan, so the app cannot read the chunks |

A free account can only reach websites on the PythonAnywhere allowlist. Astra DB is required by the
assignment, so the chatbot was deployed on Render as a solution.

### Render (working)

The Hugging Face Inference API and Docker Spaces need payment (HTTP 402, see `check_hf_free.py`).
The free Render instance has only 512 MB RAM, so the embedding runs with ONNX Runtime
(`embedding.py`) instead of PyTorch. It uses the `onnx/model.onnx` file of the same
all-MiniLM-L6-v2 model and gives identical vectors (cosine similarity 1.0000000).

| Setting | Value |
|---|---|
| Build command | `pip install -r requirements-server.txt` |
| Start command | `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --timeout 120` |
| Plan | Free (0.1 CPU, 512 MB RAM) |
| Environment variables | `EMBEDDING_BACKEND=onnx`, `ASTRA_DB_API_ENDPOINT`, `ASTRA_DB_APPLICATION_TOKEN`, `GROQ_API_KEY` |

Limitations of the free Render deployment:

- The service sleeps after 15 minutes without visits. The next visit takes about one minute and the
  first question after a start takes about 16 seconds because the model is loaded again.
- 0.1 CPU and 512 MB RAM with one worker, so questions are answered one after another.
- 750 free instance hours per month. No persistent disk, SSH or scaling.
- A card check (temporary 1 USD authorization, not charged) was needed to create the free service.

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
- `screenshots/fig_a4_pa_embedding_works.png`: Third PythonAnywhere attempt: the embedding model works but Astra DB is blocked
- `screenshots/fig_a4_pa_site_astra_blocked.png`: Live PythonAnywhere page: the answer fails at Astra DB
- `screenshots/fig_a4_hf_not_free.png`: Output of `check_hf_free.py`: the Hugging Face API and Docker Spaces need payment
- `screenshots/fig_a4_render_deploy_log.png`: Render deploy log: build successful and the service is live
- `screenshots/fig_a4_render_answer1_badshahi.png`: Live Render app: Badshahi Mosque answer
- `screenshots/fig_a4_render_answer2_walled_city.png`: Live Render app: Walled City answer
- `screenshots/fig_a4_render_answer3_shalimar.png`: Live Render app: Shalimar Gardens answer
- `screenshots/fig_a4_render_unrelated.png`: Live Render app: unrelated question with no sources
- `screenshots/fig_a4_project_tree.png`: Files and folders of the project
- `screenshots/fig_a4_response_times.png`: Output of `timing.py` on the running server
- `screenshots/fig_a4_retrieved_chunks.png`: The 3 chunks returned by `retrieve()` (output of `show_chunks.py`)
- `screenshots/fig_a4_server_log.png`: Server log of `python app.py` during the tests
- `screenshots/fig_a4_unrelated_question.png`: Answer to the unrelated question with no sources
