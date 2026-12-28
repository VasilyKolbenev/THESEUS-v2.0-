"""THESEUS · Spatial Cognitive Lab & CLI Entry Point.

Usage:
  python -B -X utf8 theseus_studio.py             # Launch THESEUS Spatial Lab on 127.0.0.1:8776
  python -B -X utf8 theseus_studio.py --cli       # Interactive terminal REPL
  python -B -X utf8 theseus_studio.py --verify    # Verify all SHA-256 chains & cognitive benchmarks
"""
from __future__ import annotations

from nous6 import main

if __name__ == "__main__":
    main()
