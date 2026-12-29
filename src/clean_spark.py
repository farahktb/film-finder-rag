"""Stage 1: clean the movie plots with PySpark and compute statistics."""
import json
import os
import sys
import zipfile

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window

from src import config


def get_spark() -> SparkSession:
    os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
    os.environ["PYSPARK_PYTHON"] = sys.executable
    os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable
    return (
        SparkSession.builder.appName("film-finder")
        .master("local[*]")
        .config("spark.driver.memory", "2g")
        .config("spark.driver.host", "127.0.0.1")
        .config("spark.sql.shuffle.partitions", "8")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )


def read_raw(spark: SparkSession, path) -> DataFrame:
    return (
        spark.read.option("header", True)
        .option("multiLine", True)
        .option("quote", '"')
        .option("escape", '"')
        .csv(str(path))
    )


def clean(df: DataFrame, min_words: int = config.MIN_PLOT_WORDS) -> DataFrame:
    """Normalise text, drop short plots, keep the longest plot per title and year."""
    tidy = lambda c: F.trim(F.regexp_replace(F.col(c), r"\s+", " "))
    df = df.select(
        F.col("Release Year").cast("int").alias("year"),
        tidy("Title").alias("title"),
        tidy("Origin/Ethnicity").alias("origin"),
        tidy("Director").alias("director"),
        F.lower(tidy("Genre")).alias("genre"),
        F.trim(F.col("Wiki Page")).alias("url"),
        F.trim(F.regexp_replace(F.regexp_replace("Plot", r"\[\d+\]", ""), r"\s+", " ")).alias("plot"),
    )
    df = (
        df.withColumn("genre", F.coalesce(F.nullif(F.col("genre"), F.lit("")), F.lit("unknown")))
        .withColumn("words", F.size(F.split("plot", " ")))
        .where(F.col("title").isNotNull() & F.col("year").isNotNull() & F.col("plot").isNotNull())
        .where(F.col("words") >= min_words)
    )
    best = Window.partitionBy(F.lower("title"), "year").orderBy(F.desc("words"), "url")
    return df.withColumn("_r", F.row_number().over(best)).where("_r = 1").drop("_r")


def sample(df: DataFrame, n: int = config.MAX_MOVIES) -> DataFrame:
    """Reproducible sample: ordered by a hash, so every run picks the same movies."""
    return df.orderBy(F.xxhash64("title", "year"), "title").limit(n)


def stats(df: DataFrame) -> dict:
    genres = (
        df.withColumn("g", F.explode(F.split("genre", r"\s*[,/]\s*")))
        .where("g not in ('', 'unknown')")
        .groupBy("g").count().orderBy(F.desc("count"), "g").limit(15).collect()
    )
    decades = (
        df.withColumn("decade", (F.floor(F.col("year") / 10) * 10).cast("int"))
        .groupBy("decade").count().orderBy("decade").collect()
    )
    return {
        "genres": {r["g"]: r["count"] for r in genres},
        "decades": {str(r["decade"]): r["count"] for r in decades},
    }


def unzip_raw() -> None:
    """Extract the Kaggle zip if only the archive is in data/raw."""
    for archive in config.RAW_CSV.parent.glob("*.zip"):
        with zipfile.ZipFile(archive) as z:
            if config.RAW_CSV.name in z.namelist():
                z.extract(config.RAW_CSV.name, config.RAW_CSV.parent)
                return


def main() -> None:
    if not config.RAW_CSV.exists():
        unzip_raw()
    if not config.RAW_CSV.exists():
        raise SystemExit(f"Dataset not found: {config.RAW_CSV}")
    config.PROCESSED.mkdir(parents=True, exist_ok=True)
    spark = get_spark()
    spark.sparkContext.setLogLevel("ERROR")
    raw = read_raw(spark, config.RAW_CSV)
    cleaned = clean(raw).cache()
    result = {"raw_rows": raw.count(), "clean_rows": cleaned.count(), **stats(cleaned)}
    movies = [r.asDict() for r in sample(cleaned).collect()]
    result["selected"] = len(movies)
    # Written by Python: Spark's own writer needs winutils on Windows.
    with open(config.MOVIES_FILE, "w", encoding="utf-8") as f:
        for i, m in enumerate(movies):
            f.write(json.dumps({"movie_id": i, **m}, ensure_ascii=False) + "\n")
    config.STATS_FILE.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    spark.stop()


if __name__ == "__main__":
    main()
