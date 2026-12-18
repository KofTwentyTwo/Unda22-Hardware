"""Compatibility entry point for the shared fabrication and assembly audit."""
from pathlib import Path
import subprocess
import sys

board=Path(__file__).resolve().parents[1]
subprocess.run([sys.executable, str(board.parent/"check_handoff.py"), "--write"],
               cwd=board, check=True)
