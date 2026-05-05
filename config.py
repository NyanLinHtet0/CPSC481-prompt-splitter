"""Project configuration.

Keep settings here so the rest of the app stays clean.
"""

import os
from dotenv import load_dotenv

load_dotenv()


def _to_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


# Keep demo mode ON by default so the app runs even without an API key.
DEMO_MODE = _to_bool(os.getenv("DEMO_MODE"), default=False)

# Model names are configurable so you can change them without editing code.
PLANNER_MODEL = os.getenv("PLANNER_MODEL", "gemini-2.5-flash")
RESEARCHER_MODEL = os.getenv("RESEARCHER_MODEL", "gemini-2.5-flash-lite")
SYNTHESIZER_MODEL = os.getenv("SYNTHESIZER_MODEL", "gemini-2.5-flash")
