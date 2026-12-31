"""PR Review Swarm: several review agents sharing one persistent blackboard."""
import os
import sys
from pathlib import Path

# irys-stateful-swarms imports as `src`, which only resolves from its own folder.
_framework = Path(os.getenv("IRYS_PATH") or Path(__file__).resolve().parent.parent / "irys-stateful-swarms")
if _framework.is_dir():
    sys.path.insert(0, str(_framework))  # ahead of any other `src` package
