"""Private report-history command for the Lost & Found bot."""

from __future__ import annotations

from typing import Sequence

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

import bot

REPORT_HISTORY_LIMIT = 10
MYREPORTS_CALLBACK_PREFIX = "myreports"
STATUS_LABELS = {
    bot.REPORT_PENDING_REVIEW: "Waiting for moderator review",
    bot.REPORT_SCHEDULED: "Scheduled for publication",
    bot.REPORT_PUBLISHING: "Being published",
    bot.REPORT_POSTED: "Published",
    bot.REPORT_FAILED: "Publication failed; a moderator will retry",
    bot.REPORT_REJECTED: "Not approved",
    bot.REPORT_REMOVED: "Removed from the channel",
}


def fetch_user_reports(user_id: int, page: int = 0) -> Sequence:
    """Return one page of a user's reports without exposing contact data."""
    offset = max(0, page) * REPORT_HISTORY_LIMIT
    with bot.db_session() as db:
        return db.execute(
            """SELECT id, kind, description, status, created_at
               FROM reports WHERE user_id = ? ORDER BY id DESC LIMIT ? OFFSET ?""",
            (user_id, REPORT_HISTORY_LIMIT, offset),
        ).fetchall()


def count_user_reports(user_id: int) -> int:
    """Return the number of reports owned by a user."""
    with bot.db_session() as db:
        return db.execute(
            "SELECT COUNT(*) FROM reports WHERE user_id = ?", (user_id,)
        ).fetchone()[0]


def reports_keyboard(page: int, total: int) -> InlineKeyboardMarkup | None:
    page_count = (total + REPORT_HISTORY_LIMIT - 1) // REPORT_HISTORY_LIMIT
    buttons = []
    if page > 0:
        buttons.append(
            InlineKeyboardButton(
                "Previous", callback_data=f"{MYREPORTS_CALLBACK_PREFIX}:{page - 1}"
            )
        )
    if page + 1 < page_count:
        buttons.append(
            InlineKeyboardButton(
                "Next", callback_data=f"{MYREPORTS_CALLBACK_PREFIX}:{page + 1}"
            )
        )
    return InlineKeyboardMarkup([buttons]) if buttons else None


def format_user_reports(
    reports: Sequence, page: int = 0, total: int | None = None
) -> str:
    if not reports:
        return "You haven't submitted any reports yet. Use /found or /lost to get started."

    page_count = (
        (total + REPORT_HISTORY_LIMIT - 1) // REPORT_HISTORY_LIMIT
        if total is not None
        else 1
    )
    heading = (
        f"Your reports (page {page + 1} of {page_count}):"
        if page_count > 1
        else "Your recent reports:"
    )
    lines = [heading]
    for report in reports:
        kind = (report["kind"] or bot.KIND_FOUND).upper()
        description = (report["description"] or "(no description)").strip()
        status = STATUS_LABELS.get(report["status"], report["status"].replace("_", " ").capitalize())
        lines.append(f"#{report['id']} · {kind} · {description}\n   {status}")
    return "\n\n".join(lines)


async def myreports_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show the caller's reports in pages of ten in a private chat."""
    message = update.effective_message
    chat = update.effective_chat
    if chat.type != "private":
        await message.reply_text("For privacy, please use /myreports in a private chat with the bot.")
        return

    user_id = update.effective_user.id
    total = count_user_reports(user_id)
    reports = fetch_user_reports(user_id)
    await message.reply_text(
        format_user_reports(reports, total=total),
        reply_markup=reports_keyboard(0, total),
    )


async def on_myreports_page(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show the requesting user's selected report-history page."""
    query = update.callback_query
    if update.effective_chat.type != "private":
        await query.answer(
            "For privacy, please use /myreports in a private chat with the bot.",
            show_alert=True,
        )
        return
    await query.answer()

    user_id = query.from_user.id
    total = count_user_reports(user_id)
    page_count = (total + REPORT_HISTORY_LIMIT - 1) // REPORT_HISTORY_LIMIT
    requested_page = int(context.match.group(1))
    page = min(requested_page, max(0, page_count - 1))
    reports = fetch_user_reports(user_id, page)
    await query.edit_message_text(
        format_user_reports(reports, page, total),
        reply_markup=reports_keyboard(page, total),
    )


def callback_route():
    return rf"^{MYREPORTS_CALLBACK_PREFIX}:(\d+)$", on_myreports_page
