"""Private report-history command for the Lost & Found bot."""

from __future__ import annotations

from typing import Sequence

from telegram import Update
from telegram.ext import ContextTypes

import bot

REPORT_HISTORY_LIMIT = 10
STATUS_LABELS = {
    bot.REPORT_PENDING_REVIEW: "Waiting for moderator review",
    bot.REPORT_SCHEDULED: "Scheduled for publication",
    bot.REPORT_PUBLISHING: "Being published",
    bot.REPORT_POSTED: "Published",
    bot.REPORT_FAILED: "Publication failed; a moderator will retry",
    bot.REPORT_REJECTED: "Not approved",
    bot.REPORT_REMOVED: "Removed from the channel",
}


def fetch_user_reports(user_id: int) -> Sequence:
    """Return a user's most recent reports without exposing contact data."""
    with bot.db_session() as db:
        return db.execute(
            """SELECT id, kind, description, status, created_at
               FROM reports WHERE user_id = ? ORDER BY id DESC LIMIT ?""",
            (user_id, REPORT_HISTORY_LIMIT),
        ).fetchall()


def format_user_reports(reports: Sequence) -> str:
    if not reports:
        return "You haven't submitted any reports yet. Use /found or /lost to get started."

    lines = ["Your recent reports:"]
    for report in reports:
        kind = (report["kind"] or bot.KIND_FOUND).upper()
        description = (report["description"] or "(no description)").strip()
        status = STATUS_LABELS.get(report["status"], report["status"].replace("_", " ").capitalize())
        lines.append(f"#{report['id']} · {kind} · {description}\n   {status}")
    return "\n\n".join(lines)


async def myreports_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show the caller's own ten most recent reports in a private chat."""
    message = update.effective_message
    chat = update.effective_chat
    if chat.type != "private":
        await message.reply_text("For privacy, please use /myreports in a private chat with the bot.")
        return

    reports = fetch_user_reports(update.effective_user.id)
    await message.reply_text(format_user_reports(reports))
