"""Run tests, cleaning, connection checks, ingestion, evaluation and an app check in order with the project's own Python.

Works from the VS Code Run button, whichever interpreter is selected.
Finished stages are skipped; output is also saved in logs/pipeline.log.
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PYTHON = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
STAGES = [
    ("tests", ["-m", "pytest", "-q"], None),
    ("clean", ["-m", "src.clean_spark"], ROOT / "data" / "processed" / "stats.json"),
    ("connections", ["-m", "src.check_connections"], None),
    ("ingest", ["-m", "src.ingest"], None),
    ("evaluate", ["-m", "src.evaluate"], None),
    ("app", ["-m", "src.check_app"], None),
]

if not PYTHON.exists():
    sys.exit("Run setup_env.py first.")
(ROOT / "logs").mkdir(exist_ok=True)
with open(ROOT / "logs" / "pipeline.log", "w", encoding="utf-8") as log:
    def say(text: str) -> None:
        print(text, flush=True)
        log.write(text + "\n")
        log.flush()

    for name, args, done_file in STAGES:
        if done_file and done_file.exists():
            say(f"== {name}: already done")
            continue
        say(f"== {name}")
        p = subprocess.Popen([PYTHON, *args], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True, encoding="utf-8", errors="replace",
                             env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1"})
        for line in p.stdout:
            say(line.rstrip())
        if p.wait():
            say(f"== {name} FAILED ({p.returncode})")
            sys.exit(p.returncode)
    say("== ALL DONE")
