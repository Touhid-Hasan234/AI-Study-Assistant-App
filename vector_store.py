"""Embeddings, persistent storage (ChromaDB) and similarity search."""
import os
import uuid

import chromadb

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "chroma")
COLLECTION_NAME = "study_material"
BATCH_SIZE = 100

_chroma = chromadb.PersistentClient(path=DB_PATH)


def get_collection():
    return _chroma.get_or_create_collection(name=COLLECTION_NAME)


def count():
    return get_collection().count()


def list_sources():
    """Names of all PDFs stored in the database."""
    data = get_collection().get(include=["metadatas"])
    return sorted({m["source"] for m in data["metadatas"] if m and "source" in m})


def delete_source(source):
    get_collection().delete(where={"source": source})


def clear_all():
    _chroma.delete_collection(COLLECTION_NAME)


def add_documents(chunks, source):
    """Store chunks of one PDF. Re-uploading the same file replaces old data."""
    if not chunks:
        return 0

    collection = get_collection()
    collection.delete(where={"source": source})

    for start in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[start:start + BATCH_SIZE]
        collection.add(
            ids=[str(uuid.uuid4()) for _ in batch],
            documents=batch,
            metadatas=[{"source": source} for _ in batch],
        )
    return len(chunks)


def search_documents(query, n_results=4, source=None):
    """Return the most relevant chunks (optionally from one PDF only)."""
    collection = get_collection()
    total = collection.count()
    if total == 0:
        return []

    kwargs = {
        "query_texts": [query],
        "n_results": min(n_results, total),
    }
    if source:
        kwargs["where"] = {"source": source}

    results = collection.query(**kwargs)
    return results.get("documents", [[]])[0]