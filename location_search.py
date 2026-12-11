"""Search published reports by their common location."""

from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

import bot

SEARCH_CALLBACK_PREFIX = "search_location"
SEARCH_RESULT_LIMIT = 10
OTHER_CALLBACK_VALUE = "other"
OTHER_PLACES_LABEL = "Other places"
SEARCHABLE_LOCATIONS = tuple(
    location for location in bot.FOUND_LOCATIONS if location != bot.OTHER_LOCATION
)


def location_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        InlineKeyboardButton(location, callback_data=f"{SEARCH_CALLBACK_PREFIX}:{index}")
        for index, location in enumerate(SEARCHABLE_LOCATIONS)
    ]
    rows = [buttons[index:index + 2] for index in range(0, len(buttons), 2)]
    # Reports whose place was typed manually are stored as OTHER_LOCATION.
    rows.append([
        InlineKeyboardButton(
            OTHER_PLACES_LABEL,
            callback_data=f"{SEARCH_CALLBACK_PREFIX}:{OTHER_CALLBACK_VALUE}",
        )
    ])
    return InlineKeyboardMarkup(rows)


def fetch_posted_reports(location: str):
    with bot.db_session() as db:
        return db.execute(
            """SELECT id, kind, description, found_detail, created_at
               FROM reports
               WHERE status = ? AND found_place = ?
               ORDER BY id DESC LIMIT ?""",
            (bot.REPORT_POSTED, location, SEARCH_RESULT_LIMIT),
        ).fetchall()


def format_search_results(location: str, reports) -> str:
    if not reports:
        return f"No published reports found at {location}."

    lines = [f"Published reports at {location}:"]
    for report in reports:
        kind = (report["kind"] or bot.KIND_FOUND).upper()
        description = (report["description"] or "(no description)").strip()
        if len(description) > 160:
            description = description[:157].rstrip() + "…"
        detail = (report["found_detail"] or "").strip()
        if detail and detail.casefold() != location.casefold():
            lines.append(f"#{report['id']} · {kind} · {description}\n   {detail}")
        else:
            lines.append(f"#{report['id']} · {kind} · {description}")
    return "\n\n".join(lines)


async def search_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(
        "Choose a location to see published FOUND and LOST reports:",
        reply_markup=location_keyboard(),
    )


async def on_location_chosen(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    choice = context.match.group(1)
    if choice == OTHER_CALLBACK_VALUE:
        reports = fetch_posted_reports(bot.OTHER_LOCATION)
        await query.message.reply_text(format_search_results(OTHER_PLACES_LABEL, reports))
        return

    try:
        location = SEARCHABLE_LOCATIONS[int(choice)]
    except (IndexError, TypeError, ValueError):
        await query.message.reply_text("Invalid location selection.")
        return

    reports = fetch_posted_reports(location)
    await query.message.reply_text(format_search_results(location, reports))


def callback_route():
    return rf"^{SEARCH_CALLBACK_PREFIX}:(\d+|{OTHER_CALLBACK_VALUE})$", on_location_chosen
