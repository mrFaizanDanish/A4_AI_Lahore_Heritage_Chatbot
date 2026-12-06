import os
import sys
import textwrap

from dotenv import load_dotenv
from groq import Groq

from embedding import load_embedder
from ingest import get_collection

TOP_K = 3
GROQ_MODEL = "openai/gpt-oss-120b"
NOT_AVAILABLE = "This information is not available in the Lahore Heritage Guide documents."

SYSTEM_PROMPT = (
    "You are the Lahore Heritage Guide assistant. "
    "Answer the question using only the context given by the user. "
    "Do not use any outside knowledge. "
    f"If the context does not contain the answer, reply exactly: {NOT_AVAILABLE} "
    "Write a short and clear answer in simple English as plain text without Markdown."
)

_model = None
_collection = None
_groq_client = None


def get_model():
    global _model
    if _model is None:
        _model = load_embedder()
    return _model


def get_documents():
    global _collection
    if _collection is None:
        _collection = get_collection()
    return _collection


def get_groq_client():
    global _groq_client
    if _groq_client is None:
        load_dotenv()
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError("GROQ_API_KEY must be set in the .env file.")
        _groq_client = Groq(api_key=api_key)
    return _groq_client


def collection_is_empty():
    return get_documents().count_documents({}, upper_bound=1000) == 0


def retrieve(question, top_k=TOP_K):
    question_vector = get_model().encode(question).tolist()
    cursor = get_documents().find(
        {},
        sort={"$vector": question_vector},
        limit=top_k,
        projection={"text": True, "source": True, "chunk_index": True},
        include_similarity=True,
    )
    return [
        {
            "text": doc["text"],
            "source": doc["source"],
            "chunk_index": doc.get("chunk_index"),
            "similarity": doc["$similarity"],
        }
        for doc in cursor
    ]


def build_prompt(question, chunks):
    context = "\n\n".join(
        f"[{number}] Source: {chunk['source']}\n{chunk['text']}"
        for number, chunk in enumerate(chunks, start=1)
    )
    return f"Context:\n{context}\n\nQuestion: {question}"


def generate_answer(question, chunks):
    response = get_groq_client().chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_prompt(question, chunks)},
        ],
        temperature=0.2,
        reasoning_effort="low",
        max_completion_tokens=1024,
    )
    return (response.choices[0].message.content or "").strip()


def answer_question(question):
    chunks = retrieve(question)
    if not chunks:
        return {"answer": NOT_AVAILABLE, "sources": [], "chunks": []}
    answer = generate_answer(question, chunks) or NOT_AVAILABLE
    if NOT_AVAILABLE in answer:
        sources = []
    else:
        sources = list(dict.fromkeys(chunk["source"] for chunk in chunks))
    return {"answer": answer, "sources": sources, "chunks": chunks}


def print_result(question, result):
    print("=" * 80)
    print(f"Question: {question}")
    print("=" * 80)
    print(textwrap.fill(result["answer"], width=80))
    print(f"\nSources: {', '.join(result['sources']) or 'none'}")
    print("\nRetrieved chunks:")
    for rank, chunk in enumerate(result["chunks"], start=1):
        print(f"  {rank}. {chunk['source']} | Chunk: {chunk['chunk_index']} "
              f"| Similarity: {chunk['similarity']:.4f}")
    print()


def main():
    if collection_is_empty():
        sys.exit("The collection is empty. Run python ingest.py first.")

    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:]).strip()
        print_result(question, answer_question(question))
        return

    print("Lahore Heritage Guide - chatbot test. Type 'exit' to quit.")
    while True:
        question = input("\nAsk a question: ").strip()
        if question.lower() in ("exit", "quit"):
            break
        if not question:
            print("Please type a question.")
            continue
        print_result(question, answer_question(question))


if __name__ == "__main__":
    main()
