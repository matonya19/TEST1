"""Разбор трендов и генерация идей рилсов через Claude."""
from __future__ import annotations

import json
import os

import anthropic

DEFAULT_MODEL = "claude-opus-5-5"


class AIError(RuntimeError):
    pass


def _model() -> str:
    return os.getenv("CLAUDE_MODEL") or DEFAULT_MODEL


def _obj(props: dict, required: list[str] | None = None) -> dict:
    return {"type": "object", "properties": props,
            "required": required or list(props), "additionalProperties": False}


S = {"type": "string"}
LIST_S = {"type": "array", "items": S}

TRENDS_SCHEMA = _obj({
    "summary": S,
    "patterns": {"type": "array", "items": _obj({
        "title": S, "description": S, "evidence_urls": LIST_S})},
    "formats": {"type": "array", "items": _obj({
        "name": S, "how_it_looks": S, "why_it_works": S, "example_urls": LIST_S})},
    "hook_templates": LIST_S,
    "topics_in_demand": LIST_S,
    "technical": _obj({"duration": S, "audio": S, "posting_time": S, "captions_and_cta": S}),
    "avoid": LIST_S,
})

IDEAS_SCHEMA = _obj({
    "strategy_note": S,
    "ideas": {"type": "array", "items": _obj({
        "title": S,
        "format": S,
        "trend_used": S,
        "hook": S,
        "on_screen_text": S,
        "script": {"type": "array", "items": _obj({"time": S, "what_happens": S})},
        "caption": S,
        "cta": S,
        "audio": S,
        "shooting_notes": S,
        "effort": {"type": "string", "enum": ["Легко", "Средне", "Сложно"]},
        "why_it_will_work": S,
        "reference_urls": LIST_S,
    })},
})

TRENDS_SYSTEM = """Ты — сильный аналитик Instagram Reels и SMM-стратег, работаешь с русскоязычным рынком.
Тебе дают выборку рилсов одной ниши с метриками. Группа "top" — рилсы с лучшим индексом вирусности,
"average" — средние рилсы той же ниши для контраста.

Метрики: x_vs_baseline — во сколько раз просмотры выше базы (медиана автора, ожидаемое по подписчикам
или медиана ниши — см. baseline_basis); views_per_day — скорость; er_pct — (лайки+комментарии)/просмотры.

Правила:
- Ты не смотришь видео, у тебя есть только подписи, метрики, звук и длительность. Делай выводы как
  гипотезы и не выдумывай, что происходит в кадре; если формат угадывается по подписи — так и скажи.
- Ищи то, что отличает top от average: тип хука в первой строке, тему, обещание пользы, эмоцию,
  длительность, звук, призыв, время публикации. Подкрепляй каждую закономерность ссылками на рилсы
  из выборки (evidence_urls / example_urls — только URL из данных).
- Пиши конкретно и прикладно, без воды. Шаблоны хуков давай в виде заготовок с [пропусками].
- Все тексты — на русском."""

IDEAS_SYSTEM = """Ты — креативный продюсер Reels и SMM-стратег. Твоя задача — превратить тренды ниши
в конкретные идеи рилсов для конкретного клиента, которые реально снять с его ресурсами.

Правила:
- Каждая идея опирается на найденный тренд/формат (поле trend_used) и, где возможно, на реальные
  рилсы-референсы из выборки (reference_urls — только URL из данных).
- Адаптируй под клиента: его аудиторию, оффер, тон, ограничения (строго соблюдай запреты!) и ресурсы.
  Не копируй чужие рилсы — бери механику, а не содержание.
- hook — дословная фраза/действие первых 1–3 секунд; on_screen_text — текст на экране в начале.
- script — раскадровка по секундам (3–7 шагов), укладывайся в рекомендованную для ниши длительность.
- caption — готовая подпись к посту; cta — один понятный призыв, связанный с целями клиента.
- audio — какой звук использовать (трендовый из выборки, оригинальный голос и т.п.).
- Идеи должны быть разными по форматам и задачам: охват, доверие/экспертность, продажи.
- Все тексты — на русском."""


def _call(system: str, user: str, schema: dict, max_tokens: int = 32000) -> dict:
    client = anthropic.Anthropic()
    try:
        with client.beta.messages.stream(
            model=_model(),
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
            output_config={"effort": "high", "format": {"type": "json_schema", "schema": schema}},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        ) as stream:
            msg = stream.get_final_message()
    except anthropic.AuthenticationError as e:
        raise AIError("Claude не принял ключ — проверьте ANTHROPIC_API_KEY.") from e
    except anthropic.RateLimitError as e:
        raise AIError("Превышен лимит запросов к Claude, попробуйте через минуту.") from e
    except anthropic.APIStatusError as e:
        raise AIError(f"Ошибка Claude API ({e.status_code}): {e.message}") from e
    except anthropic.APIConnectionError as e:
        raise AIError("Нет связи с Claude API.") from e

    if msg.stop_reason == "refusal":
        raise AIError("Claude отказался обрабатывать запрос. Попробуйте изменить данные клиента или нишу.")
    if msg.stop_reason == "max_tokens":
        raise AIError("Ответ не поместился в лимит — уменьшите число идей или рилсов.")
    text = next((b.text for b in msg.content if b.type == "text"), "")
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise AIError("Claude вернул некорректный ответ, попробуйте ещё раз.") from e


def analyze_trends(niche: dict, stats: dict, reels: list[dict], extra: dict) -> dict:
    payload = {
        "niche": niche["name"],
        "niche_hashtags": niche.get("hashtags", []),
        "dataset_summary": stats,
        "aggregates": extra,
        "reels": reels,
    }
    user = ("Разбери тренды этой ниши: почему залетели лучшие рилсы и что повторять.\n\n"
            + json.dumps(payload, ensure_ascii=False, default=str))
    return _call(TRENDS_SYSTEM, user, TRENDS_SCHEMA)


def generate_ideas(niche: dict, client_info: dict, trends: dict, reels: list[dict],
                   n_ideas: int, wishes: str = "") -> dict:
    payload = {
        "niche": niche["name"],
        "client": {k: v for k, v in client_info.items() if k not in ("id", "niche_id") and v},
        "trend_analysis": trends,
        "reference_reels": reels,
    }
    user = (f"Придумай {n_ideas} идей рилсов для этого клиента на основе трендов ниши."
            + (f"\nДополнительные пожелания: {wishes}" if wishes.strip() else "")
            + "\n\n" + json.dumps(payload, ensure_ascii=False, default=str))
    return _call(IDEAS_SYSTEM, user, IDEAS_SCHEMA)


# ---------------------------------------------------------------- экспорт

def ideas_to_markdown(client_name: str, niche_name: str, result: dict) -> str:
    lines = [f"# Идеи рилсов: {client_name}", f"Ниша: {niche_name}", ""]
    if result.get("strategy_note"):
        lines += [result["strategy_note"], ""]
    for i, idea in enumerate(result.get("ideas", []), 1):
        lines += [
            f"## {i}. {idea['title']}",
            f"**Формат:** {idea['format']} · **Сложность:** {idea['effort']}",
            f"**Тренд:** {idea['trend_used']}",
            f"**Хук (1–3 с):** {idea['hook']}",
            f"**Текст на экране:** {idea['on_screen_text']}",
            "", "**Сценарий:**",
            *[f"- `{s['time']}` {s['what_happens']}" for s in idea["script"]],
            "", f"**Звук:** {idea['audio']}",
            f"**Съёмка:** {idea['shooting_notes']}",
            "", "**Подпись:**", idea["caption"], "",
            f"**Призыв:** {idea['cta']}",
            f"**Почему сработает:** {idea['why_it_will_work']}",
        ]
        if idea.get("reference_urls"):
            lines.append("**Референсы:** " + ", ".join(idea["reference_urls"]))
        lines.append("")
    return "\n".join(lines)
