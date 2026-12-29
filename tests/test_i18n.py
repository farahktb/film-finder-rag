import csv
import string
from pathlib import Path

from src.i18n import GENRES, LANGUAGES, T, detect_language, genre


def fields(text: str) -> set:
    return {name for _, name, _, _ in string.Formatter().parse(text) if name}


def test_every_text_exists_in_every_language():
    for lang in LANGUAGES:
        assert T[lang].keys() == T["en"].keys()
        for key, text in T[lang].items():
            assert text.strip() and fields(text) == fields(T["en"][key]), (lang, key)
    assert all(len(names) == len(LANGUAGES) for names in GENRES.values())


def test_genre():
    assert genre("drama", "ar") == "دراما"
    assert genre("drama, crime", "fr") == "Drame, Policier"
    assert genre("unknown", "en") == ""
    assert genre("social", "fr") == "Social"


def test_detect_language():
    questions = Path(__file__).parent.parent / "eval" / "questions.csv"
    with open(questions, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            assert detect_language(row["question"]) == row["lang"], row["question"]
    assert detect_language("Un robot tombe amoureux") == "fr"
    assert detect_language("Robot love story") == "en"
    assert detect_language("رجل يعود إلى قريته بعد فيلم Titanic") == "ar"
