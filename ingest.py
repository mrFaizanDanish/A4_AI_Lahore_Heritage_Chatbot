import hashlib
import os
import sys
from pathlib import Path

from astrapy import DataAPIClient
from dotenv import load_dotenv

DATA_DIR = Path(__file__).parent / "data"
COLLECTION_NAME = "course_docs"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIMENSION = 384
CHUNK_SIZE = 150
CHUNK_OVERLAP = 20


def load_model():
    from sentence_transformers import SentenceTransformer
    from huggingface_hub.utils import logging as hf_logging
    from transformers.utils import logging as tf_logging
    hf_logging.set_verbosity_error()
    tf_logging.set_verbosity_error()
    tf_logging.disable_progress_bar()
    return SentenceTransformer(MODEL_NAME)


def get_collection():
    load_dotenv()
    endpoint = os.getenv("ASTRA_DB_API_ENDPOINT")
    token = os.getenv("ASTRA_DB_APPLICATION_TOKEN")
    if not endpoint or not token:
        sys.exit("Error: ASTRA_DB_API_ENDPOINT and ASTRA_DB_APPLICATION_TOKEN "
                 "must be set in the .env file.")

    client = DataAPIClient()
    database = client.get_database(endpoint, token=token)
    return database.get_collection(COLLECTION_NAME)


def check_collection(collection):
    vector_options = collection.options().vector
    if vector_options is None:
        sys.exit(f"Error: collection '{COLLECTION_NAME}' is not a vector collection.")
    if vector_options.dimension != EMBEDDING_DIMENSION:
        sys.exit(f"Error: collection has {vector_options.dimension} dimensions "
                 f"but the model needs {EMBEDDING_DIMENSION}.")
    print(f"Collection '{COLLECTION_NAME}' found: "
          f"{vector_options.dimension} dimensions, {vector_options.metric} similarity.")


def load_documents():
    files = sorted(DATA_DIR.glob("*.txt"))
    if len(files) < 3:
        sys.exit(f"Error: at least 3 text files are needed in {DATA_DIR} "
                 f"but {len(files)} were found.")
    return [(path.name, path.read_text(encoding="utf-8")) for path in files]


def split_into_chunks(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    words = text.split()
    step = chunk_size - overlap
    chunks = []
    for start in range(0, len(words), step):
        end = start + chunk_size
        if len(words) - end <= overlap:
            end = len(words)
        chunks.append(" ".join(words[start:end]))
        if end >= len(words):
            break
    return chunks


def text_hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def main():
    collection = get_collection()
    check_collection(collection)

    print(f"Loading embedding model {MODEL_NAME} ...")
    model = load_model()

    documents = load_documents()
    before = collection.count_documents({}, upper_bound=1000)
    print(f"Records in Astra DB before ingestion: {before}\n")

    inserted = updated = unchanged = deleted = 0

    for file_name, text in documents:
        chunks = split_into_chunks(text)

        existing = {
            doc["_id"]: doc.get("text_hash")
            for doc in collection.find({"source": file_name},
                                       projection={"_id": True, "text_hash": True})
        }

        to_store = []
        for index, chunk in enumerate(chunks):
            chunk_id = f"{Path(file_name).stem}-{index:03d}"
            chunk_hash = text_hash(chunk)
            if existing.get(chunk_id) == chunk_hash:
                unchanged += 1
            else:
                to_store.append((chunk_id, index, chunk, chunk_hash))

        if to_store:
            vectors = model.encode([chunk for _, _, chunk, _ in to_store])
            for (chunk_id, index, chunk, chunk_hash), vector in zip(to_store, vectors):
                record = {
                    "_id": chunk_id,
                    "text": chunk,
                    "source": file_name,
                    "chunk_index": index,
                    "word_count": len(chunk.split()),
                    "text_hash": chunk_hash,
                    "$vector": vector.tolist(),
                }
                collection.replace_one({"_id": chunk_id}, record, upsert=True)
                if chunk_id in existing:
                    updated += 1
                else:
                    inserted += 1

        current_ids = {f"{Path(file_name).stem}-{index:03d}"
                       for index in range(len(chunks))}
        stale_ids = [chunk_id for chunk_id in existing if chunk_id not in current_ids]
        if stale_ids:
            deleted += collection.delete_many({"_id": {"$in": stale_ids}}).deleted_count

        print(f"{file_name}: {len(text.split())} words -> {len(chunks)} chunks")

    after = collection.count_documents({}, upper_bound=1000)
    print("\nIngestion finished")
    print(f"  New chunks inserted : {inserted}")
    print(f"  Changed chunks      : {updated}")
    print(f"  Unchanged (skipped) : {unchanged}")
    print(f"  Old chunks deleted  : {deleted}")
    print(f"  Records before/after: {before} -> {after}")


if __name__ == "__main__":
    main()
