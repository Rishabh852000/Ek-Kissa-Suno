"""Shared helpers: config, logging, state (history of made videos)."""
from __future__ import annotations

import json
import logging
import os
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUTPUT = ROOT / "output"
HISTORY_FILE = DATA / "history.json"

log = logging.getLogger("autoreels")


def setup_logging() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", datefmt="%H:%M:%S")


def load_config(path: str | os.PathLike = ROOT / "config.yaml") -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def env(name: str, required: bool = True) -> str:
    val = os.environ.get(name, "").strip()
    if required and not val:
        raise RuntimeError(f"Missing environment variable {name} (see README / .env.example)")
    return val


def load_env_file() -> None:
    """Load a local .env file if present (GitHub Actions uses Secrets instead)."""
    p = ROOT / ".env"
    if not p.exists():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"'))


# ---------------- history (dedup) ----------------
def load_history() -> list[dict]:
    if HISTORY_FILE.exists():
        return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    return []


def recent_titles(days: int) -> list[str]:
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    out = []
    for h in load_history():
        try:
            if datetime.fromisoformat(h["date"]) >= cutoff:
                out.append(h["topic"])
        except (KeyError, ValueError):
            continue
    return out


def add_history(entry: dict) -> None:
    DATA.mkdir(exist_ok=True)
    hist = load_history()
    entry = {"date": datetime.now(timezone.utc).isoformat(), **entry}
    hist.append(entry)
    HISTORY_FILE.write_text(json.dumps(hist[-500:], ensure_ascii=False, indent=2), encoding="utf-8")


# ---------------- ffmpeg ----------------
def run(cmd: list[str], cwd: str | os.PathLike | None = None) -> str:
    log.debug("RUN %s", " ".join(map(str, cmd)))
    p = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise RuntimeError(f"Command failed ({p.returncode}): {' '.join(map(str, cmd[:6]))}...\n{p.stderr[-3000:]}")
    return p.stdout


def media_duration(path: str | os.PathLike) -> float:
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path])
    return float(out.strip())
