"""Use the Streamlit app like a visitor would, without a browser."""
from streamlit.testing.v1 import AppTest

from src import config
from src.i18n import LANGUAGES, T

IDEA = "Un jeune batteur entre dans une école de musique et souffre avec un professeur très dur"


def check(at: AppTest, step: str) -> AppTest:
    problems = [e.value for e in at.error] + [e.value for e in at.exception]
    if problems:
        raise SystemExit(f"App error after '{step}': {problems}")
    return at


if __name__ == "__main__":
    at = check(AppTest.from_file(str(config.ROOT / "app.py"), default_timeout=240).run(), "open")
    at.text_area(key="idea_box").set_value(IDEA).run()
    check(at.button(key="yellow_find").click().run(), "search")
    result = at.session_state["result"]
    assert result["movies"] and result["comparison"]["shares"]
    print("Films:", [(m["title"], m["year"]) for m in result["movies"]])
    print("Comparison:", result["comparison"])
    check(at.button(key="yellow_lines").click().run(), "loglines")
    assert len(at.session_state["result"]["loglines"]) == 3
    print("Loglines:", at.session_state["result"]["loglines"])
    for lang in LANGUAGES:
        at.session_state["lang"] = lang
        check(at.run(), lang)
        assert at.button(key="line_change").label == T[lang]["change"]
    check(at.button(key="nav_off").click().run(), "collection")
    print("App OK in", ", ".join(LANGUAGES.values()))
