"""Start the Streamlit app with the project's own Python. It opens in the browser; stop it with Ctrl+C."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PYTHON = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

if __name__ == "__main__":
    if not PYTHON.exists():
        sys.exit("Run setup_env.py first.")
    sys.exit(subprocess.call([str(PYTHON), "-m", "streamlit", "run", "app.py",
                              "--server.address", "localhost"], cwd=ROOT))
