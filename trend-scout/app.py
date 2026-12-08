"""Trend Scout — анализ трендов Instagram Reels по нишам и идеи рилсов для клиентов.

Запуск:  streamlit run app.py
"""
from __future__ import annotations

import os
from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

from trendscout import ai, analytics, sources, storage

load_dotenv()
st.set_page_config(page_title="Trend Scout — тренды Reels", page_icon="🔥", layout="wide")

BLUE, ORANGE = "#257de0", "#f47230"
TZ = os.getenv("TIMEZONE", "Europe/Moscow")


def secret(name: str) -> str:
    try:
        return st.secrets.get(name, "") or os.getenv(name, "")
    except Exception:  # secrets.toml отсутствует
        return os.getenv(name, "")


if secret("ANTHROPIC_API_KEY"):
    os.environ["ANTHROPIC_API_KEY"] = secret("ANTHROPIC_API_KEY")


def fmt_int(n) -> str:
    if n is None or pd.isna(n):
        return "—"
    n = float(n)
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f} млн".replace(".", ",")
    if n >= 1_000:
        return f"{n / 1_000:.1f} тыс".replace(".", ",")
    return f"{int(n)}"


def bar(df: pd.DataFrame, x: str, y: str, title: str, hover: list[str], horizontal: bool = False):
    if horizontal:
        df = df.iloc[::-1]
        fig = px.bar(df, x=y, y=x, title=title, hover_data=hover, orientation="h")
        fig.update_layout(xaxis_title="медиана × к базе", yaxis_title=None)
        fig.update_xaxes(gridcolor="rgba(128,128,128,0.15)")
    else:
        fig = px.bar(df, x=x, y=y, title=title, hover_data=hover)
        fig.update_layout(yaxis_title="медиана × к базе", xaxis_title=None)
        fig.update_yaxes(gridcolor="rgba(128,128,128,0.15)")
    fig.update_traces(marker_color=BLUE, marker_line_width=0)
    fig.update_layout(height=320, margin=dict(l=10, r=10, t=50, b=10), bargap=0.35, showlegend=False)
    return fig


# ================================================================ боковая панель

niches = storage.load_niches()
clients = storage.load_clients()

with st.sidebar:
    st.title("🔥 Trend Scout")
    if not niches:
        st.warning("Добавьте нишу на вкладке «Ниши и клиенты».")
        niche = None
    else:
        niche_names = {n["name"]: n for n in niches}
        niche = niche_names[st.selectbox("Ниша", list(niche_names))]

    st.subheader("Параметры анализа")
    period = st.select_slider("Период", options=[7, 14, 30, 60, 90], value=30,
                              format_func=lambda d: f"{d} дней")
    multiplier = st.slider("«Залетел», если просмотры выше базы в", 1.5, 10.0, 3.0, 0.5,
                           format="%.1f раз")
    min_views = st.number_input("Минимум просмотров", 0, 10_000_000, 5_000, step=1_000)
    kw_filter = st.toggle("Только рилсы с ключевыми словами ниши", value=False,
                          help="Хэштеги часто приносят нерелевантные рилсы. "
                               "Фильтр оставит только те, где в подписи есть ключевые слова ниши.")
    st.caption("База — медиана просмотров автора (если у него ≥3 рилса в выборке), "
               "иначе ожидаемые просмотры по числу подписчиков, иначе медиана ниши.")

if niche is None:
    tab_cfg, = st.tabs(["⚙️ Ниши и клиенты"])
    tabs = None
else:
    tabs = st.tabs(["📈 Тренды", "🧠 Разбор ИИ", "💡 Идеи для клиента", "⚙️ Ниши и клиенты"])
    tab_trends, tab_ai, tab_ideas, tab_cfg = tabs

# ================================================================ данные

df = pd.DataFrame()
dataset = storage.load_dataset(niche["id"]) if niche else None
if dataset:
    df = analytics.build_frame(dataset["reels"], period_days=period, tz=TZ,
                               keywords=niche.get("keywords"), keyword_filter=kw_filter)
    df = analytics.mark_viral(df, multiplier, min_views)

# ================================================================ Тренды

if tabs:
    with tab_trends:
        st.header(f"Тренды: {niche['name']}")

        with st.expander("📥 Собрать данные", expanded=dataset is None):
            src = st.radio("Источник", ["Instagram через Apify", "Загрузить файл", "Демо-данные"],
                           horizontal=True)
            if src == "Instagram через Apify":
                st.caption(f"Хэштеги: {', '.join('#' + h for h in niche.get('hashtags', [])) or '—'} · "
                           f"Аккаунты: {', '.join('@' + a for a in niche.get('accounts', [])) or '—'} "
                           "(редактируются на вкладке «Ниши и клиенты»)")
                c1, c2, c3 = st.columns(3)
                per_tag = c1.number_input("Рилсов на хэштег", 10, 500, 60, step=10)
                per_acc = c2.number_input("Рилсов на аккаунт", 5, 200, 30, step=5)
                with_f = c3.toggle("Узнавать подписчиков авторов", value=True,
                                   help="Точнее определяет «залёт», но стоит дополнительных запусков Apify.")
                token = secret("APIFY_TOKEN")
                if not token:
                    st.info("Чтобы собирать реальные данные, добавьте APIFY_TOKEN: «Manage app» → ⋮ → Settings → Secrets.")
                est = len(niche.get("hashtags", [])) * per_tag + len(niche.get("accounts", [])) * per_acc
                st.caption(f"Ориентировочно до {est} рилсов. Apify берёт плату за каждый результат, "
                           "стоимость смотрите в тарифе скрапера.")
                if st.button("Собрать", type="primary", disabled=not token):
                    with st.status("Собираю данные из Instagram…", expanded=True) as status:
                        try:
                            reels = sources.fetch_apify(niche, token, per_hashtag=per_tag,
                                                        per_account=per_acc, with_followers=with_f,
                                                        progress=st.write)
                        except sources.SourceError as e:
                            status.update(label="Не удалось собрать данные", state="error")
                            st.error(str(e))
                        else:
                            storage.save_dataset(niche["id"], reels, "Apify")
                            status.update(label=f"Готово: {len(reels)} рилсов", state="complete")
                            st.rerun()
            elif src == "Загрузить файл":
                st.caption("CSV/Excel со столбцами: url, author, caption, published_at, views, likes, "
                           "comments, duration, followers, audio (обязателен только views) "
                           "или JSON-выгрузка из Apify.")
                up = st.file_uploader("Файл", type=["csv", "xlsx", "xls", "json"])
                if up and st.button("Загрузить", type="primary"):
                    try:
                        reels = sources.parse_upload(up.name, up.getvalue())
                    except (sources.SourceError, ValueError) as e:
                        st.error(f"Не получилось прочитать файл: {e}")
                    else:
                        storage.save_dataset(niche["id"], reels, f"файл {up.name}")
                        st.success(f"Загружено рилсов: {len(reels)}")
                        st.rerun()
            else:
                st.caption("Сгенерированные данные, чтобы посмотреть, как работает приложение. "
                           "Это не реальные рилсы.")
                if st.button("Сгенерировать демо", type="primary"):
                    storage.save_dataset(niche["id"], sources.demo_reels(niche), "демо")
                    st.rerun()

        if dataset:
            collected = datetime.fromisoformat(dataset["collected_at"]).astimezone()
            st.caption(f"Данные: {dataset['source']} · собраны {collected:%d.%m.%Y %H:%M} · "
                       f"всего {len(dataset['reels'])} рилсов, в анализе за {period} дней — {len(df)}")
            if dataset["source"] == "демо":
                st.warning("Сейчас показаны демо-данные, а не реальные рилсы.")

        if df.empty:
            st.info("Нет данных для анализа. Соберите рилсы или ослабьте фильтры слева.")
        else:
            s = analytics.summary(df)
            k = st.columns(5)
            k[0].metric("Рилсов", s["reels"])
            k[1].metric("Авторов", s["authors"])
            k[2].metric("Залетело", s["viral"], help=f"Просмотры ≥ {multiplier:g}× базы и ≥ {min_views} просмотров")
            k[3].metric("Медиана просмотров", fmt_int(s["median_views"]))
            k[4].metric("Медиана ER", f"{s['median_er'] * 100:.1f}%")

            st.subheader("Топ рилсов по индексу вирусности")
            only_viral = st.toggle("Показывать только залетевшие", value=False)
            view = df[df["viral"]] if only_viral else df
            table = pd.DataFrame({
                "Индекс": view["score"],
                "🔥": view["viral"].map({True: "🔥", False: ""}),
                "Хук (1-я строка)": view["hook"],
                "Автор": "@" + view["author"],
                "Просмотры": view["views"].astype(int),
                "× к базе": view["x_baseline"].round(1),
                "База": view["baseline_basis"],
                "Просм./день": view["views_per_day"].round(0).astype(int),
                "ER, %": (view["er"] * 100).round(1),
                "Комм.": view["comments"].astype(int),
                "Длит., с": view["duration"],
                "Тип хука": view["hook_type"],
                "Звук": view["audio"],
                "Дата": view["published_at"].dt.tz_convert(TZ).dt.strftime("%d.%m %H:%M"),
                "Ссылка": view["url"],
            })
            st.dataframe(
                table, hide_index=True, use_container_width=True, height=420,
                column_config={
                    "Индекс": st.column_config.ProgressColumn("Индекс", min_value=0, max_value=100, format="%d"),
                    "Ссылка": st.column_config.LinkColumn("Ссылка", display_text="открыть"),
                    "Просмотры": st.column_config.NumberColumn(format="localized"),
                },
            )
            st.download_button("Скачать таблицу (CSV)", table.to_csv(index=False).encode("utf-8-sig"),
                               file_name=f"reels_{niche['id']}.csv", mime="text/csv")

            st.subheader("Что работает в нише")
            c1, c2 = st.columns(2)
            hooks = analytics.group_stats(df, "hook_type")
            c1.plotly_chart(bar(hooks, "hook_type", "медиана_x", "Тип хука",
                                ["рилсов", "доля_залетевших"], horizontal=True), use_container_width=True)
            dur = analytics.group_stats(df, "duration_bucket", analytics.DURATION_ORDER)
            c2.plotly_chart(bar(dur, "duration_bucket", "медиана_x", "Длительность",
                                ["рилсов", "доля_залетевших"]), use_container_width=True)
            c3, c4 = st.columns(2)
            wd = analytics.group_stats(df, "weekday", analytics.WEEKDAYS)
            c3.plotly_chart(bar(wd, "weekday", "медиана_x", f"День публикации ({TZ})",
                                ["рилсов", "доля_залетевших"]), use_container_width=True)
            hr = df.assign(часы=pd.cut(df["hour"], [-1, 8, 11, 14, 17, 20, 23],
                                       labels=["0–8", "9–11", "12–14", "15–17", "18–20", "21–23"]).astype(str))
            hr = analytics.group_stats(hr, "часы", ["0–8", "9–11", "12–14", "15–17", "18–20", "21–23"])
            c4.plotly_chart(bar(hr, "часы", "медиана_x", f"Время публикации ({TZ})",
                                ["рилсов", "доля_залетевших"]), use_container_width=True)
            st.caption("Столбец — во сколько раз типичный рилс группы обгоняет свою базу. "
                       "Наведите курсор, чтобы увидеть число рилсов: группы из 1–3 рилсов — не показатель.")

            sc = df.assign(группа=df["viral"].map({True: "Залетели", False: "Остальные"}))
            fig = px.scatter(sc, x="views", y=sc["er"] * 100, color="группа", log_x=True,
                             color_discrete_map={"Остальные": BLUE, "Залетели": ORANGE},
                             category_orders={"группа": ["Остальные", "Залетели"]},
                             hover_data={"hook": True, "author": True, "x_baseline": ":.1f"},
                             labels={"views": "Просмотры (лог. шкала)", "y": "ER, %", "группа": ""},
                             title="Просмотры и вовлечённость")
            fig.update_traces(marker=dict(size=9, opacity=0.8, line=dict(width=1, color="white")))
            fig.update_layout(height=380, margin=dict(l=10, r=10, t=50, b=10),
                              legend=dict(orientation="h", y=1.08, x=1, xanchor="right"))
            st.plotly_chart(fig, use_container_width=True)

            c5, c6 = st.columns(2)
            with c5:
                st.markdown("**Хэштеги залетевших рилсов**")
                ht = analytics.hashtag_lift(df)
                if ht.empty:
                    st.caption("Недостаточно данных.")
                else:
                    st.dataframe(ht, hide_index=True, use_container_width=True)
                    st.caption("Лифт > 1 — хэштег встречается у залетевших чаще, чем в среднем.")
            with c6:
                st.markdown("**Трендовые звуки**")
                au = analytics.trending_audio(df)
                if au.empty:
                    st.caption("Нет повторяющихся звуков (или источник не отдаёт звук).")
                else:
                    st.dataframe(au, hide_index=True, use_container_width=True)

# ================================================================ Разбор ИИ

def ai_aggregates(d: pd.DataFrame) -> dict:
    return {
        "by_hook_type": analytics.group_stats(d, "hook_type").to_dict("records"),
        "by_duration": analytics.group_stats(d, "duration_bucket", analytics.DURATION_ORDER)
                                .astype({"duration_bucket": str}).to_dict("records"),
        "by_weekday": analytics.group_stats(d, "weekday", analytics.WEEKDAYS)
                               .astype({"weekday": str}).to_dict("records"),
        "trending_audio": analytics.trending_audio(d).to_dict("records"),
        "hashtag_lift": analytics.hashtag_lift(d).to_dict("records"),
        "timezone": TZ,
    }


def show_trends(t: dict) -> None:
    st.markdown(f"### Главное\n{t['summary']}")
    st.markdown("### Закономерности")
    for p in t["patterns"]:
        with st.container(border=True):
            st.markdown(f"**{p['title']}**\n\n{p['description']}")
            if p["evidence_urls"]:
                st.caption("Примеры: " + " · ".join(f"[{i + 1}]({u})" for i, u in enumerate(p["evidence_urls"])))
    st.markdown("### Форматы, которые залетают")
    cols = st.columns(2)
    for i, f in enumerate(t["formats"]):
        with cols[i % 2].container(border=True):
            st.markdown(f"**{f['name']}**\n\n{f['how_it_looks']}\n\n*Почему работает:* {f['why_it_works']}")
            if f["example_urls"]:
                st.caption("Примеры: " + " · ".join(f"[{j + 1}]({u})" for j, u in enumerate(f["example_urls"])))
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("### Шаблоны хуков")
        st.markdown("\n".join(f"- {h}" for h in t["hook_templates"]))
        st.markdown("### Востребованные темы")
        st.markdown("\n".join(f"- {h}" for h in t["topics_in_demand"]))
    with c2:
        tech = t["technical"]
        st.markdown("### Технические детали")
        st.markdown(f"- **Длительность:** {tech['duration']}\n- **Звук:** {tech['audio']}\n"
                    f"- **Время публикации:** {tech['posting_time']}\n- **Подписи и призывы:** {tech['captions_and_cta']}")
        st.markdown("### Чего избегать")
        st.markdown("\n".join(f"- {h}" for h in t["avoid"]))


if tabs:
    with tab_ai:
        st.header(f"Почему залетели рилсы: {niche['name']}")
        st.caption("Claude не смотрит видео: он анализирует подписи, метрики, длительность, звук и время "
                   "публикации, сравнивая лучшие рилсы со средними. Выводы — гипотезы для проверки.")
        saved = storage.load_ai("trends", niche["id"])
        has_key = bool(os.getenv("ANTHROPIC_API_KEY"))
        if not has_key:
            st.info("Чтобы включить разбор, добавьте ANTHROPIC_API_KEY: «Manage app» → ⋮ → Settings → Secrets.")
        top_n = st.slider("Сколько лучших рилсов отдать на разбор", 10, 50, 25, 5)
        if st.button("Разобрать тренды", type="primary", disabled=df.empty or not has_key):
            with st.spinner("Claude анализирует рилсы… обычно 1–3 минуты"):
                try:
                    result = ai.analyze_trends(niche, analytics.summary(df),
                                               analytics.reels_for_ai(df, top=top_n), ai_aggregates(df))
                except ai.AIError as e:
                    st.error(str(e))
                else:
                    storage.save_ai("trends", niche["id"], {"period": period, "result": result,
                                                            "data_source": dataset["source"]})
                    st.rerun()
        if saved:
            when = datetime.fromisoformat(saved["created_at"]).astimezone()
            st.caption(f"Разбор от {when:%d.%m.%Y %H:%M} · период {saved['period']} дней · "
                       f"данные: {saved.get('data_source', '—')}")
            show_trends(saved["result"])

# ================================================================ Идеи

if tabs:
    with tab_ideas:
        st.header("Идеи рилсов для клиента")
        niche_clients = [c for c in clients if c.get("niche_id") == niche["id"]]
        others = [c for c in clients if c.get("niche_id") != niche["id"]]
        options = niche_clients + others
        trends = storage.load_ai("trends", niche["id"])
        if not options:
            st.info("Добавьте клиента на вкладке «Ниши и клиенты».")
        elif not trends:
            st.info("Сначала сделайте «Разбор ИИ» для этой ниши — идеи строятся на его выводах.")
        else:
            labels = [c["name"] + ("" if c.get("niche_id") == niche["id"] else " (другая ниша)") for c in options]
            client = options[st.selectbox("Клиент", range(len(options)), format_func=lambda i: labels[i])]
            with st.expander("Профиль клиента"):
                st.json({k: v for k, v in client.items() if k != "id"}, expanded=True)
            c1, c2 = st.columns([1, 3])
            n_ideas = c1.number_input("Сколько идей", 3, 15, 7)
            wishes = c2.text_input("Пожелания (необязательно)",
                                   placeholder="например: без говорящей головы, акцент на запись на акцию в декабре")
            if st.button("Придумать идеи", type="primary", disabled=df.empty or not os.getenv("ANTHROPIC_API_KEY")):
                with st.spinner("Claude придумывает рилсы… обычно 1–3 минуты"):
                    try:
                        result = ai.generate_ideas(niche, client, trends["result"],
                                                   analytics.reels_for_ai(df, top=15, baseline=0),
                                                   int(n_ideas), wishes)
                    except ai.AIError as e:
                        st.error(str(e))
                    else:
                        storage.save_ai("ideas", f"{client['id']}_{niche['id']}", {"result": result})
                        st.rerun()

            saved = storage.load_ai("ideas", f"{client['id']}_{niche['id']}")
            if saved:
                res = saved["result"]
                when = datetime.fromisoformat(saved["created_at"]).astimezone()
                st.caption(f"Сгенерировано {when:%d.%m.%Y %H:%M}")
                if res.get("strategy_note"):
                    st.info(res["strategy_note"])
                for i, idea in enumerate(res["ideas"], 1):
                    with st.container(border=True):
                        st.markdown(f"#### {i}. {idea['title']}")
                        st.caption(f"{idea['format']} · сложность: {idea['effort']} · тренд: {idea['trend_used']}")
                        a, b = st.columns([3, 2])
                        with a:
                            st.markdown(f"**Хук (1–3 с):** {idea['hook']}\n\n**Текст на экране:** {idea['on_screen_text']}")
                            st.markdown("**Сценарий:**\n" + "\n".join(
                                f"- `{s['time']}` {s['what_happens']}" for s in idea["script"]))
                        with b:
                            st.markdown(f"**Звук:** {idea['audio']}\n\n**Съёмка:** {idea['shooting_notes']}\n\n"
                                        f"**Почему сработает:** {idea['why_it_will_work']}")
                            if idea["reference_urls"]:
                                st.caption("Референсы: " + " · ".join(
                                    f"[{j + 1}]({u})" for j, u in enumerate(idea["reference_urls"])))
                        st.text_area("Подпись", idea["caption"] + "\n\n" + idea["cta"], key=f"cap{i}", height=120)
                md = ai.ideas_to_markdown(client["name"], niche["name"], res)
                st.download_button("Скачать идеи (Markdown)", md.encode("utf-8"),
                                   file_name=f"ideas_{client['id']}.md", mime="text/markdown")

# ================================================================ Настройки

def split(text: str) -> list[str]:
    return [x.strip().lstrip("#@") for x in text.replace("\n", ",").split(",") if x.strip()]


with tab_cfg:
    left, right = st.columns(2)
    with left:
        st.header("Ниши")
        choice = st.selectbox("Редактировать нишу", ["➕ Новая ниша"] + [n["name"] for n in niches], key="niche_edit")
        cur = next((n for n in niches if n["name"] == choice), {})
        with st.form("niche_form"):
            name = st.text_input("Название", cur.get("name", ""))
            tags = st.text_area("Хэштеги (через запятую, без #)", ", ".join(cur.get("hashtags", [])),
                                help="По ним Apify ищет популярные рилсы. 3–7 хэштегов на русском и английском.")
            accs = st.text_area("Референс-аккаунты (через запятую, без @)", ", ".join(cur.get("accounts", [])),
                                help="Сильные аккаунты ниши и конкуренты клиентов. По ним видно, что залетает "
                                     "относительно обычных рилсов автора — это самый точный сигнал.")
            kws = st.text_area("Ключевые слова (части слов, через запятую)", ", ".join(cur.get("keywords", [])),
                               help="Для фильтра релевантности: «кож» найдёт «кожа», «кожи», «уход за кожей».")
            topics = st.text_area("Темы для демо-данных (необязательно)", ", ".join(cur.get("topics", [])))
            c1, c2 = st.columns(2)
            save = c1.form_submit_button("Сохранить", type="primary")
            delete = c2.form_submit_button("Удалить", disabled=not cur)
        if save:
            if not name.strip():
                st.error("Укажите название.")
            else:
                item = {"id": cur.get("id") or storage.slugify(name), "name": name.strip(),
                        "hashtags": split(tags), "accounts": split(accs),
                        "keywords": [k.strip().lower() for k in kws.split(",") if k.strip()],
                        "topics": [t.strip() for t in topics.split(",") if t.strip()]}
                niches = [n for n in niches if n.get("id") != item["id"]] + [item]
                storage.save_niches(niches)
                st.success("Ниша сохранена.")
                st.rerun()
        if delete and cur:
            storage.save_niches([n for n in niches if n["id"] != cur["id"]])
            st.rerun()

    with right:
        st.header("Клиенты")
        choice = st.selectbox("Редактировать клиента", ["➕ Новый клиент"] + [c["name"] for c in clients], key="client_edit")
        cur = next((c for c in clients if c["name"] == choice), {})
        with st.form("client_form"):
            name = st.text_input("Название / имя", cur.get("name", ""))
            niche_ids = [n["id"] for n in niches]
            idx = niche_ids.index(cur["niche_id"]) if cur.get("niche_id") in niche_ids else 0
            niche_id = st.selectbox("Ниша", niche_ids, index=idx,
                                    format_func=lambda i: next(n["name"] for n in niches if n["id"] == i)) if niches else ""
            insta = st.text_input("Instagram клиента", cur.get("instagram", ""))
            desc = st.text_area("Чем занимается", cur.get("description", ""))
            aud = st.text_area("Целевая аудитория", cur.get("audience", ""))
            offer = st.text_area("Продукты и оффер", cur.get("offer", ""))
            tone = st.text_input("Тон общения", cur.get("tone", ""))
            restr = st.text_area("Ограничения и запреты", cur.get("restrictions", ""))
            res = st.text_area("Ресурсы для съёмки", cur.get("resources", ""),
                               help="Кто может сниматься, где, на что, кто монтирует")
            goals = st.text_input("Цели контента", cur.get("goals", ""))
            c1, c2 = st.columns(2)
            save = c1.form_submit_button("Сохранить", type="primary")
            delete = c2.form_submit_button("Удалить", disabled=not cur)
        if save:
            if not name.strip():
                st.error("Укажите название.")
            else:
                item = {"id": cur.get("id") or storage.slugify(name), "name": name.strip(), "niche_id": niche_id,
                        "instagram": insta.strip().lstrip("@"), "description": desc, "audience": aud,
                        "offer": offer, "tone": tone, "restrictions": restr, "resources": res, "goals": goals}
                clients = [c for c in clients if c.get("id") != item["id"]] + [item]
                storage.save_clients(clients)
                st.success("Клиент сохранён.")
                st.rerun()
        if delete and cur:
            storage.save_clients([c for c in clients if c["id"] != cur["id"]])
            st.rerun()
