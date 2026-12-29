# 🎬 Film Finder

**Has your story been filmed before?** Describe a story idea in English, French or Arabic. Film Finder searches 5,000 film plots, shows the closest film, explains what it shares with your idea and what differs, then suggests three loglines to take the idea somewhere new.

*[Lire en français](README.fr.md)*

## What it does

- **Searches by meaning, not by keywords.** "A janitor turns out to be a mathematical genius" finds *Good Will Hunting*.
- **Works across languages.** The plots are in English, the idea can be in French or Arabic.
- **Explains the match.** Gemini compares the idea with the retrieved plot excerpts and says when no film is really close.
- **Interface in three languages**, with a full right-to-left layout for Arabic.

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
| `multilingual-e5-small`, 200-word passages | 12/20 | **14/20** |

Switching to a model trained for search helped, and query rewriting only paid off with that model. The set is small and was also used to choose the final version, so it compares versions rather than measuring general accuracy. Details per question are in [`eval/`](eval).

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
```

## Limits

- Only 5,000 films are searchable, up to 2017, so a well-known film can be missing.
- In about 3 test questions out of 10, the expected film is not in the top 5.
- 34,886 rows would fit in pandas. Spark is used so that the cleaning step can scale.
- Ideas typed in the app are sent to the Gemini API.

## Credits

Data: [Wikipedia Movie Plots](https://www.kaggle.com/datasets/jrobischon/wikipedia-movie-plots) by JustinR, text from Wikipedia under CC BY-SA 4.0. The dataset is not included here. Fonts: Rakkas and Readex Pro, SIL Open Font License.

Made by **Farah Khattabi** · [LinkedIn](https://www.linkedin.com/in/farah-khattabi/) · [Portfolio](https://khattabi-farah.vercel.app)
