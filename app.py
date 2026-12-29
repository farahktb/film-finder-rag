"""Film Finder: Streamlit interface in English, French and Arabic."""
import json
from html import escape

import streamlit as st

from src import config, rag
from src.i18n import LANGUAGES, T, genre

EXAMPLES = {
    "A janitor who is secretly a genius": "A janitor turns out to be a mathematical genius and gets help from a therapist",
    "Une lapine policière": "Une lapine devient policière et enquête avec un renard dans une ville d'animaux",
    "نحلة ترفع دعوى ضد البشر": "نحلة ترفع دعوى قضائية ضد البشر لأنهم يسرقون العسل",
}
FIRST_YEAR, LAST_YEAR = 1900, 2017

st.set_page_config(page_title="Film Finder", page_icon="🎬", layout="wide")
state = st.session_state
if "page" not in state:
    state.page, state.idea, state.result = "search", "", None
    state.lang = st.query_params.get("lang") if st.query_params.get("lang") in LANGUAGES else "en"
    state.last_lang = state.lang


# ---- actions ----
def go(page: str) -> None:
    state.page = page


def change_language() -> None:
    state.lang = state.lang or state.last_lang  # clicking the active language must not unselect it
    state.last_lang = state.lang
    st.query_params["lang"] = state.lang


def use_example(text: str) -> None:
    state.idea_box = text


def show_error(e: BaseException) -> None:
    text = str(e)
    st.error(t["busy"] if "503" in text or "429" in text else t["error"].format(text=text[:300]))


# ---- small HTML pieces: everything that comes from data or the user is escaped ----
def heading(text: str, level: int = 1) -> None:
    st.html(f'<h{level} class="ff-h{level}">{escape(text)}</h{level}>')


def meta(m: dict) -> str:
    return ("، " if lang == "ar" else ", ").join(x for x in (str(m["year"]), genre(m["genre"], lang)) if x)


def wiki_link(m: dict) -> str:
    if not str(m["url"]).startswith("https://en.wikipedia.org/"):
        return ""
    return f'<a href="{escape(m["url"])}" target="_blank" rel="noopener">{escape(t["wikipedia"])}</a>'


def ticket(m: dict, comparison: dict | None) -> str:
    director = m.get("director")
    known = director and director.lower() != "unknown"
    credit = f'<p>{escape(t["directed"].format(name=director))}</p>' if known else ""
    if comparison:
        words = T[comparison["language"]]  # the comparison is written in the language of the idea
        side = "rtl" if comparison["language"] == "ar" else "ltr"
        parts = [("shares", ""), ("differs", ""), ("distinctive", ' class="wide"')]
        text = "".join(f'<div{c}><h3>{escape(words[k])}</h3><p>{escape(comparison[k])}</p></div>'
                       for k, c in parts if comparison[k])
    else:
        side, text = "rtl" if lang == "ar" else "ltr", f'<p class="wide">{escape(t["comparing"])}</p>'
    return (f'<div class="ff-ticket"><div class="ff-stub"><div><p>{escape(t["closest_film"])}</p>'
            f'<h2 class="ff-title"><bdi>{escape(m["title"])}</bdi></h2></div><div><p>{escape(meta(m))}</p>{credit}{wiki_link(m)}</div></div>'
            f'<div class="ff-text" dir="{side}">{text}</div></div>')


def film_row(m: dict) -> str:
    return (f'<details class="ff-film"><summary><b><bdi>{escape(m["title"])}</bdi></b><span>{escape(meta(m))}</span>'
            f'<i>{escape(t["excerpt"])}</i></summary><p dir="ltr">… {escape(m["excerpts"][0])} …</p>{wiki_link(m)}</details>')


# ---- pages ----
def header() -> None:
    with st.container(key="band_top", horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        st.button("Film Finder", key="logo", on_click=go, args=("search",))
        with st.container(key="menu", horizontal=True, horizontal_alignment="right", vertical_alignment="center", width="content"):
            for page in ("search", "collection"):
                active = (state.page == "collection") == (page == "collection")
                st.button(t[page], key="nav_on" if active else "nav_off", on_click=go, args=(page,))
            st.segmented_control(t["language"], list(LANGUAGES), key="lang", format_func=LANGUAGES.get,
                                 label_visibility="collapsed", on_change=change_language)


def search_page() -> None:
    if "idea_box" not in state:
        state.idea_box = state.idea
    years = list(range(FIRST_YEAR, LAST_YEAR + 1))
    with st.container(key="band_search"):
        heading(t["title"])
        with st.container(key="screen"):
            st.text_area(t["idea_label"], key="idea_box", height=190, max_chars=1500, placeholder=t["placeholder"])
            with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
                with st.container(horizontal=True, vertical_alignment="center", width="content"):
                    st.html(f'<span class="ff-lab">{escape(t["from"])}</span>', width="content")
                    start = st.selectbox(t["from"], years, key="year_from", label_visibility="collapsed", width=112)
                    st.html(f'<span class="ff-lab">{escape(t["to"])}</span>', width="content")
                    end = st.selectbox(t["to"], years[::-1], key="year_to", label_visibility="collapsed", width=112)
                clicked = st.button(t["find"], key="yellow_find")
            if clicked:
                find(state.idea_box, (min(start, end), max(start, end)))
        with st.container(key="examples", horizontal=True, horizontal_alignment="center", vertical_alignment="center"):
            st.html(f'<span class="ff-lab">{escape(t["try"])}</span>', width="content")
            for i, (label, text) in enumerate(EXAMPLES.items()):
                st.button(label, key=f"ex_{i}", on_click=use_example, args=(text,))
    st.container(key="seats").html("<span></span>")


def find(idea: str, years: tuple[int, int]) -> None:
    if not idea.strip():
        st.warning(t["empty"])
        return
    try:
        with st.spinner(t["searching"]):
            movies = rag.search(idea, years=years)
    except (Exception, SystemExit) as e:
        show_error(e)
        return
    if not movies:
        st.info(t["no_film"])
        return
    state.idea, state.page = idea, "results"
    state.result = {"idea": idea, "movies": movies, "comparison": None, "loglines": None}
    st.rerun()


def results_page() -> None:
    r = state.result
    comparison, movies = r["comparison"], r["movies"]
    best = comparison["best"] if comparison else 0
    with st.container(key="band_idea", horizontal=True, horizontal_alignment="distribute", vertical_alignment="bottom"):
        st.html(f'<span>{escape(t["your_idea"])}</span><p class="ff-idea" dir="auto">{escape(r["idea"])}</p>', width="stretch")
        st.button(t["change"], key="line_change", on_click=go, args=("search",))
    with st.container(key="band_films"):
        heading(t["pending"] if not comparison else t["close"] if comparison["is_close"] else t["not_close"])
        slot = st.empty()
        slot.html(ticket(movies[best], comparison))
        st.html(f'<h2 class="ff-sub">{escape(t["others"])}</h2>'
                + "".join(film_row(m) for i, m in enumerate(movies) if i != best))
        if not comparison:  # the films are already on screen while Gemini writes
            st.html("<style>[data-stale=true]{display:none}</style>")  # hide leftovers of the search page
            try:
                r["comparison"] = rag.compare(r["idea"], movies)
            except (Exception, SystemExit) as e:
                slot.empty()
                show_error(e)
                st.button(t["retry"], key="retry")
                return
            st.rerun()
    with st.container(key="band_lines"):
        with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
            st.html(f'<h2 class="ff-h2">{escape(t["loglines"])}</h2>', width="content")
            clicked = st.button(t["more"] if r["loglines"] else t["write"], key="yellow_lines")
        if clicked:
            try:
                with st.spinner(t["writing"]):
                    r["loglines"] = rag.loglines(r["idea"], movies, comparison["language"])
                st.rerun()
            except (Exception, SystemExit) as e:
                show_error(e)
        if r["loglines"]:
            for i, (column, line) in enumerate(zip(st.columns(3), r["loglines"])):
                with column.container(key=f"card_{i}"):
                    st.html(f'<p class="ff-kind" dir="auto">{escape(line["kind"])}</p>')
                    st.code(line["text"], language=None, wrap_lines=True)  # comes with a copy button


def collection_page() -> None:
    if not config.STATS_FILE.exists():
        st.info(t["run_cleaning"])
        return
    s = json.loads(config.STATS_FILE.read_text(encoding="utf-8"))
    group = {"en": ",", "fr": "\u202f", "ar": ","}[lang]
    number = lambda n: f"{n:,}".replace(",", group)
    with st.container(key="band_chart"):
        top = max(s["decades"].values())
        bars = "".join(
            f'<div class="{"new" if int(y) >= 1990 else ""}">{number(n)}<i style="height:{max(3, round(n / top * 240))}px"></i>'
            f'<small>{t["decade"].format(year=y)}</small></div>' for y, n in s["decades"].items())
        heading(t["stats_title"])
        st.html(f'<span>{escape(t["stats_note"])}</span><div class="ff-scroll"><div class="ff-chart">{bars}</div></div>')
    with st.container(key="band_figures"):
        st.html('<div class="ff-figures">' + "".join(
            f'<div><div class="ff-big">{number(s[k])}</div>{escape(t[label])}</div>'
            for k, label in (("raw_rows", "raw"), ("clean_rows", "clean"), ("selected", "selected"))) + "</div>")
    with st.container(key="band_genres"):
        heading(t["genres_title"], 2)
        genres = list(s["genres"].items())[:8]
        st.html("".join(f'<div class="ff-bar"><span>{escape(genre(g, lang))}</span><div><i style="width:{n / genres[0][1] * 100:.1f}%"></i></div>'
                        f'<b>{number(n)}</b></div>' for g, n in genres) + f'<p class="ff-note">{escape(t["source"])}</p>')


# ---- render ----
lang = state.lang or state.last_lang
t = T[lang]
css = (config.ROOT / "src" / "style.css").read_text(encoding="utf-8")
if lang == "ar":
    css += ".stMainBlockContainer{direction:rtl;text-align:start}"
st.html(f"<style>{css}</style>")
header()
if state.page == "results" and state.result:
    results_page()
elif state.page == "collection":
    collection_page()
else:
    search_page()
