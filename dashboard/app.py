"""Fast-install entry point for the dashboard on Streamlit Community Cloud.

Streamlit Cloud installs the requirements.txt in this folder (2 packages) instead of
the root one (the full pipeline list), so the app starts much faster.

The dashboard itself lives in the root app.py; this file just runs it, so there is
one copy of the dashboard code. Run locally with:   streamlit run dashboard/app.py
"""
import runpy
from pathlib import Path

# Run the root app.py as if Streamlit had started it directly.
runpy.run_path(str(Path(__file__).resolve().parent.parent / "app.py"))
