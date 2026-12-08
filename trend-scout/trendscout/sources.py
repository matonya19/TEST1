"""Источники данных о рилсах: Apify (реальный Instagram), загрузка файла, демо.

Все источники приводят рилс к единому словарю:
    id, url, author, caption, published_at (ISO, UTC), views, likes, comments,
    duration, hashtags, audio, audio_original, followers, source, thumbnail
"""
from __future__ import annotations

import io
import json
import random
import re
from datetime import datetime, timedelta, timezone

import pandas as pd
import requests

APIFY_URL = "https://api.apify.com/v2/acts/{actor}/run-sync-get-dataset-items"
HASHTAG_ACTOR = "apify~instagram-hashtag-scraper"
REEL_ACTOR = "apify~instagram-reel-scraper"
PROFILE_ACTOR = "apify~instagram-profile-scraper"

HASHTAG_RE = re.compile(r"#([\w\d_]+)", re.UNICODE)


class SourceError(RuntimeError):
    pass


# ---------------------------------------------------------------- utils

def _int(v) -> int | None:
    try:
        return int(float(v)) if v not in (None, "") else None
    except (TypeError, ValueError):
        return None


def _float(v) -> float | None:
    try:
        return float(v) if v not in (None, "") else None
    except (TypeError, ValueError):
        return None


def _iso(v) -> str | None:
    if v in (None, ""):
        return None
    if isinstance(v, (int, float)):
        return datetime.fromtimestamp(v, timezone.utc).isoformat()
    try:
        ts = pd.Timestamp(v)
    except (ValueError, TypeError):
        return None
    if ts.tzinfo is None:
        ts = ts.tz_localize("UTC")
    return ts.tz_convert("UTC").isoformat()


def normalize_apify(item: dict, source: str = "") -> dict | None:
    """Рилс из выдачи Apify-скраперов Instagram → единый формат. Не видео — None."""
    is_video = (
        item.get("type") == "Video"
        or item.get("productType") == "clips"
        or item.get("videoPlayCount") or item.get("videoViewCount")
    )
    if not is_video:
        return None
    views = _int(item.get("videoPlayCount")) or _int(item.get("videoViewCount")) or _int(item.get("playCount"))
    if not views:
        return None
    caption = item.get("caption") or ""
    music = item.get("musicInfo") or {}
    if music.get("uses_original_audio"):
        audio = "Оригинальный звук"
    else:
        audio = " — ".join(x for x in (music.get("artist_name"), music.get("song_name")) if x) or None
    code = item.get("shortCode") or item.get("code")
    owner = item.get("ownerUsername") or (item.get("owner") or {}).get("username") or ""
    return {
        "id": str(item.get("id") or code or item.get("url")),
        "url": item.get("url") or (f"https://www.instagram.com/reel/{code}/" if code else ""),
        "author": owner,
        "caption": caption,
        "published_at": _iso(item.get("timestamp") or item.get("takenAt")),
        "views": views,
        "likes": max(_int(item.get("likesCount")) or 0, 0),
        "comments": _int(item.get("commentsCount")) or 0,
        "duration": _float(item.get("videoDuration")),
        "hashtags": item.get("hashtags") or HASHTAG_RE.findall(caption),
        "audio": audio,
        "audio_original": bool(music.get("uses_original_audio")) if music else None,
        "followers": _int(item.get("ownerFollowersCount") or (item.get("owner") or {}).get("followersCount")),
        "source": source,
        "thumbnail": item.get("displayUrl"),
    }


# ---------------------------------------------------------------- Apify

def _run_actor(actor: str, payload: dict, token: str, timeout: int = 900) -> list[dict]:
    try:
        r = requests.post(
            APIFY_URL.format(actor=actor),
            headers={"Authorization": f"Bearer {token}"},
            json=payload, timeout=timeout,
        )
    except requests.RequestException as e:
        raise SourceError(f"Apify недоступен: {e}") from e
    if r.status_code in (401, 403):
        raise SourceError("Apify отклонил токен — проверьте APIFY_TOKEN.")
    if r.status_code == 402:
        raise SourceError("На счёте Apify закончились средства или лимит тарифа.")
    if r.status_code >= 400:
        raise SourceError(f"Apify вернул ошибку {r.status_code}: {r.text[:300]}")
    data = r.json()
    return data if isinstance(data, list) else []


def fetch_apify(niche: dict, token: str, *, per_hashtag: int = 50, per_account: int = 30,
                with_followers: bool = True, progress=None) -> list[dict]:
    """Собирает рилсы по хэштегам и референс-аккаунтам ниши."""
    if not token:
        raise SourceError("Не задан APIFY_TOKEN.")
    say = progress or (lambda *_: None)
    reels: dict[str, dict] = {}

    tags = [t.strip().lstrip("#") for t in niche.get("hashtags", []) if t.strip()]
    if tags:
        say(f"Собираю рилсы по хэштегам: {', '.join('#' + t for t in tags)}")
        items = _run_actor(HASHTAG_ACTOR, {
            "hashtags": tags, "resultsLimit": per_hashtag, "resultsType": "reels",
        }, token)
        for it in items:
            src = "#" + (it.get("inputUrl", "").rstrip("/").rsplit("/", 1)[-1] or "хэштег")
            r = normalize_apify(it, src)
            if r:
                reels[r["id"]] = r

    accounts = [a.strip().lstrip("@") for a in niche.get("accounts", []) if a.strip()]
    if accounts:
        say(f"Собираю рилсы аккаунтов: {', '.join('@' + a for a in accounts)}")
        items = _run_actor(REEL_ACTOR, {"username": accounts, "resultsLimit": per_account}, token)
        for it in items:
            r = normalize_apify(it, "@" + (it.get("ownerUsername") or "аккаунт"))
            if r:
                reels[r["id"]] = r

    if with_followers and reels:
        authors = sorted({r["author"] for r in reels.values() if r["author"] and not r["followers"]})
        if authors:
            say(f"Узнаю число подписчиков у {len(authors)} авторов")
            followers = {}
            for i in range(0, len(authors), 100):
                for p in _run_actor(PROFILE_ACTOR, {"usernames": authors[i:i + 100]}, token):
                    if p.get("username"):
                        followers[p["username"]] = _int(p.get("followersCount"))
            for r in reels.values():
                r["followers"] = r["followers"] or followers.get(r["author"])

    return list(reels.values())


# ---------------------------------------------------------------- файл

COLUMN_ALIASES = {
    "url": ["url", "ссылка", "link"],
    "author": ["author", "автор", "username", "ownerusername", "аккаунт"],
    "caption": ["caption", "подпись", "описание", "text", "текст"],
    "published_at": ["published_at", "дата", "date", "timestamp", "опубликовано"],
    "views": ["views", "просмотры", "videoplaycount", "plays", "videoviewcount"],
    "likes": ["likes", "лайки", "likescount"],
    "comments": ["comments", "комментарии", "commentscount"],
    "duration": ["duration", "длительность", "videoduration"],
    "followers": ["followers", "подписчики", "followerscount"],
    "audio": ["audio", "звук", "музыка"],
}


def parse_upload(name: str, raw: bytes) -> list[dict]:
    """CSV/Excel со столбцами (см. README) или JSON-выгрузка из Apify."""
    lower = name.lower()
    if lower.endswith(".json"):
        data = json.loads(raw.decode("utf-8"))
        items = data if isinstance(data, list) else data.get("reels") or data.get("items") or []
        out = []
        for it in items:
            r = normalize_apify(it, "файл") if "videoPlayCount" in it or "type" in it else None
            if r is None and "views" in it:
                r = _row_to_reel(it)
            if r:
                out.append(r)
        return out
    if lower.endswith((".xlsx", ".xls")):
        df = pd.read_excel(io.BytesIO(raw))
    else:
        text = raw.decode("utf-8-sig")
        df = pd.read_csv(io.StringIO(text), sep=None, engine="python")
    df.columns = [str(c).strip().lower() for c in df.columns]
    rename = {}
    for target, aliases in COLUMN_ALIASES.items():
        for a in aliases:
            if a in df.columns and target not in rename.values():
                rename[a] = target
                break
    df = df.rename(columns=rename)
    if "views" not in df.columns:
        raise SourceError("В файле нет столбца с просмотрами (views / просмотры).")
    return [r for r in (_row_to_reel(row) for row in df.to_dict("records")) if r]


def _row_to_reel(row: dict) -> dict | None:
    views = _int(row.get("views"))
    if not views:
        return None
    caption = str(row.get("caption") or "")
    if caption == "nan":
        caption = ""
    url = str(row.get("url") or "")
    return {
        "id": url or f"row-{abs(hash((caption, views)))}",
        "url": url,
        "author": str(row.get("author") or "").lstrip("@"),
        "caption": caption,
        "published_at": _iso(row.get("published_at")) or datetime.now(timezone.utc).isoformat(),
        "views": views,
        "likes": _int(row.get("likes")) or 0,
        "comments": _int(row.get("comments")) or 0,
        "duration": _float(row.get("duration")),
        "hashtags": HASHTAG_RE.findall(caption),
        "audio": (str(row["audio"]) if row.get("audio") not in (None, "") else None),
        "audio_original": None,
        "followers": _int(row.get("followers")),
        "source": "файл",
        "thumbnail": None,
    }


# ---------------------------------------------------------------- демо

# (шаблон, «сила» хука) — сильные хуки в демо залетают чаще, чтобы аналитике было что найти
DEMO_HOOKS = [
    ("3 ошибки, которые все делают про {t}", 2.6),
    ("Никто не говорит вам правду про {t}", 2.9),
    ("POV: вы впервые пробуете {t}", 1.8),
    ("Как я разобралась с темой «{t}» за 30 дней", 1.5),
    ("Не делайте так, если думаете про {t} ❌", 2.4),
    ("До / после: {t} — разница огромная", 2.2),
    ("Сохраняй, чтобы не забыть: {t} — пошаговая инструкция", 2.0),
    ("Почему {t} не работает у 90% людей?", 2.3),
    ("Наша обычная рабочая неделя и {t}", 0.7),
    ("Ответ на частый вопрос про {t}", 1.0),
    ("Немного о нас и {t} 💛", 0.6),
    ("Акция месяца! {t} со скидкой", 0.5),
]
DEMO_AUDIO = ["Оригинальный звук", "Оригинальный звук", "Оригинальный звук",
              "Lizzo — About Damn Time", "Тренд: «Я не такая» remix", "Miyagi — Kosandra",
              "Тренд: lo-fi beat 2026", "Ed Sheeran — Azizam"]


def demo_reels(niche: dict, days: int = 30, n: int = 140) -> list[dict]:
    rng = random.Random(niche.get("id", "demo"))
    topics = niche.get("topics") or niche.get("keywords") or ["тему ниши"]
    tags = niche.get("hashtags") or ["тренды"]
    now = datetime.now(timezone.utc)
    authors = [(f"{niche.get('id', 'demo')}_{name}", rng.choice([2_500, 8_000, 15_000, 40_000, 120_000, 600_000]))
               for name in ["studio", "expert", "pro", "daily", "club", "lab", "school", "blog",
                            "coach", "team", "life", "official"]]
    trend_audio = rng.choice(DEMO_AUDIO[3:])
    out = []
    for i in range(n):
        author, followers = rng.choice(authors)
        hook, power = rng.choice(DEMO_HOOKS)
        topic = rng.choice(topics)
        duration = rng.choice([7, 9, 12, 15, 18, 22, 28, 35, 45, 58, 75, 90])
        audio = rng.choice(DEMO_AUDIO)
        dur_k = 1.4 if 7 <= duration <= 22 else (1.0 if duration <= 45 else 0.7)
        audio_k = 1.8 if audio == trend_audio else 1.0
        age = rng.uniform(0.3, days)
        base = followers * rng.uniform(0.08, 0.35)
        luck = rng.lognormvariate(0, 0.7)
        views = int(base * power * dur_k * audio_k * luck * min(1.0, 0.35 + age / 4))
        if rng.random() < 0.04:  # редкие «ракеты»
            views *= rng.randint(8, 20)
        er = rng.uniform(0.02, 0.09) * (1.3 if power > 2 else 1)
        likes = int(views * er)
        comments = int(likes * rng.uniform(0.02, 0.12) * (2.5 if "?" in hook else 1))
        caption = (hook.format(t=topic) + "\n\n" + rng.choice([
            "Пишите в комментариях, что думаете 👇", "Сохраняйте и отправьте подруге",
            "Запись в директ", "Больше полезного — в профиле", ""]) + "\n"
                   + " ".join("#" + t for t in rng.sample(tags, k=min(3, len(tags)))))
        out.append({
            "id": f"demo-{niche.get('id')}-{i}",
            "url": f"https://www.instagram.com/reel/DEMO{i:04d}/",
            "author": author,
            "caption": caption,
            "published_at": (now - timedelta(days=age)).isoformat(),
            "views": max(views, 120),
            "likes": likes,
            "comments": comments,
            "duration": float(duration),
            "hashtags": HASHTAG_RE.findall(caption),
            "audio": audio,
            "audio_original": audio == "Оригинальный звук",
            "followers": followers,
            "source": "демо",
            "thumbnail": None,
        })
    return out
