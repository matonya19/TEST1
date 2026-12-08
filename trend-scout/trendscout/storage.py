"""Хранение ниш, клиентов и собранных данных в JSON-файлах (папка data/)."""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
CACHE = DATA / "cache"


def _read(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def _write(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    tmp.replace(path)


def slugify(text: str) -> str:
    table = str.maketrans("абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
                          "abvgdeejziiklmnoprstufhccss_y_eua")
    s = re.sub(r"[^a-z0-9]+", "-", text.lower().translate(table)).strip("-")
    return s or f"item-{int(datetime.now().timestamp())}"


# ---------- ниши ----------

def load_niches() -> list[dict]:
    return _read(DATA / "niches.json", [])


def save_niches(niches: list[dict]) -> None:
    _write(DATA / "niches.json", niches)


# ---------- клиенты ----------

def load_clients() -> list[dict]:
    return _read(DATA / "clients.json", [])


def save_clients(clients: list[dict]) -> None:
    _write(DATA / "clients.json", clients)


# ---------- собранные рилсы ----------

def save_dataset(niche_id: str, reels: list[dict], source: str) -> None:
    _write(CACHE / f"{niche_id}.json", {
        "niche_id": niche_id,
        "source": source,
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "reels": reels,
    })


def load_dataset(niche_id: str) -> dict | None:
    return _read(CACHE / f"{niche_id}.json", None)


# ---------- результаты ИИ ----------

def save_ai(kind: str, key: str, data: dict) -> None:
    _write(CACHE / f"ai_{kind}_{key}.json", {
        "created_at": datetime.now(timezone.utc).isoformat(), **data,
    })


def load_ai(kind: str, key: str) -> dict | None:
    return _read(CACHE / f"ai_{kind}_{key}.json", None)
