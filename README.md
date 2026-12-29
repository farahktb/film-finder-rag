<div align="center">

# 🎬 Film Finder

### Has your story been filmed before?

Describe a story idea in English, French or Arabic.<br>
Film Finder searches 5,000 film plots, shows the closest film,<br>
explains what it shares with your idea and suggests three loglines to take it somewhere new.

![Python](https://img.shields.io/badge/Python-3.11-9b1330)
![PySpark](https://img.shields.io/badge/PySpark-3.5-9b1330)
![MongoDB](https://img.shields.io/badge/MongoDB-Vector%20Search-9b1330)
![LangChain](https://img.shields.io/badge/LangChain-RAG-9b1330)
![Gemini](https://img.shields.io/badge/Gemini-structured%20output-9b1330)
![Streamlit](https://img.shields.io/badge/Streamlit-app-9b1330)

[Tour](#a-quick-tour) · [How it works](#how-it-works) · [Results](#evaluation) · [Run it](#run-it-on-your-computer) · [Français](README.fr.md)

<img src="docs/demo.gif" alt="Demo: typing an idea, the closest film, three loglines, the collection and the Arabic interface" width="900">

</div>

## A quick tour

### Write your idea on the cinema screen

Type it in any of the three languages, or start from an example.

<img src="docs/search.png" alt="Search page: a cinema screen to write on, with seats in front" width="100%">

### See the closest film, and why

The search works by meaning, not by keywords: "a janitor who turns out to be a mathematical genius" finds *Good Will Hunting*. Gemini then compares the idea with the plot excerpts it was given, and says so when no film is really close.

<img src="docs/results.png" alt="Results page: the closest film as a yellow ticket, the other films and three loglines" width="100%">

### Take the idea somewhere new

<img src="docs/loglines.png" alt="Three loglines written from the idea" width="100%">

### Switch language in one click

English, French and Arabic, with a full right-to-left layout.

<img src="docs/arabic.png" alt="Results page in Arabic" width="100%">

### Explore the collection

<img src="docs/collection.png" alt="Films per decade and top genres" width="100%">

## How it works

```mermaid
flowchart LR
  A[Kaggle CSV<br/>34,886 films] --> B[PySpark<br/>cleaning]
  B --> C[Chunks + embeddings<br/>multilingual-e5-small]
  C --> D[(MongoDB Atlas<br/>Vector Search)]
  I[Story idea] --> R[Rewrite in English<br/>Gemini]
  I --> D
  R --> D
  D --> L[LangChain + Gemini<br/>comparison, loglines]
  L --> S[Streamlit app]
```

1. **Clean (PySpark).** Removes duplicates and plots under 80 words: 34,886 rows become 29,249 films. A reproducible sample of 5,000 is kept for search.
2. **Index.** Plots are split into 200-word passages with overlap, embedded in 384 dimensions and stored in MongoDB Atlas.
3. **Retrieve.** The idea and its English rewrite are both searched, then passages are grouped by film.
4. **Generate.** Gemini returns structured fields (Pydantic schema) and is told to use only the retrieved excerpts. A lighter model takes over when the main one is busy.

**Stack:** Python · PySpark · MongoDB Atlas Vector Search · LangChain · Gemini · sentence-transformers · Streamlit · pytest

## Evaluation

20 questions (8 English, 7 French, 5 Arabic), each with a known film. The score counts how often that film is in the top 5.

| Version | Direct search | With query rewriting |
|---|---|---|
| `paraphrase-multilingual-MiniLM-L12-v2`, 80-word passages | 11/20 | 10/20 |
| `multilingual-e5-small`, 200-word passages | 12/20 | **15/20** |

Switching to a model trained for search helped, and query rewriting only paid off with that model. The set is small and was also used to choose the final version, so it compares versions rather than measuring general accuracy. Rewriting uses an LLM, so a new run can move the score by a question or so. Details per question are in [`eval/`](eval).

## Run it on your computer

You need **Python 3.11**, **Java 17** (for Spark), a free [MongoDB Atlas](https://www.mongodb.com/cloud/atlas/register) M0 cluster and a free [Gemini API key](https://aistudio.google.com/apikey).

**1. Get the code and the data**

```bash
git clone https://github.com/farahktb/film-finder-rag.git
cd film-finder-rag
```

Download [Wikipedia Movie Plots](https://www.kaggle.com/datasets/jrobischon/wikipedia-movie-plots) from Kaggle and put the zip file, as it is, in `data/raw/` (create the folder).

**2. Install**

```bash
python setup_env.py
```

This creates a `.venv` folder with the libraries and a `.env` file for your keys. On Windows it uses the `py -3.11` launcher; on macOS and Linux, run it with Python 3.11.

**3. Add your own keys to `.env`**

```
MONGODB_URI=mongodb+srv://USER:PASSWORD@YOUR-CLUSTER.mongodb.net/
GOOGLE_API_KEY=your-key
```

In Atlas, create a database user with read and write access, and add your IP address under *Network Access*. The `.env` file is ignored by Git: never commit it.

**4. Build the search index**

```bash
python run_pipeline.py
```

It runs the tests, cleans the data, checks both connections, stores the films, runs the evaluation and checks the app. Storing the films took about 40 minutes on a laptop CPU. If it stops, run it again: finished films are skipped.

**5. Open the app**

```bash
python run_app.py
```

The app opens at `http://localhost:8501`. The first search is slower because the embedding model has to load.

<details>
<summary><b>If something goes wrong</b></summary>

| Message | What to do |
|---|---|
| `MongoDB refused the connection` | Your IP address changed: add the one shown in the terminal to Atlas |
| `bad auth : authentication failed` | The password in `.env` is not the database user's password |
| `Gemini is busy` | Free-tier limit or high demand: try again in a minute |
| Java or Spark errors | Check that `java -version` shows 17 |

</details>

## Project structure

```
app.py               Streamlit interface
run_app.py           starts the app
setup_env.py         creates the environment
run_pipeline.py      runs every step in order
src/clean_spark.py   cleaning and statistics (PySpark)
src/ingest.py        chunking, embeddings, MongoDB
src/rag.py           retrieval, comparison and loglines
src/evaluate.py      evaluation
src/i18n.py          interface texts in three languages
src/style.css        look of the app
tests/  eval/        unit tests, evaluation questions and results
tools/               takes the pictures of this page
```

## Limits

- Only 5,000 films are searchable, up to 2017, so a well-known film can be missing.
- In 5 of the 20 test questions, the expected film is not in the top 5.
- 34,886 rows would fit in pandas. Spark is used so that the cleaning step can scale.
- Ideas typed in the app are sent to the Gemini API.

## Credits

Data: [Wikipedia Movie Plots](https://www.kaggle.com/datasets/jrobischon/wikipedia-movie-plots) by JustinR, text from Wikipedia under CC BY-SA 4.0. The dataset is not included here. Fonts: Rakkas and Readex Pro, SIL Open Font License.

Made by **Farah Khattabi** · [LinkedIn](https://www.linkedin.com/in/farah-khattabi/) · [Portfolio](https://khattabi-farah.vercel.app)
