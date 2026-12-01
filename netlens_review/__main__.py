import os
import sys

if os.name == "nt":  # Windows 主控台預設 cp950，遇到 🔴 等符號會中斷
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

from .cli import main  # noqa: E402

sys.exit(main())
