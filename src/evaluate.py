"""Stage 5: is the expected film in the top 5? Compares direct search with query rewriting."""
import csv
import time

from src import config, rag


def rank(movies: list[dict], title: str, year: int):
    found = [(m["title"], m["year"]) for m in movies]
    return found.index((title, year)) + 1 if (title, year) in found else ""


if __name__ == "__main__":
    with open(config.ROOT / "eval" / "questions.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        direct = rag.search(r["question"], use_rewrite=False)
        r["rank_direct"] = rank(direct, r["expected"], int(r["year"]))
        r["top5_direct"] = " | ".join(m["title"] for m in direct)
        movies = rag.search(r["question"], use_rewrite=True)
        r["rank_rewrite"] = rank(movies, r["expected"], int(r["year"]))
        r["top5_rewrite"] = " | ".join(m["title"] for m in movies)
        print(f"[{r['lang']}] {r['expected']}: direct {r['rank_direct'] or '-'}, rewrite {r['rank_rewrite'] or '-'}")
        time.sleep(4)  # free-tier rate limit
    with open(config.ROOT / "eval" / "results.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for name in ("direct", "rewrite"):
        first, second = (sum(bool(r["rank_" + name]) for r in part) for part in (rows[:10], rows[10:]))
        print(f"Hit rate @5, {name}: {first + second}/{len(rows)} (first 10: {first}, new 10: {second})")
