import string

from src.i18n import GENRES, LANGUAGES, T, genre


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
    assert genre("unknown", "en") == ""
    assert genre("social", "fr") == "Social"
