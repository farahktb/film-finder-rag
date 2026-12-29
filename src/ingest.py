"""Stage 2: chunk plots, embed them and store them in MongoDB Atlas."""
import json
import time

import certifi
import dns.resolver
from pymongo import MongoClient
from pymongo.errors import ConfigurationError
from pymongo.operations import SearchIndexModel

from src import config


def chunk_text(text: str, size: int = config.CHUNK_WORDS, overlap: int = config.CHUNK_OVERLAP) -> list[str]:
    if not 0 <= overlap < size:
        raise ValueError("overlap must be between 0 and size - 1")
    words = text.split()
    chunks, start = [], 0
    while start < len(words):
        chunks.append(" ".join(words[start:start + size]))
        if start + size >= len(words):
            break
        start += size - overlap
    return chunks


def passage(doc: dict) -> str:
    return f"{config.PASSAGE_PREFIX}{doc['title']}. {doc['text']}"


def connect() -> MongoClient:
    return MongoClient(config.require("MONGODB_URI"), tlsCAFile=certifi.where(), serverSelectionTimeoutMS=15000)


def get_collection():
    try:
        client = connect()
    except ConfigurationError as e:
        if "resolution" not in str(e):
            raise
        # Some networks (phone hotspots) do not answer the DNS queries that mongodb+srv needs.
        # Use public DNS for this program only; Windows settings are not touched.
        print("Local DNS did not answer, retrying with public DNS.")
        resolver = dns.resolver.Resolver(configure=False)
        resolver.nameservers = ["8.8.8.8", "1.1.1.1"]
        dns.resolver.default_resolver = resolver
        client = connect()
    client.admin.command("ping")
    return client[config.DB_NAME][config.COLLECTION]


def ensure_index(col, timeout: int = 300) -> None:
    if not list(col.list_search_indexes(config.INDEX_NAME)):
        col.create_search_index(SearchIndexModel(
            name=config.INDEX_NAME, type="vectorSearch",
            definition={"fields": [
                {"type": "vector", "path": "embedding", "numDimensions": config.EMBED_DIM, "similarity": "cosine"},
                {"type": "filter", "path": "year"},
            ]},
        ))
    end = time.time() + timeout
    while time.time() < end:
        found = list(col.list_search_indexes(config.INDEX_NAME))
        if found and found[0].get("queryable"):
            print("Vector index is ready.")
            return
        time.sleep(5)
    raise SystemExit("The vector index is not ready yet: run this step again in a few minutes.")


def main() -> None:
    from sentence_transformers import SentenceTransformer

    with open(config.MOVIES_FILE, encoding="utf-8") as f:
        movies = [json.loads(line) for line in f]
    col = get_collection()
    col.create_index("movie_id")
    counts = {d["_id"]: d["n"] for d in col.aggregate([{"$group": {"_id": "$movie_id", "n": {"$sum": 1}}}])}
    model = SentenceTransformer(config.EMBED_MODEL)
    todo = [m for m in movies if counts.get(m["movie_id"]) != len(chunk_text(m["plot"]))]
    print(f"{len(movies)} movies, {len(todo)} left to store")
    for i in range(0, len(todo), 100):  # resumable: finished movies are skipped on the next run
        batch, docs = todo[i:i + 100], []
        for m in batch:
            meta = {k: m[k] for k in ("movie_id", "title", "year", "genre", "director", "origin", "url")}
            docs += [{**meta, "chunk": n, "text": c} for n, c in enumerate(chunk_text(m["plot"]))]
        vectors = model.encode([passage(d) for d in docs], batch_size=32, normalize_embeddings=True)
        for d, v in zip(docs, vectors):
            d["embedding"] = v.tolist()
        col.delete_many({"movie_id": {"$in": [m["movie_id"] for m in batch]}})
        col.insert_many(docs)
        print(f"{min(i + 100, len(todo))}/{len(todo)}", flush=True)
    ensure_index(col)


if __name__ == "__main__":
    main()
