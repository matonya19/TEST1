"""Telegram-бот «ДНК-здоровье» для Натальи Перепелицы.

Кнопочный бот по сценарию из screens.py. Заявки и вопросы клиентов уходят в чат ассистента;
ассистент отвечает клиенту, просто ответив (Reply) на уведомление бота.
"""

import html
from datetime import datetime
from html.parser import HTMLParser
import httpx
import logging
import os
import sqlite3
from contextlib import closing, contextmanager
import time
from datetime import time as dtime
from zoneinfo import ZoneInfo
from pathlib import Path

from dotenv import load_dotenv
from telegram import (
    BotCommand,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    Update,
)
from telegram.constants import ParseMode
from telegram.error import Forbidden, TelegramError
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    MessageReactionHandler,
    TypeHandler,
    filters,
)

from screens import FOLLOWUPS, MENU, NATALIA_TG, SCREENS

load_dotenv()

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
ASSISTANT_CHAT_ID = int(os.environ.get("ASSISTANT_CHAT_ID") or 0)
ASSISTANT_CONTACT = os.environ.get("ASSISTANT_CONTACT", "")
CONSENT_VERSION = os.environ.get("CONSENT_VERSION", "v1")
DB_PATH = Path(__file__).parent / "bot.db"
MEDIA_DIR = Path(__file__).parent / "media"
DAY = 24 * 3600

LEAD_TYPES = {"LEAD": "program", "LEAD_TALK": "talk", "LEAD_CHILD": "child", "LEAD_OWN": "existing_test"}
LEAD_TYPE_NAMES = {"program": "программа", "talk": "сначала коротко поговорить", "child": "ребёнок", "existing_test": "уже есть тест"}
TOPIC_NAMES = {
    "energy": "энергия, туман в голове",
    "weight": "вес и питание",
    "age": "молодость",
    "vitamins": "витамины",
    "risks": "риски и профилактика",
    "child": "ребёнок",
    "other": "другая тема",
    "edema": "отёки",
    "m_belly": "мужчина: живот",
    "m_energy": "мужчина: нет сил",
    "m_pressure": "мужчина: давление и сахар",
    "m_sport": "мужчина: тренировки",
    "sport": "тренировки",
    "existing_test": "уже есть тест",
}

logging.basicConfig(format="%(asctime)s %(levelname)s %(message)s", level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("dna-bot")


# ---------- база данных ----------

def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY, username TEXT, first_name TEXT, source TEXT,
            topic TEXT, last_screen TEXT, awaiting TEXT, lead_type TEXT,
            price_seen INTEGER DEFAULT 0, followup_consent INTEGER DEFAULT 0, created REAL);
        CREATE TABLE IF NOT EXISTS leads (
            user_id INTEGER PRIMARY KEY, type TEXT, status TEXT, city TEXT, question TEXT,
            consent_at REAL, consent_version TEXT, consent_purpose TEXT, created REAL, updated REAL);
        CREATE TABLE IF NOT EXISTS followups (
            id INTEGER PRIMARY KEY, user_id INTEGER, screen TEXT, due REAL, done INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, user_id INTEGER, screen TEXT, ts REAL);
        CREATE TABLE IF NOT EXISTS relay (assistant_msg_id INTEGER PRIMARY KEY, user_id INTEGER);
        CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
        CREATE TABLE IF NOT EXISTS channel_posts (
            chat_id INTEGER, message_id INTEGER, username TEXT, title TEXT, media_group TEXT, ts REAL,
            PRIMARY KEY (chat_id, message_id));
        """
    )
    for column in ("excerpt TEXT", "reactions INTEGER DEFAULT 0", "views INTEGER DEFAULT 0"):
        try:
            conn.execute(f"ALTER TABLE channel_posts ADD COLUMN {column}")
        except sqlite3.OperationalError:
            pass  # колонка уже есть
    return conn


_schema_ready = False


@contextmanager
def db():
    """Соединение с базой, которое всегда закрывается: иначе за сутки копятся открытые файлы
    и SQLite начинает падать с «unable to open database file»."""
    global _schema_ready
    conn = _connect() if not _schema_ready else sqlite3.connect(DB_PATH)
    _schema_ready = True
    if True:
        conn.row_factory = sqlite3.Row
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def get_user(tg_user, source: str | None = None) -> sqlite3.Row:
    with db() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO users (user_id, username, first_name, source, created) VALUES (?, ?, ?, ?, ?)",
            (tg_user.id, tg_user.username, tg_user.first_name, source or "telegram", time.time()),
        )
        conn.execute(
            "UPDATE users SET username = ?, first_name = ? WHERE user_id = ?",
            (tg_user.username, tg_user.first_name, tg_user.id),
        )
        if source:
            conn.execute("UPDATE users SET source = ? WHERE user_id = ?", (source, tg_user.id))
        return conn.execute("SELECT * FROM users WHERE user_id = ?", (tg_user.id,)).fetchone()


def update_user(user_id: int, **fields) -> None:
    cols = ", ".join(f"{k} = ?" for k in fields)
    with db() as conn:
        conn.execute(f"UPDATE users SET {cols} WHERE user_id = ?", (*fields.values(), user_id))


def get_lead(user_id: int) -> sqlite3.Row | None:
    with db() as conn:
        return conn.execute("SELECT * FROM leads WHERE user_id = ?", (user_id,)).fetchone()


def cancel_followups(user_id: int) -> None:
    with db() as conn:
        conn.execute("UPDATE followups SET done = 1 WHERE user_id = ? AND done = 0", (user_id,))


# ---------- уведомления ассистенту ----------

def client_card(user: sqlite3.Row, lead: sqlite3.Row | None) -> str:
    name = html.escape(user["first_name"] or "без имени")
    link = f'<a href="tg://user?id={user["user_id"]}">{name}</a>'
    if user["username"]:
        link += f" (@{html.escape(user['username'])})"
    lines = [
        f"Клиент: {link}",
        f"Источник: {html.escape(user['source'] or '—')}",
        f"Тема: {TOPIC_NAMES.get(user['topic'], '—')}",
        f"Смотрел цену: {'да' if user['price_seen'] else 'нет'}",
    ]
    if lead:
        lines.insert(0, f"Тип заявки: {LEAD_TYPE_NAMES.get(lead['type'], lead['type'])} · статус: {lead['status']}")
        if lead["city"]:
            lines.append(f"Город: {html.escape(lead['city'])}")
    return "\n".join(lines)


async def notify_assistant(context: ContextTypes.DEFAULT_TYPE, user_id: int, title: str, extra: str = "") -> bool:
    """Отправляет уведомление ассистенту. Возвращает False, если отправить не удалось."""
    if not ASSISTANT_CHAT_ID:
        log.error("ASSISTANT_CHAT_ID не задан — уведомление не отправлено")
        return False
    with db() as conn:
        user = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
    text = f"<b>{title}</b>\n{client_card(user, get_lead(user_id))}"
    if extra:
        text += f"\n\n{extra}"
    text += "\n\n<i>Ответьте на это сообщение (Reply) — бот перешлёт ответ клиенту.</i>"
    try:
        msg = await context.bot.send_message(ASSISTANT_CHAT_ID, text, parse_mode=ParseMode.HTML)
    except TelegramError as e:
        log.error("Не удалось уведомить ассистента: %s", e)
        return False
    with db() as conn:
        conn.execute("INSERT OR REPLACE INTO relay VALUES (?, ?)", (msg.message_id, user_id))
    return True


# ---------- экраны ----------

def keyboard(screen_id: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton(label, url=target) if target.startswith("http")
          else InlineKeyboardButton(label, callback_data=target)]
         for label, target in SCREENS[screen_id]["buttons"]]
    )


async def run_actions(context: ContextTypes.DEFAULT_TYPE, user_id: int, screen_id: str) -> str:
    """Выполняет действия, связанные с экраном. Может подменить экран (например, на экран ошибки)."""
    screen = SCREENS[screen_id]
    fields: dict = {"last_screen": screen_id, "awaiting": None}
    if "tag" in screen:
        fields["topic"] = screen["tag"]
    if screen_id == "PRICE":
        fields["price_seen"] = 1
    if screen_id in LEAD_TYPES:
        fields["lead_type"] = LEAD_TYPES[screen_id]
    if screen_id == "ASK_TEXT":
        fields["awaiting"] = "question"
    if screen_id == "CITY":
        fields["awaiting"] = "city"
    update_user(user_id, **fields)

    if screen_id in LEAD_TYPES or screen_id == "LEAD_CONFIRM":
        await create_lead(context, user_id)  # для статистики и чтобы группа видела интерес; клиент пишет Наталье сам
    if screen_id == "FOLLOW_YES":
        now = time.time()
        with db() as conn:
            conn.execute("UPDATE users SET followup_consent = 1 WHERE user_id = ?", (user_id,))
            conn.execute("UPDATE followups SET done = 1 WHERE user_id = ? AND done = 0", (user_id,))
            conn.executemany(
                "INSERT INTO followups (user_id, screen, due) VALUES (?, ?, ?)",
                [(user_id, s, now + days * DAY) for s, days in FOLLOWUPS],
            )
    if screen_id == "STOP_FOLLOW":
        update_user(user_id, followup_consent=0)
        cancel_followups(user_id)
    return screen_id


async def create_lead(context: ContextTypes.DEFAULT_TYPE, user_id: int) -> str:
    with db() as conn:
        user = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
        existing = conn.execute("SELECT * FROM leads WHERE user_id = ?", (user_id,)).fetchone()
        lead_type = user["lead_type"] or "program"
        now = time.time()
        if existing:
            conn.execute("UPDATE leads SET type = ?, updated = ? WHERE user_id = ?", (lead_type, now, user_id))
        else:
            conn.execute(
                "INSERT INTO leads (user_id, type, status, consent_at, consent_version, consent_purpose, created, updated)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (user_id, lead_type, "new", now, CONSENT_VERSION,
                 "передача Telegram-контакта ассистенту для связи по программе", now, now),
            )
    title = ("🔁 Снова нажал(а) «Хочу начать»" if existing else "🆕 Нажал(а) «Хочу начать»") + \
        " — бот отправил его/её писать Наталье в Telegram"
    if not await notify_assistant(context, user_id, title):
        if not existing:
            with db() as conn:
                conn.execute("DELETE FROM leads WHERE user_id = ?", (user_id,))
        return "LEAD_FAIL"
    cancel_followups(user_id)  # после заявки серия напоминаний не нужна
    return "LEAD_CONFIRM"


DUPLICATE_WINDOW = 3  # секунды: повторный запрос того же экрана за это время — двойное нажатие
last_shown: dict[int, tuple[str, float]] = {}


async def show(update: Update, context: ContextTypes.DEFAULT_TYPE, screen_id: str, chat_id: int | None = None) -> None:
    user_id = update.effective_user.id
    prev_screen, prev_ts = last_shown.get(user_id, ("", 0.0))
    if prev_screen == screen_id and time.time() - prev_ts < DUPLICATE_WINDOW:
        log.info("update %s от %s → экран %s пропущен (повтор)", update.update_id, user_id, screen_id)
        return
    last_shown[user_id] = (screen_id, time.time())
    screen_id = await run_actions(context, user_id, screen_id)
    with db() as conn:
        conn.execute("INSERT INTO events (user_id, screen, ts) VALUES (?, ?, ?)", (user_id, screen_id, time.time()))
    log.info("update %s от %s → экран %s", update.update_id, user_id, screen_id)
    await send_screen(context, chat_id or update.effective_chat.id, screen_id)


PHOTO_CAPTION_LIMIT = 1024  # длиннее Telegram не принимает подпись к фото
photo_ids: dict[str, str] = {}  # после первой загрузки фото Telegram отдаёт id, дальше шлём по нему


async def send_screen(context: ContextTypes.DEFAULT_TYPE, chat_id: int, screen_id: str) -> None:
    screen = SCREENS[screen_id]
    text = screen["text"].format(contact=ASSISTANT_CONTACT or "контакт уточняется")
    photo = screen.get("photo")
    path = MEDIA_DIR / photo if photo else None
    if path and (photo in photo_ids or path.exists()):
        fits = len(text) <= PHOTO_CAPTION_LIMIT
        msg = await context.bot.send_photo(
            chat_id,
            photo_ids.get(photo) or path.read_bytes(),
            caption=text if fits else None,
            reply_markup=keyboard(screen_id) if fits else None,
        )
        photo_ids[photo] = msg.photo[-1].file_id
        if fits:
            return
    await context.bot.send_message(chat_id, text, reply_markup=keyboard(screen_id))


# ---------- обработчики клиента ----------

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    # Ссылка вида t.me/<бот>?start=instagram сохраняет источник перехода.
    source = context.args[0][:64] if context.args else None
    get_user(update.effective_user, source)
    prev_screen, prev_ts = last_shown.get(update.effective_user.id, ("", 0.0))
    if not (prev_screen == "START" and time.time() - prev_ts < DUPLICATE_WINDOW):
        menu = ReplyKeyboardMarkup([list(MENU)], resize_keyboard=True, is_persistent=True)
        await update.message.reply_text("Меню всегда внизу 👇", reply_markup=menu)
    await show(update, context, "START")


def command(screen_id: str):
    async def handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        get_user(update.effective_user)
        await show(update, context, screen_id)
    return handler


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    get_user(update.effective_user)
    # Неизвестная кнопка — например, из старых сообщений прежнего бота: открываем главное меню.
    await show(update, context, query.data if query.data in SCREENS else "START")


async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = update.message.text.strip()
    user = get_user(update.effective_user)
    if text in MENU:
        await show(update, context, MENU[text])
        return

    if user["awaiting"] == "city":
        with db() as conn:
            conn.execute("UPDATE leads SET city = ?, updated = ? WHERE user_id = ?", (text[:100], time.time(), user["user_id"]))
        await notify_assistant(context, user["user_id"], "📍 Клиент указал город")
        await show(update, context, "CITY_DONE")
        return

    # Вопрос: и после кнопки «Написать вопрос», и просто текст — ничего не теряется.
    with db() as conn:
        conn.execute("UPDATE leads SET question = ?, updated = ? WHERE user_id = ?", (text[:2000], time.time(), user["user_id"]))
    await notify_assistant(context, user["user_id"], "✍️ Вопрос от клиента (написал в бот; бот попросил написать Наталье)",
                           f"«{html.escape(text[:3000])}»")
    await show(update, context, "ASK_DONE")


async def on_media(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Документы и фото сюда не нужны 🙂 Если есть вопрос — напишите мне лично: @" + NATALIA_TG
    )


# ---------- обработчики ассистента ----------

async def assistant_reply(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.message
    if not msg.reply_to_message:
        return
    with db() as conn:
        row = conn.execute(
            "SELECT user_id FROM relay WHERE assistant_msg_id = ?", (msg.reply_to_message.message_id,)
        ).fetchone()
    if not row:
        return
    try:
        sent = await context.bot.copy_message(row["user_id"], msg.chat_id, msg.message_id)
    except Forbidden:
        await msg.reply_text("❌ Клиент заблокировал бота — сообщение не доставлено.")
        return
    except TelegramError as e:
        await msg.reply_text(f"❌ Не удалось отправить: {e}")
        return
    with db() as conn:
        conn.execute("UPDATE leads SET status = 'contacted', updated = ? WHERE user_id = ? AND status = 'new'",
                     (time.time(), row["user_id"]))
        conn.execute("INSERT OR REPLACE INTO relay VALUES (?, ?)", (msg.message_id, row["user_id"]))
    await msg.reply_text("✅ Отправлено клиенту")


async def cmd_chatid(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    log.info("/chatid в чате %s — отвечаю", update.effective_chat.id)
    msg = await context.bot.send_message(update.effective_chat.id, f"ID этого чата: {update.effective_chat.id}")
    log.info("/chatid: ответ отправлен, сообщение %s", msg.message_id)


async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    log.error("Ошибка при обработке %s: %r", getattr(update, "update_id", "-"), context.error,
              exc_info=context.error)


IG_DB_PATH = Path(__file__).parent / "igbot.db"

# Понятные названия экранов для статистики. Экраны тем объединены в одну строку.
SCREEN_LABELS = {
    "START": "1. Приветствие", "WHO": "2. Для кого тест",
    "TOPIC_W": "3. Выбор темы", "TOPIC_M": "3. Выбор темы", "S_CHILD": "3. Выбор темы",
    "FACTS": "5. Что ещё находит тест", "ABOUT_TEST": "6. Как проходит тест",
    "CONSULT": "7. Консультация", "PRICE": "8. Цена",
    "FAQ": "Вопросы (FAQ)", "THINK": "«Подумаю»", "END_SOFT": "«Подумаю»", "FOLLOW_YES": "«Подумаю»",
    "LEAD": "9. Заявка начата", "LEAD_TALK": "9. Заявка начата", "LEAD_CHILD": "9. Заявка начата",
    "LEAD_OWN": "9. Заявка начата", "CITY": "9. Заявка начата",
    "LEAD_CONFIRM": "✅ Оставил(а) заявку", "CITY_DONE": "✅ Оставил(а) заявку",
    "ASK_TEXT": "Начал(а) писать вопрос", "ASK_DONE": "✅ Задал(а) вопрос",
    "STOP_FOLLOW": "Отписался от напоминаний",
}
for _sid in SCREENS:
    if _sid.startswith(("W_", "M_")):
        SCREEN_LABELS[_sid] = "4. Текст по теме"
    elif _sid.startswith("Q_") or _sid == "OWN":
        SCREEN_LABELS[_sid] = "Вопросы (FAQ)"
    elif _sid.startswith("F") and _sid[1:].isdigit():
        SCREEN_LABELS[_sid] = "Напоминание"

FUNNEL = [
    ("Открыли бота", {"START"}),
    ("Выбрали, для кого тест", {"TOPIC_W", "TOPIC_M", "S_CHILD"}),
    ("Прочитали текст по теме", {s for s in SCREENS if s.startswith(("W_", "M_"))} | {"S_CHILD"}),
    ("Дошли до «Как проходит тест»", {"ABOUT_TEST"}),
    ("Дошли до консультации", {"CONSULT"}),
    ("Увидели цену", {"PRICE"}),
    ("Нажали «Хочу начать»", {"LEAD", "LEAD_TALK", "LEAD_CHILD"}),
]


def instagram_sent(since: float) -> tuple[int, int] | None:
    """Сколько людей получили ссылку на бота из Instagram (по комментарию, по директу)."""
    if not IG_DB_PATH.exists():
        return None
    try:
        with closing(sqlite3.connect(IG_DB_PATH)) as conn:
            rows = dict(conn.execute(
                "SELECT kind, COUNT(DISTINCT user_id) FROM sent WHERE ts > ? GROUP BY kind", (since,)).fetchall())
    except sqlite3.Error:
        return None
    return rows.get("comment", 0), rows.get("direct", 0)


def stats_days(context: ContextTypes.DEFAULT_TYPE, default: int) -> int:
    try:
        return max(1, min(365, int(context.args[0])))
    except (IndexError, ValueError, TypeError):
        return default


async def cmd_stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/stats [дней] — воронка: сколько людей пришли, до какого экрана дошли и где остановились.
    /stats 30 instagram — только пришедшие из Instagram."""
    days = stats_days(context, 14)
    only = next((a.lower() for a in context.args if not a.isdigit()), None)
    since = time.time() - days * DAY
    with db() as conn:
        where_src = "AND u.source = ?" if only else ""
        params = (since, only) if only else (since,)
        users = conn.execute(
            f"SELECT u.user_id, u.last_screen, u.source, l.status AS lead FROM users u "
            f"LEFT JOIN leads l ON l.user_id = u.user_id WHERE u.created > ? {where_src}", params).fetchall()
        ids = [u["user_id"] for u in users]
        seen: dict[int, set] = {i: set() for i in ids}
        if ids:
            marks = ",".join("?" * len(ids))
            for uid, screen in conn.execute(
                    f"SELECT DISTINCT user_id, screen FROM events WHERE user_id IN ({marks})", ids):
                seen[uid].add(screen)
        sources = conn.execute(
            "SELECT COALESCE(source, '—'), COUNT(*) FROM users WHERE created > ? GROUP BY 1 ORDER BY 2 DESC",
            (since,)).fetchall()

    total = len(users)
    lines = [f"📊 Статистика за {days} дн." + (f" — источник «{only}»" if only else "")]
    ig = instagram_sent(since)
    if ig and only in (None, "instagram"):
        lines.append(f"\n📸 Instagram: ссылку получили {ig[0] + ig[1]} чел. "
                     f"(по комментарию {ig[0]}, по директу {ig[1]})")
    lines.append(f"\n🚪 Новых людей в боте: {total}")
    if not total:
        await update.message.reply_text("\n".join(lines))
        return

    lines.append("\nДо какого шага дошли:")
    for label, screens in FUNNEL:
        n = sum(1 for i in ids if seen[i] & screens)
        lines.append(f"• {label}: {n} ({round(100 * n / total)}%)")
    leads = sum(1 for u in users if u["lead"])
    asked = sum(1 for i in ids if "ASK_DONE" in seen[i])
    lines.append(f"• ✅ Оставили заявку: {leads} ({round(100 * leads / total)}%)")
    lines.append(f"• ✉️ Задали вопрос: {asked}")

    stopped: dict[str, int] = {}
    for u in users:
        if u["lead"]:
            continue
        label = SCREEN_LABELS.get(u["last_screen"] or "", u["last_screen"] or "только открыли")
        stopped[label] = stopped.get(label, 0) + 1
    if stopped:
        lines.append("\nНа чём остановились (без заявки):")
        for label, n in sorted(stopped.items(), key=lambda x: -x[1])[:10]:
            lines.append(f"• {label}: {n}")

    if not only:
        lines.append("\nОткуда пришли:")
        lines += [f"• {s}: {n}" for s, n in sources]
    lines.append("\nСписок людей: /people · Кто нажал «Хочу начать»: /want")
    await update.message.reply_text("\n".join(lines))


async def cmd_people(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/people [сколько] — последние люди в боте: откуда, где остановились, есть ли заявка."""
    limit = stats_days(context, 20)
    with db() as conn:
        rows = conn.execute(
            "SELECT u.username, u.first_name, u.source, u.last_screen, u.created, l.status AS lead "
            "FROM users u LEFT JOIN leads l ON l.user_id = u.user_id ORDER BY u.created DESC LIMIT ?",
            (min(limit, 50),)).fetchall()
    if not rows:
        await update.message.reply_text("Пока никого нет.")
        return
    msk = ZoneInfo("Europe/Moscow")
    out = [f"👥 Последние {len(rows)} человек:"]
    for r in rows:
        who = f"@{r['username']}" if r["username"] else (r["first_name"] or "без имени")
        when = datetime.fromtimestamp(r["created"] or 0, msk).strftime("%d.%m %H:%M")
        where = "✅ заявка" if r["lead"] else SCREEN_LABELS.get(r["last_screen"] or "", r["last_screen"] or "—")
        out.append(f"• {when} {who} ({r['source'] or '—'}) → {where}")
    await update.message.reply_text("\n".join(out))


async def cmd_want(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/want [дней] — кто нажал «Хочу начать» (или «Сначала поговорить») и передал ли контакт."""
    days = stats_days(context, 30)
    since = time.time() - days * DAY
    with db() as conn:
        rows = conn.execute(
            "SELECT u.user_id, u.username, u.first_name, u.source, MAX(e.ts) AS ts, l.status AS lead "
            "FROM events e JOIN users u ON u.user_id = e.user_id LEFT JOIN leads l ON l.user_id = u.user_id "
            "WHERE e.screen IN ('LEAD', 'LEAD_TALK', 'LEAD_CHILD', 'LEAD_OWN') AND e.ts > ? "
            "GROUP BY u.user_id ORDER BY ts DESC LIMIT 50", (since,)).fetchall()
    if not rows:
        await update.message.reply_text(f"За {days} дн. никто не нажимал «Хочу начать».")
        return
    msk = ZoneInfo("Europe/Moscow")
    out = [f"<b>Нажали «Хочу начать» за {days} дн.: {len(rows)}</b>",
           "Бот отправил их писать Наталье в Telegram (@" + NATALIA_TG + "). "
           "⏸ — нажимали до этой настройки, но контакт не передали.\n"]
    for r in rows:
        name = html.escape(r["first_name"] or "без имени")
        who = f'<a href="tg://user?id={r["user_id"]}">{name}</a>'
        if r["username"]:
            who += f" @{html.escape(r['username'])}"
        when = datetime.fromtimestamp(r["ts"], msk).strftime("%d.%m %H:%M")
        out.append(f"{'✅' if r['lead'] else '⏸'} {when} {who} ({html.escape(r['source'] or '—')})")
    await update.message.reply_text("\n".join(out), parse_mode=ParseMode.HTML)


# ---------- серия напоминаний ----------

async def send_followups(context: ContextTypes.DEFAULT_TYPE) -> None:
    with db() as conn:
        due = conn.execute(
            "SELECT f.id, f.user_id, f.screen, u.followup_consent, l.user_id AS has_lead FROM followups f"
            " JOIN users u ON u.user_id = f.user_id LEFT JOIN leads l ON l.user_id = f.user_id"
            " WHERE f.done = 0 AND f.due <= ?",
            (time.time(),),
        ).fetchall()
    for row in due:
        with db() as conn:
            conn.execute("UPDATE followups SET done = 1 WHERE id = ?", (row["id"],))
        if not row["followup_consent"] or row["has_lead"]:
            continue
        try:
            await send_screen(context, row["user_id"], row["screen"])
        except Forbidden:
            cancel_followups(row["user_id"])
        except TelegramError as e:
            log.error("Не удалось отправить %s пользователю %s: %s", row["screen"], row["user_id"], e)


async def post_init(app: Application) -> None:
    await app.bot.set_my_commands([
        BotCommand("start", "Начать сначала"),
        BotCommand("menu", "Главное меню"),
        BotCommand("price", "Стоимость"),
        BotCommand("help", "Частые вопросы"),
        BotCommand("stop", "Не присылать материалы"),
    ])


# ---------- баланс сервера Serverspace ----------

SERVERSPACE_API_KEY = os.environ.get("SERVERSPACE_API_KEY", "").strip()
SERVERSPACE_MIN_BALANCE = float(os.environ.get("SERVERSPACE_MIN_BALANCE", "300"))
SERVERSPACE_HOSTS = ("https://api.serverspace.ru", "https://api.serverspace.io")


async def serverspace_balance() -> tuple[float, str]:
    last_error = ""
    async with httpx.AsyncClient(timeout=30) as client:
        for host in SERVERSPACE_HOSTS:
            try:
                r = await client.get(f"{host}/api/v1/project", headers={"X-API-KEY": SERVERSPACE_API_KEY})
            except httpx.HTTPError as e:
                last_error = str(e)
                continue
            if r.status_code == 200:
                project = r.json().get("project", {})
                return float(project.get("balance", 0)), project.get("currency", "")
            last_error = f"{host}: HTTP {r.status_code}"
    raise RuntimeError(last_error)


async def check_server_balance(context: ContextTypes.DEFAULT_TYPE) -> None:
    if not (SERVERSPACE_API_KEY and ASSISTANT_CHAT_ID):
        return
    try:
        balance, currency = await serverspace_balance()
    except Exception as e:  # noqa: BLE001
        log.warning("Не удалось узнать баланс Serverspace: %s", e)
        return
    log.info("Баланс Serverspace: %s %s", balance, currency)
    if balance < SERVERSPACE_MIN_BALANCE:
        await context.bot.send_message(
            ASSISTANT_CHAT_ID,
            f"⚠️ На сервере Serverspace осталось {balance:.0f} {currency}. Пополните баланс, "
            "иначе сервер отключат и боты перестанут отвечать.",
        )


async def cmd_balance(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not SERVERSPACE_API_KEY:
        await update.message.reply_text("Ключ Serverspace не задан.")
        return
    try:
        balance, currency = await serverspace_balance()
        await update.message.reply_text(f"Баланс Serverspace: {balance:.2f} {currency}")
    except Exception as e:  # noqa: BLE001
        await update.message.reply_text(f"Не удалось узнать баланс: {e}")


# ---------- еженедельный дайджест канала ----------

DIGEST_TITLE_LIMIT = 90


def post_title(text: str | None) -> str:
    """Первая непустая строка поста, обрезанная до разумной длины."""
    for line in (text or "").splitlines():
        line = line.strip()
        if line:
            return line if len(line) <= DIGEST_TITLE_LIMIT else line[: DIGEST_TITLE_LIMIT - 1].rstrip() + "…"
    return ""


DIGEST_EXCERPT_LIMIT = 220
DIGEST_INTRO = ("Привет! 👋 Собрала посты, которые откликнулись вам больше всего за последние две недели. "
                "Если что-то пропустили — самое время прочитать 👇")


FULL_INTRO = "Собрала в одном месте все полезные публикации канала — сохраняйте и возвращайтесь 👇"


def post_excerpt(text: str | None) -> str:
    """2–3 предложения после первой строки — коротко, о чём пост."""
    lines = [l.strip() for l in (text or "").splitlines() if l.strip()]
    body = " ".join(lines[1:])
    if not body:
        return ""
    if len(body) <= DIGEST_EXCERPT_LIMIT:
        return body
    cut = body[:DIGEST_EXCERPT_LIMIT]
    end = max(cut.rfind(". "), cut.rfind("! "), cut.rfind("? "))
    return cut[: end + 1] if end > 80 else cut.rsplit(" ", 1)[0].rstrip(",;:—-") + "…"


def digest_chunks(header: str, rows: list[tuple[str, str, str]], intro: str = DIGEST_INTRO) -> list[str]:
    """Дайджест: заголовок, вступление, по каждому посту — ссылка и пара предложений. Режется под лимит Telegram."""
    chunks, cur = [], [header, "", intro, ""]
    for link, title, excerpt in rows:
        block = f'🔹 <b><a href="{link}">{html.escape(title)}</a></b>'
        if excerpt:
            block += "\n" + html.escape(excerpt)
        block += "\n"
        if len("\n".join(cur + [block])) > 3800:
            chunks.append("\n".join(cur).rstrip())
            cur = []
        cur.append(block)
    cur.append("Сохраните, чтобы не потерять 💛")
    chunks.append("\n".join(cur))
    return chunks


def post_link(chat_id: int, username: str | None, message_id: int) -> str:
    if username:
        return f"https://t.me/{username}/{message_id}"
    return f"https://t.me/c/{str(chat_id).removeprefix('-100')}/{message_id}"  # закрытый канал


async def on_channel_post(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    post = update.channel_post
    title = post_title(post.text or post.caption)
    with db() as conn:
        if post.media_group_id:
            # Альбом приходит несколькими сообщениями — в дайджест попадает одно, с подписью.
            row = conn.execute(
                "SELECT message_id, title FROM channel_posts WHERE chat_id = ? AND media_group = ?",
                (post.chat.id, post.media_group_id),
            ).fetchone()
            if row:
                if title and not row["title"]:
                    conn.execute("UPDATE channel_posts SET title = ?, excerpt = ? WHERE chat_id = ? AND message_id = ?",
                                 (title, post_excerpt(post.text or post.caption), post.chat.id, row["message_id"]))
                return
        conn.execute(
            "INSERT OR IGNORE INTO channel_posts (chat_id, message_id, username, title, media_group, ts, excerpt)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (post.chat.id, post.message_id, post.chat.username, title, post.media_group_id, time.time(),
             post_excerpt(post.text or post.caption)),
        )
    log.info("Пост в канале %s сохранён для дайджеста", post.chat.id)


DIGEST_DAYS = 15   # дайджест выходит 1-го и 15-го: берём посты примерно за две недели
DIGEST_TOP = 5     # сколько самых популярных постов показывать


async def on_reaction_count(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Telegram присылает боту-админу канала обновлённое число реакций под постом."""
    r = update.message_reaction_count
    total = sum(x.total_count for x in r.reactions)
    with db() as conn:
        conn.execute("UPDATE channel_posts SET reactions = ? WHERE chat_id = ? AND message_id = ?",
                     (total, r.chat.id, r.message_id))


async def refresh_views(chat_id: int) -> None:
    """Просмотры берём с открытой страницы канала (через Bot API их не узнать)."""
    with db() as conn:
        row = conn.execute("SELECT username FROM channel_posts WHERE chat_id = ? AND username IS NOT NULL LIMIT 1",
                           (chat_id,)).fetchone()
    if not row:
        return
    try:
        posts = await fetch_channel_posts(row["username"], 3)
    except Exception as e:  # noqa: BLE001
        log.warning("Не удалось обновить просмотры: %s", e)
        return
    with db() as conn:
        conn.executemany("UPDATE channel_posts SET views = ? WHERE chat_id = ? AND message_id = ?",
                         [(p["views"], chat_id, p["id"]) for p in posts if p.get("views")])


def build_digest(chat_id: int) -> list[str] | None:
    """Самые популярные посты за две недели: больше реакций, при равенстве — больше просмотров.
    Посты без текста (только фото или видео) не попадают."""
    with db() as conn:
        rows = conn.execute(
            "SELECT message_id, username, title, excerpt FROM channel_posts "
            "WHERE chat_id = ? AND ts > ? AND title != '' "
            "ORDER BY COALESCE(reactions, 0) DESC, COALESCE(views, 0) DESC LIMIT ?",
            (chat_id, time.time() - DIGEST_DAYS * DAY, DIGEST_TOP),
        ).fetchall()
    if not rows:
        return None
    return digest_chunks("📌 <b>Самое популярное за две недели</b>",
                         [(post_link(chat_id, r["username"], r["message_id"]), r["title"], r["excerpt"] or "")
                          for r in rows])


def digest_channels() -> list[int]:
    with db() as conn:
        rows = conn.execute("SELECT DISTINCT chat_id FROM channel_posts WHERE ts > ?",
                            (time.time() - DIGEST_DAYS * DAY,))
        return [r["chat_id"] for r in rows]


DIGEST_MIN_GAP = 7 * DAY  # если итоги выложили вручную (/postdigest), ближайший плановый выпуск пропускаем


def last_digest_at() -> float:
    with db() as conn:
        row = conn.execute("SELECT value FROM meta WHERE key = 'last_digest'").fetchone()
    return float(row[0]) if row else 0.0


async def send_weekly_digest(context: ContextTypes.DEFAULT_TYPE) -> None:
    if time.time() - last_digest_at() < DIGEST_MIN_GAP:
        log.info("Плановый дайджест пропущен: итоги уже выходили меньше недели назад")
        return
    await publish_digest(context)


async def publish_digest(context: ContextTypes.DEFAULT_TYPE) -> int:
    """Публикует итоги во все каналы. Возвращает, в сколько каналов ушло."""
    posted = 0
    for chat_id in digest_channels():
        await refresh_views(chat_id)
        chunks = build_digest(chat_id)
        if not chunks:
            continue
        try:
            for text in chunks:
                await context.bot.send_message(chat_id, text, parse_mode=ParseMode.HTML, disable_web_page_preview=True)
            log.info("Дайджест опубликован в канале %s", chat_id)
            posted += 1
        except TelegramError as e:
            log.error("Не удалось опубликовать дайджест в канале %s: %s", chat_id, e)
    if posted:
        with db() as conn:
            conn.execute("INSERT OR REPLACE INTO meta VALUES ('last_digest', ?)", (str(time.time()),))
    return posted


async def cmd_postdigest(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/postdigest — выложить итоги в канал прямо сейчас; ближайший плановый выпуск (если он через неделю или раньше) пропустится."""
    posted = await publish_digest(context)
    await update.message.reply_text(
        "✅ Итоги опубликованы в канале. Ближайший плановый выпуск пропущу, следующий выйдет по расписанию."
        if posted else "Не получилось: нет постов с текстом за две недели или бот не может писать в канал.")


async def cmd_digest(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Предпросмотр дайджеста в группе ассистента — в канал ничего не уходит."""
    channels = digest_channels()
    if not channels:
        await update.message.reply_text("За последнюю неделю бот не видел постов в канале. "
                                        "Проверьте, что он добавлен в канал администратором.")
        return
    for chat_id in channels:
        await refresh_views(chat_id)
        chunks = build_digest(chat_id)
        if not chunks:
            await update.message.reply_text("За две недели в канале не было постов с текстом.")
            continue
        for text in chunks:
            await update.message.reply_text(text, parse_mode=ParseMode.HTML, disable_web_page_preview=True)
        await update.message.reply_text("Это черновик, в канал ничего не ушло. Дайджест выходит сам 1-го и 15-го числа в 19:00 по Москве. "
                                        "Выложить сейчас: /postdigest")


class ChannelPageParser(HTMLParser):
    """Разбирает публичную страницу t.me/s/<канал>: номер поста, дата, текст."""

    def __init__(self):
        super().__init__()
        self.posts: list[dict] = []
        self._cur: dict | None = None
        self._text_depth = 0
        self._buf: list[str] = []
        self._in_views = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get("class") or ""
        if tag == "div" and "tgme_widget_message " in cls + " " and a.get("data-post"):
            self._cur = {"id": int(a["data-post"].rsplit("/", 1)[1]), "text": "", "ts": 0.0, "views": 0}
            self.posts.append(self._cur)
        elif self._cur is not None and tag == "div" and "tgme_widget_message_text" in cls and not self._cur["text"]:
            self._text_depth, self._buf = 1, []
        elif self._text_depth:
            if tag == "div":
                self._text_depth += 1
            if tag == "br":
                self._buf.append("\n")
        if self._cur is not None and tag == "span" and "tgme_widget_message_views" in cls:
            self._in_views = True
        if self._cur is not None and tag == "time" and a.get("datetime") and not self._cur["ts"]:
            self._cur["ts"] = datetime.fromisoformat(a["datetime"]).timestamp()

    def handle_endtag(self, tag):
        if self._in_views and tag == "span":
            self._in_views = False
        if self._text_depth and tag == "div":
            self._text_depth -= 1
            if not self._text_depth and self._cur is not None:
                self._cur["text"] = "".join(self._buf)

    def handle_data(self, data):
        if self._text_depth:
            self._buf.append(data)
        if self._in_views and self._cur is not None and data.strip():
            self._cur["views"] = parse_count(data.strip())


def parse_count(text: str) -> int:
    """«1.2K» → 1200, «3M» → 3000000, «845» → 845."""
    text = text.replace(",", ".").upper()
    mult = 1000 if text.endswith("K") else 1_000_000 if text.endswith("M") else 1
    try:
        return int(float(text.rstrip("KM")) * mult)
    except ValueError:
        return 0


async def fetch_channel_posts(username: str, pages: int) -> list[dict]:
    posts: dict[int, dict] = {}
    url = f"https://t.me/s/{username}"
    async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
        for _ in range(pages):
            r = await client.get(url)
            r.raise_for_status()
            parser = ChannelPageParser()
            parser.feed(r.text)
            if not parser.posts:
                break
            for p in parser.posts:
                posts.setdefault(p["id"], p)
            url = f"https://t.me/s/{username}?before={min(p['id'] for p in parser.posts)}"
    return sorted(posts.values(), key=lambda p: p["id"])


async def cmd_import(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/import doc_perepelitsa [страниц] — забрать старые посты открытого канала и показать дайджест."""
    if not context.args:
        await update.message.reply_text("Напишите так: /import название_канала (например, /import doc_perepelitsa)")
        return
    username = context.args[0].lstrip("@").removeprefix("https://t.me/").strip("/")
    pages = int(context.args[1]) if len(context.args) > 1 and context.args[1].isdigit() else 10
    await update.message.reply_text("Собираю посты канала, это займёт до минуты…")
    try:
        chat = await context.bot.get_chat(f"@{username}")
        posts = await fetch_channel_posts(username, pages)
    except Exception as e:  # noqa: BLE001
        await update.message.reply_text(f"Не получилось собрать посты: {e}")
        return
    with db() as conn:
        for p in posts:
            conn.execute(
                "INSERT INTO channel_posts (chat_id, message_id, username, title, media_group, ts, excerpt, views)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT(chat_id, message_id) DO UPDATE SET "
                "title = excluded.title, excerpt = excluded.excerpt, views = excluded.views",
                (chat.id, p["id"], username, post_title(p["text"]), None, p["ts"] or time.time(),
                 post_excerpt(p["text"]), p.get("views", 0)))
    rows = [(post_link(chat.id, username, p["id"]), post_title(p["text"]), post_excerpt(p["text"]))
            for p in reversed(posts) if post_title(p["text"])]
    if not rows:
        await update.message.reply_text("На странице канала постов не нашлось. Канал точно открытый?")
        return
    context.bot_data["full_digest"] = (chat.id, rows)
    for chunk in digest_chunks(f"📚 <b>Все публикации канала</b> ({len(rows)})", rows, FULL_INTRO):
        await update.message.reply_text(chunk, parse_mode=ParseMode.HTML, disable_web_page_preview=True)
    await update.message.reply_text("Это черновик, в канал ничего не ушло. Чтобы опубликовать — /postall")


async def cmd_postall(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    data = context.bot_data.get("full_digest")
    if not data:
        await update.message.reply_text("Сначала соберите дайджест командой /import название_канала")
        return
    chat_id, rows = data
    try:
        for chunk in digest_chunks("📚 <b>Все публикации канала</b>", rows, FULL_INTRO):
            await context.bot.send_message(chat_id, chunk, parse_mode=ParseMode.HTML, disable_web_page_preview=True)
    except TelegramError as e:
        await update.message.reply_text(f"Не удалось опубликовать: {e}")
        return
    await update.message.reply_text("✅ Опубликовано в канале")


# ---------- личка Натальи (Telegram для бизнеса) ----------

BUSINESS_KEYWORD = os.environ.get("BUSINESS_KEYWORD", "генетика")
BUSINESS_REPEAT_WINDOW = 10 * 60
BUSINESS_TEXT = (
    "Здравствуйте! Спасибо за интерес к генетике 🙂\n\n"
    "Всё о системе «ДНК-здоровье» — что показывает тест, как всё проходит и сколько стоит — я собрала в боте. "
    "Там же можно записаться. А вопросы пишите мне прямо сюда — отвечу сама."
)
business_replied: dict[int, float] = {}


def has_business_keyword(text: str | None) -> bool:
    norm = (text or "").lower().replace("ё", "е")
    return BUSINESS_KEYWORD.lower().replace("ё", "е")[:-1] in norm  # «генетик» ловит «генетика», «генетику»


async def on_business_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Сообщение в личку Натальи. Отвечаем только на кодовое слово и только собеседнику, не самой Наталье."""
    msg = update.business_message
    if not msg or not msg.from_user or msg.from_user.id != msg.chat.id:
        return  # это написала сама Наталья
    if not has_business_keyword(msg.text or msg.caption):
        return
    now = time.time()
    if now - business_replied.get(msg.chat.id, 0) < BUSINESS_REPEAT_WINDOW:
        return
    business_replied[msg.chat.id] = now
    link = f"https://t.me/{context.bot.username}?start=tg_dm"
    try:
        await context.bot.send_message(
            msg.chat.id,
            BUSINESS_TEXT,
            business_connection_id=msg.business_connection_id,
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("👉 Узнать о программе", url=link)]]),
        )
    except TelegramError as e:
        log.error("Не удалось ответить в личке Натальи: %s", e)
        return
    name = html.escape(msg.from_user.full_name or "без имени")
    if msg.from_user.username:
        name += f" (@{html.escape(msg.from_user.username)})"
    if ASSISTANT_CHAT_ID:
        try:
            await context.bot.send_message(
                ASSISTANT_CHAT_ID,
                f"💬 Личка Натальи в Telegram: {name} написал(а) «{BUSINESS_KEYWORD}» — отправила ссылку на бота.",
                parse_mode=ParseMode.HTML,
            )
        except TelegramError as e:
            log.warning("Не удалось уведомить ассистента: %s", e)


# ---------- комментарии в канале ----------

COMMENT_TEXT = (
    "Спасибо за интерес к генетике 🙂 Всё о системе «ДНК-здоровье» — что показывает тест, как всё проходит "
    "и сколько стоит — в боте. Там же можно задать вопрос или оставить заявку."
)
comment_replied: dict[int, float] = {}


async def on_group_comment(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Комментарий под постом канала (группа обсуждения). Отвечаем только на кодовое слово."""
    msg = update.message
    if not msg.from_user or msg.from_user.is_bot or not has_business_keyword(msg.text or msg.caption):
        return
    now = time.time()
    if now - comment_replied.get(msg.from_user.id, 0) < BUSINESS_REPEAT_WINDOW:
        return
    comment_replied[msg.from_user.id] = now
    link = f"https://t.me/{context.bot.username}?start=tg_comments"
    try:
        await msg.reply_text(
            COMMENT_TEXT,
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("👉 Узнать о программе", url=link)]]),
        )
    except TelegramError as e:
        log.error("Не удалось ответить на комментарий: %s", e)
        return
    if ASSISTANT_CHAT_ID:
        name = html.escape(msg.from_user.full_name or "без имени")
        if msg.from_user.username:
            name += f" (@{html.escape(msg.from_user.username)})"
        try:
            await context.bot.send_message(
                ASSISTANT_CHAT_ID,
                f"💬 Комментарий в канале: {name} написал(а) «{BUSINESS_KEYWORD}» — ответила ссылкой на бота.",
                parse_mode=ParseMode.HTML,
            )
        except TelegramError as e:
            log.warning("Не удалось уведомить ассистента: %s", e)


async def log_incoming(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Запись о каждом входящем событии — чтобы было видно, что бот получает (без текста клиентов)."""
    chat = update.effective_chat
    msg = update.effective_message
    kind = next((k for k in ("message", "business_message", "channel_post", "callback_query", "edited_message",
                             "my_chat_member", "chat_member") if getattr(update, k, None)), "other")
    is_cmd = bool(msg and msg.text and msg.text.startswith("/"))
    log.info("входящее %s: %s, чат %s (%s)%s", update.update_id, kind, chat.id if chat else "-",
             chat.type if chat else "-", f", команда {msg.text.split()[0]}" if is_cmd else "")


def main() -> None:
    app = Application.builder().token(BOT_TOKEN).post_init(post_init).build()
    assistant = filters.Chat(ASSISTANT_CHAT_ID) if ASSISTANT_CHAT_ID else filters.Chat(chat_id=[])

    app.add_error_handler(on_error)
    app.add_handler(TypeHandler(Update, log_incoming), group=-1)
    app.add_handler(MessageHandler(filters.UpdateType.BUSINESS_MESSAGE, on_business_message))
    app.add_handler(CommandHandler("chatid", cmd_chatid))
    app.add_handler(CommandHandler("stats", cmd_stats, filters=assistant))
    app.add_handler(CommandHandler("people", cmd_people, filters=assistant))
    app.add_handler(CommandHandler("want", cmd_want, filters=assistant))
    app.add_handler(CommandHandler("balance", cmd_balance, filters=assistant))
    app.add_handler(CommandHandler("digest", cmd_digest, filters=assistant))
    app.add_handler(CommandHandler("import", cmd_import, filters=assistant))
    app.add_handler(CommandHandler("postall", cmd_postall, filters=assistant))
    app.add_handler(CommandHandler("postdigest", cmd_postdigest, filters=assistant))
    app.add_handler(MessageHandler(filters.UpdateType.CHANNEL_POST, on_channel_post))
    app.add_handler(MessageReactionHandler(on_reaction_count,
                                           message_reaction_types=MessageReactionHandler.MESSAGE_REACTION_COUNT_UPDATED))
    app.add_handler(MessageHandler(
        filters.UpdateType.MESSAGE & filters.ChatType.GROUPS & ~assistant & ~filters.COMMAND, on_group_comment))
    app.add_handler(MessageHandler(filters.UpdateType.MESSAGE & assistant & filters.REPLY & ~filters.COMMAND,
                                   assistant_reply))

    # Только обычные сообщения боту: переписка из лички Натальи сюда попадать не должна.
    private = filters.UpdateType.MESSAGE & filters.ChatType.PRIVATE & ~assistant
    app.add_handler(CommandHandler("start", cmd_start, filters=private))
    app.add_handler(CommandHandler("menu", command("START"), filters=private))
    app.add_handler(CommandHandler("price", command("PRICE"), filters=private))
    app.add_handler(CommandHandler("help", command("FAQ"), filters=private))
    app.add_handler(CommandHandler("stop", command("STOP_FOLLOW"), filters=private))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(private & filters.TEXT & ~filters.COMMAND, on_text))
    app.add_handler(MessageHandler(private & ~filters.TEXT & ~filters.COMMAND, on_media))

    app.job_queue.run_repeating(send_followups, interval=600, first=30)
    app.job_queue.run_repeating(check_server_balance, interval=DAY, first=60)
    # Дайджест 1-го и 15-го числа в 19:00 по Москве.
    for day in (1, 15):
        app.job_queue.run_monthly(send_weekly_digest, when=dtime(19, 0, tzinfo=ZoneInfo("Europe/Moscow")), day=day,
                                  name=f"digest_{day}")
    log.info("Бот запущен")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
