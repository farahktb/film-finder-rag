import pytest

from src.clean_spark import clean, get_spark, read_raw, sample, stats
from src.ingest import chunk_text


def test_chunks_cover_text_with_overlap():
    words = [str(i) for i in range(200)]
    chunks = chunk_text(" ".join(words), 80, 15)
    assert all(len(c.split()) <= 80 for c in chunks)
    assert chunks[0].split()[-15:] == chunks[1].split()[:15]
    assert {w for c in chunks for w in c.split()} == set(words)


def test_chunk_edges():
    assert chunk_text("") == []
    assert len(chunk_text("a " * 80, 80, 15)) == 1
    with pytest.raises(ValueError):
        chunk_text("a b", 5, 5)


def test_clean(tmp_path):
    long, longer = "word " * 90, "word " * 100
    csv = tmp_path / "m.csv"
    csv.write_text(
        "Release Year,Title,Origin/Ethnicity,Director,Cast,Genre,Wiki Page,Plot\n"
        f'1990,"A ""quoted"", title",American,X,,"Drama, Crime",u1,"line one\nline two[1] {long}"\n'
        f"1991,Dup,American,X,,unknown,u2,{long}\n"
        f"1991,dup,American,X,,comedy,u3,{longer}\n"
        "1992,Short,American,X,,drama,u4,too short\n",
        encoding="utf-8")
    spark = get_spark()
    df = clean(read_raw(spark, csv))
    rows = {r["url"]: r for r in df.collect()}
    assert set(rows) == {"u1", "u3"}
    assert rows["u1"]["title"] == 'A "quoted", title'
    assert "[1]" not in rows["u1"]["plot"] and "\n" not in rows["u1"]["plot"]
    assert stats(df)["genres"] == {"comedy": 1, "crime": 1, "drama": 1}
    assert sample(df, 1).count() == 1


def test_group_by_movie_merges_and_dedupes():
    from src.rag import group_by_movie
    hit = lambda i, text, score: {"movie_id": i, "text": text, "score": score}
    out = group_by_movie([hit(1, "a", .5), hit(2, "x", .9), hit(1, "b", .95), hit(1, "b", .7)], 5)
    assert [m["movie_id"] for m in out] == [1, 2]
    assert out[0]["excerpts"] == ["b", "a"] and out[0]["score"] == .95
