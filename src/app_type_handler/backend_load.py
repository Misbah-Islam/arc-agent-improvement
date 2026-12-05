from __future__ import annotations

import os
import tempfile
from pathlib import Path
from typing import Any, Awaitable, Callable

FLAG = "ARC_VERIFY_BACKEND_LOAD"
ENTRY = "src/app.js"
COMMAND = 'node -e "require(\'./src/app\'); process.exit(0)"'


async def backend_load_check(workspace: str, run: Callable[..., Awaitable[str]]) -> str:
    backend = Path(workspace) / "backend"
    if os.environ.get(FLAG, "").strip().lower() not in {"1", "true", "yes", "on"} or not (backend / ENTRY).is_file():
        return ""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        result = await run(COMMAND, cwd=str(backend), timeout=60.0,
                           extra_env={"ARC_DB_FILE": os.path.join(folder, "load-check.db")})
    return f"\n\n=== Backend Load Check (require src/app) ===\n{result}"
