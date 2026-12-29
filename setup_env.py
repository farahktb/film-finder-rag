"""Stage 0: check the computer and prepare the project's own Python environment.

Run with any Python. Nothing is installed outside this project folder.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOG = ROOT / "logs" / "setup.log"
LOG.parent.mkdir(exist_ok=True)
log_file = open(LOG, "w", encoding="utf-8")


def say(text: str) -> None:
    print(text, flush=True)
    log_file.write(text + "\n")
    log_file.flush()


def run(cmd: list) -> int:
    say("> " + " ".join(map(str, cmd)))
    try:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                             encoding="utf-8", errors="replace", cwd=ROOT)
    except OSError as e:
        say(f"not found: {e}")
        return 1
    for line in p.stdout:
        say(line.rstrip())
    return p.wait()


say(f"Current Python: {sys.version}")
say(f"JAVA_HOME: {os.environ.get('JAVA_HOME')}  java: {shutil.which('java')}")
run(["java", "-version"])

venv = ROOT / ".venv"
python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
if not python.exists():
    base = ["py", "-3.11"] if os.name == "nt" else [sys.executable]
    if run([*base, "-m", "venv", str(venv)]):
        say("FAILED: Python 3.11 is needed")
        sys.exit(1)
code = run([python, "-m", "pip", "install", "--disable-pip-version-check", "--progress-bar", "off",
            "-r", "requirements.txt"])
if not (ROOT / ".env").exists():
    shutil.copy(ROOT / ".env.example", ROOT / ".env")
    say("Created .env")
say("SETUP OK" if code == 0 else f"SETUP FAILED ({code})")
sys.exit(code)
