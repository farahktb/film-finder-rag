"""Project settings, read from .env."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

RAW_CSV = ROOT / "data" / "raw" / "wiki_movie_plots_deduped.csv"
PROCESSED = ROOT / "data" / "processed"
MOVIES_FILE = PROCESSED / "movies.jsonl"
STATS_FILE = PROCESSED / "stats.json"

MAX_MOVIES = 5000
MIN_PLOT_WORDS = 80

EMBED_MODEL = "intfloat/multilingual-e5-small"  # trained for search; needs the two prefixes below
QUERY_PREFIX = "query: "
PASSAGE_PREFIX = "passage: "
EMBED_DIM = 384
CHUNK_WORDS = 200     # the model reads 512 tokens at most
CHUNK_OVERLAP = 30

DB_NAME = "film_finder"
COLLECTION = "plot_chunks_e5"
INDEX_NAME = "plot_vector_index"

GEMINI_MODEL = os.getenv("GEMINI_MODEL") or "gemini-flash-latest"
GEMINI_LIGHT_MODEL = "gemini-flash-lite-latest"  # query rewriting, and fallback when the main model is busy


def require(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise SystemExit(f"{name} is missing: add it to the .env file.")
    return value
