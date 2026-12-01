"""Puts the script folders on the path so tests import them the way the scripts import each other."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
for sub in ("jobhunt", "jobhunt/sources", "tracker"):
    sys.path.insert(0, str(REPO / sub))
