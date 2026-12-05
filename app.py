from flask import Flask, jsonify, render_template, request
from groq import APIConnectionError, APIStatusError, RateLimitError

from rag import answer_question

MAX_QUESTION_LENGTH = 500

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/ask")
def ask():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "The request must be JSON with a question."}), 400

    question = data.get("question")
    if not isinstance(question, str) or not question.strip():
        return jsonify({"error": "Please type a question."}), 400

    question = question.strip()
    if len(question) > MAX_QUESTION_LENGTH:
        return jsonify({"error": f"The question must be at most {MAX_QUESTION_LENGTH} characters."}), 400

    try:
        result = answer_question(question)
    except RateLimitError:
        app.logger.exception("Groq rate limit")
        return jsonify({"error": "Too many requests. Please wait a moment and try again."}), 429
    except (APIConnectionError, APIStatusError):
        app.logger.exception("Groq API error")
        return jsonify({"error": "The language model is not reachable. Please try again later."}), 502
    except Exception:
        app.logger.exception("Answer failed")
        return jsonify({"error": "The answer could not be generated. Please try again later."}), 500

    return jsonify({"answer": result["answer"], "sources": result["sources"]})


if __name__ == "__main__":
    app.run()
