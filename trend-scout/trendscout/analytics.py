"""Оценка вирусности рилсов и поиск закономерностей."""
from __future__ import annotations

import re
from collections import Counter

import numpy as np
import pandas as pd

WEEKDAYS = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]

# Эвристическая разметка хуков по первой строке подписи (ИИ потом разбирает глубже)
HOOK_RULES = [
    ("Список / «N ошибок»", r"^\s*(топ[- ]?)?\d+\s+(ошиб|способ|причин|совет|шаг|правил|вещ|признак|лайфхак|секрет|прием|приём|фраз|продукт|упражнен)"),
    ("Разоблачение / «правда про»", r"(никто не (говорит|расскажет)|правд[аы] (о|про)|миф|на самом деле|вас обманывают|честно)"),
    ("Запрет / «не делайте»", r"(^|\s)(не (делай|делайте|покупай|покупайте|пейте|ешьте)|никогда не|стоп)"),
    ("Вопрос", r"\?"),
    ("POV / ситуация", r"(^|\s)(pov|пов|когда ты|когда вы)\b"),
    ("До / после", r"(до\s*/?\s*после|результат|было\s*/?\s*стало)"),
    ("Личная история", r"(^|\s)(как я|я \w+ла|моя история|мой опыт|я попробовал)"),
    ("Инструкция / сохраняй", r"(сохран|инструкц|пошагов|гайд|чек-?лист|как (сделать|выбрать|правильно))"),
    ("Продающий / акция", r"(акци|скидк|запис[ьы]|цена|прайс|бронир|успей)"),
]


def hook_type(caption: str) -> str:
    first = (caption or "").strip().split("\n", 1)[0].lower()
    for name, pattern in HOOK_RULES:
        if re.search(pattern, first):
            return name
    return "Другое"


def first_line(caption: str, limit: int = 120) -> str:
    line = (caption or "").strip().split("\n", 1)[0]
    return line if len(line) <= limit else line[: limit - 1] + "…"


def duration_bucket(d) -> str:
    if d is None or pd.isna(d):
        return "нет данных"
    for edge, label in [(10, "до 10 с"), (20, "10–20 с"), (40, "20–40 с"), (60, "40–60 с"), (90, "60–90 с")]:
        if d < edge:
            return label
    return "90+ с"


DURATION_ORDER = ["до 10 с", "10–20 с", "20–40 с", "40–60 с", "60–90 с", "90+ с", "нет данных"]


def build_frame(reels: list[dict], *, period_days: int, tz: str = "Europe/Moscow",
                keywords: list[str] | None = None, keyword_filter: bool = False,
                min_views: int = 0) -> pd.DataFrame:
    if not reels:
        return pd.DataFrame()
    df = pd.DataFrame(reels)
    df["published_at"] = pd.to_datetime(df["published_at"], utc=True, errors="coerce")
    df = df.dropna(subset=["published_at"])
    now = pd.Timestamp.now(tz="UTC")
    df = df[df["published_at"] >= now - pd.Timedelta(days=period_days)].copy()
    if keyword_filter and keywords:
        kw = [k.lower() for k in keywords if k.strip()]
        text = (df["caption"].fillna("") + " " + df["hashtags"].apply(lambda h: " ".join(h or []))).str.lower()
        df = df[text.apply(lambda t: any(k in t for k in kw))]
    df = df[df["views"] >= min_views]
    if df.empty:
        return df

    for col in ("views", "likes", "comments"):
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
    df["followers"] = pd.to_numeric(df.get("followers"), errors="coerce")
    df["duration"] = pd.to_numeric(df.get("duration"), errors="coerce")

    df["age_days"] = ((now - df["published_at"]).dt.total_seconds() / 86400).clip(lower=0.25)
    df["views_per_day"] = df["views"] / df["age_days"]
    df["er"] = (df["likes"] + df["comments"]) / df["views"].clip(lower=1)
    df["comment_rate"] = df["comments"] / df["views"].clip(lower=1)

    # --- база, с которой сравниваем просмотры ---
    # 1) медиана автора, если у него в выборке ≥3 рилса;
    # 2) иначе подписчики × типичная для ниши доля «просмотры/подписчики»;
    # 3) иначе медиана ниши.
    niche_median = df["views"].median()
    counts = df.groupby("author")["views"].transform("count")
    author_median = df.groupby("author")["views"].transform("median")
    ratio = (df["views"] / df["followers"]).replace([np.inf, -np.inf], np.nan)
    typical_ratio = ratio.median() if ratio.notna().any() else np.nan

    baseline = pd.Series(niche_median, index=df.index, dtype=float)
    basis = pd.Series("медиана ниши", index=df.index)
    has_f = df["followers"].fillna(0) > 0
    if not np.isnan(typical_ratio):
        baseline[has_f] = df.loc[has_f, "followers"] * typical_ratio
        basis[has_f] = "подписчики"
    many = counts >= 3
    baseline[many] = author_median[many]
    basis[many] = "медиана автора"
    df["baseline"] = baseline.clip(lower=1)
    df["baseline_basis"] = basis
    df["x_baseline"] = df["views"] / df["baseline"]
    df["views_to_followers"] = ratio

    # --- индекс вирусности 0–100 ---
    # 50% — во сколько раз рилс обогнал свою базу, 30% — скорость набора просмотров,
    # 20% — вовлечённость. Каждый фактор берём в логарифме относительно медианы ниши.
    def rel(s: pd.Series) -> pd.Series:
        m = s.median()
        return np.log2((s / m).clip(lower=1e-3)) if m and m > 0 else pd.Series(0.0, index=s.index)

    raw = 0.5 * np.log2(df["x_baseline"].clip(lower=1e-3)) + 0.3 * rel(df["views_per_day"]) + 0.2 * rel(df["er"])
    df["score"] = (raw.rank(pct=True) * 100).round().astype(int)

    local = df["published_at"].dt.tz_convert(tz)
    df["weekday"] = local.dt.weekday.map(lambda d: WEEKDAYS[d])
    df["hour"] = local.dt.hour
    df["hook_type"] = df["caption"].apply(hook_type)
    df["hook"] = df["caption"].apply(first_line)
    df["duration_bucket"] = df["duration"].apply(duration_bucket)
    return df.sort_values("score", ascending=False).reset_index(drop=True)


def mark_viral(df: pd.DataFrame, multiplier: float, min_views: int) -> pd.DataFrame:
    if df.empty:
        return df
    df = df.copy()
    df["viral"] = (df["x_baseline"] >= multiplier) & (df["views"] >= min_views)
    return df


def group_stats(df: pd.DataFrame, col: str, order: list | None = None) -> pd.DataFrame:
    """Сравнение групп: сколько рилсов, медианный «×к базе», доля залетевших."""
    g = df.groupby(col).agg(
        рилсов=("views", "size"),
        медиана_x=("x_baseline", "median"),
        медиана_просмотров=("views", "median"),
        доля_залетевших=("viral", "mean"),
    ).reset_index()
    g["медиана_x"] = g["медиана_x"].round(2)
    g["доля_залетевших"] = (g["доля_залетевших"] * 100).round(0)
    if order:
        g[col] = pd.Categorical(g[col], categories=[o for o in order if o in set(g[col])], ordered=True)
        g = g.sort_values(col)
    else:
        g = g.sort_values("медиана_x", ascending=False)
    return g


def hashtag_lift(df: pd.DataFrame, min_count: int = 3, top: int = 15) -> pd.DataFrame:
    """Хэштеги, которые чаще встречаются у залетевших рилсов, чем в среднем."""
    total = Counter(t.lower() for tags in df["hashtags"] for t in set(tags or []))
    viral = Counter(t.lower() for tags in df.loc[df["viral"], "hashtags"] for t in set(tags or []))
    n, nv = len(df), max(int(df["viral"].sum()), 1)
    rows = []
    for tag, c in total.items():
        if c < min_count:
            continue
        rows.append({"хэштег": "#" + tag, "рилсов": c, "у залетевших": viral.get(tag, 0),
                     "лифт": round((viral.get(tag, 0) / nv) / (c / n), 2)})
    return pd.DataFrame(rows).sort_values(["лифт", "рилсов"], ascending=False).head(top) if rows else pd.DataFrame()


def trending_audio(df: pd.DataFrame, top: int = 10) -> pd.DataFrame:
    d = df[df["audio"].notna() & (df["audio"] != "Оригинальный звук")]
    if d.empty:
        return pd.DataFrame()
    g = d.groupby("audio").agg(рилсов=("views", "size"), авторов=("author", "nunique"),
                               медиана_x=("x_baseline", "median"), залетело=("viral", "sum"))
    g = g[g["рилсов"] >= 2].sort_values(["залетело", "медиана_x"], ascending=False).head(top)
    g["медиана_x"] = g["медиана_x"].round(2)
    return g.reset_index().rename(columns={"audio": "звук"})


def summary(df: pd.DataFrame) -> dict:
    return {
        "reels": int(len(df)),
        "authors": int(df["author"].nunique()),
        "viral": int(df["viral"].sum()),
        "median_views": int(df["views"].median()),
        "median_er": float(df["er"].median()),
    }


def reels_for_ai(df: pd.DataFrame, top: int = 25, baseline: int = 10) -> list[dict]:
    """Лучшие рилсы + несколько средних для контраста — компактно для промпта."""
    def row(r):
        return {
            "url": r["url"], "author": r["author"], "group": r["_group"],
            "caption": (r["caption"] or "")[:600],
            "views": int(r["views"]), "x_vs_baseline": round(float(r["x_baseline"]), 2),
            "baseline_basis": r["baseline_basis"],
            "views_per_day": int(r["views_per_day"]), "er_pct": round(float(r["er"]) * 100, 2),
            "comments": int(r["comments"]),
            "duration_sec": None if pd.isna(r["duration"]) else int(r["duration"]),
            "audio": r["audio"], "posted": f"{r['weekday']} {int(r['hour']):02d}:00",
            "followers": None if pd.isna(r["followers"]) else int(r["followers"]),
            "heuristic_hook_type": r["hook_type"],
        }
    best = df.head(top).assign(_group="top")
    rest = df.iloc[top:]
    mid = rest.iloc[len(rest) // 3: len(rest) // 3 + baseline].assign(_group="average") if len(rest) else rest
    return [row(r) for _, r in pd.concat([best, mid]).iterrows()]
