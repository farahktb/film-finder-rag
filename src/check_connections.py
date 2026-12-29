"""Check MongoDB and Gemini before the long ingestion step."""
from urllib.request import urlopen

from pymongo.errors import ServerSelectionTimeoutError

from src import rag


def public_ip() -> str:
    try:
        return urlopen("https://api.ipify.org", timeout=10).read().decode()
    except OSError:
        return "unknown"


if __name__ == "__main__":
    print("Public IP of this computer:", public_ip())
    try:
        print("MongoDB OK, chunks stored:", rag.collection().estimated_document_count())
    except ServerSelectionTimeoutError as e:
        raise SystemExit(f"MongoDB refused the connection. Is the IP above in Atlas > IP Access List?\n{str(e)[:250]}")
    rag.light_llm().invoke("Reply with the word OK.")
    print("Gemini OK")
