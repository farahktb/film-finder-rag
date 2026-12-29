# 🎬 Film Finder

*[Read in English](README.md)*

![Démonstration de l'application](docs/demo.gif)

Assistant RAG qui compare une idée d'histoire à 5 000 films. On écrit une idée en français, en anglais ou en arabe ; l'application trouve les films les plus proches, explique ce que le plus proche partage avec l'idée et propose trois loglines. L'interface existe en anglais (par défaut), en français et en arabe.

**Stack :** PySpark · MongoDB Atlas Vector Search · LangChain · Gemini · sentence-transformers · Streamlit

## Aperçu

![Page de résultats](docs/results.png)

![Interface en arabe](docs/arabic.png)

## Fonctionnement

```
CSV Kaggle ─> PySpark ─> découpage + embeddings ─> MongoDB Atlas
                                                       │
Idée ─> reformulation (Gemini) ─> recherche vectorielle ┘
                                       │
                          LangChain + Gemini ─> comparaison, loglines ─> Streamlit
```

1. **Nettoyage (PySpark)** : 34 886 lignes brutes, 29 249 films après suppression des doublons et des résumés de moins de 80 mots. Un échantillon reproductible de 5 000 films est gardé pour la recherche.
2. **Indexation** : résumés découpés en passages de 200 mots, vectorisés avec `multilingual-e5-small` (384 dimensions) et stockés dans MongoDB Atlas.
3. **Recherche** : avec l'idée d'origine et avec sa reformulation en anglais, puis regroupement des passages par film.
4. **Génération** : Gemini renvoie une réponse structurée (schéma Pydantic) et a pour consigne de n'utiliser que les extraits retrouvés. Un second modèle prend le relais si le premier est saturé.

## Évaluation

20 questions (8 en anglais, 7 en français, 5 en arabe) dont le film attendu est connu. Mesure : le film attendu est-il dans les 5 premiers résultats ?

| Version | Recherche directe | Avec reformulation |
|---|---|---|
| `paraphrase-multilingual-MiniLM-L12-v2`, passages de 80 mots | 11/20 | 10/20 |
| `multilingual-e5-small`, passages de 200 mots | 12/20 | **15/20** |

Détail par question : `eval/results.csv`. Le jeu est petit et a servi à choisir la version finale ; ces chiffres comparent les versions entre elles et ne garantissent pas une précision générale.

## Installation

Prérequis : Python 3.11, Java 17, un cluster MongoDB Atlas gratuit (M0) et une clé API Gemini.

1. Télécharger [Wikipedia Movie Plots](https://www.kaggle.com/datasets/jrobischon/wikipedia-movie-plots) et placer le zip dans `data/raw/`.
2. `python setup_env.py` crée l'environnement `.venv` et le fichier `.env`.
3. Remplir `MONGODB_URI` et `GOOGLE_API_KEY` dans `.env`, et ajouter son adresse IP dans Atlas (IP Access List).
4. `python run_pipeline.py` lance les tests, le nettoyage, l'indexation, l'évaluation et la vérification de l'application.
5. `python run_app.py` ouvre l'application.

Le fichier `.env` est ignoré par Git : ne le publiez jamais. Le guide détaillé et les solutions aux erreurs courantes sont dans le [README anglais](README.md#run-it-on-your-computer).

## Limites

- La recherche porte sur 5 000 films : un film connu peut être absent.
- 5 des 20 questions du jeu de test ne retrouvent pas le film attendu.
- 34 886 lignes tiennent dans pandas ; PySpark est utilisé pour que le nettoyage puisse passer à plus grande échelle.
- Les idées saisies sont envoyées à l'API Gemini.

## Interface

Streamlit avec un thème CSS (`src/style.css`) et les textes des trois langues dans `src/i18n.py`. Polices Rakkas et Readex Pro, licence SIL Open Font (`static/`).

## Données

*Wikipedia Movie Plots* (JustinR, Kaggle), textes issus de Wikipedia, licence CC BY-SA 4.0. Les données ne sont pas incluses dans ce dépôt.
