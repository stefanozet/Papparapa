"""Point the app at a throwaway database before any test module imports it."""
from __future__ import annotations

import os
import tempfile

_db_fd, _db_path = tempfile.mkstemp(suffix=".db")
os.environ["PAPPARAPA_DATABASE_URL"] = f"sqlite:///{_db_path}"
