import argparse
import hashlib
import json
import os
import shutil
import tempfile
from pathlib import Path

DEFAULTS = {
    "ARC_TOLERANT_TOOL_PROTOCOL": "0",
    "ARC_EXTEND_OWNED_BACKEND": "0",
    "ARC_VERIFY_BACKEND_LOAD": "0",
    "ARC_EXACT_NAMES": "0",
    "ARC_OPENAI_API_MODE": "chat_completions",
    "OPENAI_PROVIDER": "deepseek",
}
MODEL_SETTINGS = {
    "MODEL": "deepseek-flash",
    "ARC_OPENAI_DISABLE_THINKING": "1",
}
RUNNER_ENTRIES = {".arc", ".git", "requirements"}
GENERATED_DIRS = {"node_modules", "dist"}
MANIFEST = Path(__file__).with_name("blank_scaffold.json")


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _output_dir(argv: list[str]) -> Path | None:
    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument("-o", "--output-dir")
    known, _ = parser.parse_known_args(argv)
    return Path(known.output_dir).resolve() if known.output_dir else None


def set_aside_blank_scaffold(output: Path) -> None:
    if not output.is_dir():
        return
    entries = [entry for entry in output.iterdir() if entry.name not in RUNNER_ENTRIES]
    if not entries:
        return
    known = json.loads(MANIFEST.read_text(encoding="utf-8"))
    files = []
    for entry in entries:
        files.extend([entry] if entry.is_file() else (p for p in entry.rglob("*") if p.is_file()))
    unknown = sorted(
        relative.as_posix()
        for relative, path in ((p.relative_to(output), p) for p in files)
        if not GENERATED_DIRS.intersection(relative.parts)
        and known.get(relative.as_posix()) != _digest(path)
    )
    if unknown:
        print(f"[submission] Existing application kept as baseline ({len(unknown)} files differ "
              f"from the blank scaffold, e.g. {', '.join(unknown[:5])})", flush=True)
        return
    backup = Path(tempfile.mkdtemp(prefix="arc-blank-scaffold-"))
    for entry in entries:
        shutil.move(str(entry), str(backup / entry.name))
    print(f"[submission] Unmodified blank scaffold moved to {backup}; ARC will seed its own template", flush=True)


def apply(argv: list[str]) -> None:
    for key, value in DEFAULTS.items():
        os.environ.setdefault(key, value)
    print(f"[submission] platform MODEL={os.environ.get('MODEL', '')!r}", flush=True)
    os.environ.update(MODEL_SETTINGS)
    names = [*DEFAULTS, *MODEL_SETTINGS]
    print("[submission] " + " ".join(f"{key}={os.environ[key]}" for key in names), flush=True)
    output = _output_dir(argv)
    if output and "--resume" not in argv and "--retry-failed" not in argv:
        set_aside_blank_scaffold(output)
