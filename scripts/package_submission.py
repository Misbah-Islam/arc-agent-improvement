import sys
import zipfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
SOURCE = SCRIPTS.parent / "src"
ADAPTER_FILES = ("platform_adapter.py", "blank_scaffold.json")
MARKER = "from __future__ import annotations\n"
HOOK = """
import sys as _sys

import platform_adapter as _platform_adapter

if __name__ == "__main__":
    _platform_adapter.apply(_sys.argv[1:])
"""
SKIPPED_DIRS = {"__pycache__", "node_modules", ".git", ".venv", ".arc", "dist"}


def included(path: Path) -> bool:
    parts = path.relative_to(SOURCE).parts
    if any(part in SKIPPED_DIRS or part.endswith(".egg-info") for part in parts):
        return False
    return not path.name.startswith(".env") and path.suffix != ".pyc"


def main() -> int:
    target = Path(sys.argv[1] if len(sys.argv) > 1 else "arc-submission.zip").resolve()
    if not (SOURCE / "arc-template" / "templates" / "web-react-express").is_dir():
        print(f"Missing template folder under {SOURCE}")
        return 1
    entry = (SOURCE / "main.py").read_text(encoding="utf-8")
    if entry.count(MARKER) != 1:
        print("Unexpected main.py layout")
        return 1
    count = 0
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(SOURCE.rglob("*")):
            if not path.is_file() or not included(path):
                continue
            name = path.relative_to(SOURCE).as_posix()
            if name == "main.py":
                archive.writestr(name, entry.replace(MARKER, MARKER + HOOK))
            else:
                archive.write(path, name)
            count += 1
        for name in ADAPTER_FILES:
            archive.write(SCRIPTS / "submission" / name, name)
            count += 1
    print(f"Wrote {target} with {count} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
