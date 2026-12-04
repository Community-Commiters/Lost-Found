"""Entry point for the Lost & Found bot and its public commands."""

import bot
from location_search import callback_route, search_command
from myreports import myreports_command
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters,
)


def main() -> None:
    """Build and run the bot with its public and moderator commands."""
    bot.init_db()
    app = Application.builder().token(bot.BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", bot.start))
    app.add_handler(CommandHandler("help", bot.help_command))
    app.add_handler(CommandHandler("found", bot.start_found))
    app.add_handler(CommandHandler("lost", bot.start_lost))
    app.add_handler(CommandHandler("cancel", bot.cancel))
    app.add_handler(CommandHandler("pending", bot.pending_command))
    app.add_handler(CommandHandler("remove", bot.remove_command))
    app.add_handler(CommandHandler("claims", bot.claims_command))
    app.add_handler(CommandHandler("myreports", myreports_command))
    app.add_handler(CommandHandler("search", search_command))

    for pattern, callback in bot.CALLBACK_ROUTES:
        app.add_handler(CallbackQueryHandler(callback, pattern=pattern))
    pattern, callback = callback_route()
    app.add_handler(CallbackQueryHandler(callback, pattern=pattern))
    app.add_handler(CallbackQueryHandler(bot.on_unknown_button))
    app.add_handler(MessageHandler(filters.PHOTO, bot.handle_photo))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, bot.handle_text))
    app.add_error_handler(bot.error_handler)

    if app.job_queue is None:
        raise RuntimeError(
            "The scheduler is not installed. Run: python -m pip install -r requirements.txt"
        )
    app.job_queue.run_repeating(
        bot.run_schedule,
        interval=bot.SCHEDULER_INTERVAL_SECONDS,
        first=5,
        name="schedule",
    )

    if not bot.MODERATOR_IDS:
        bot.logger.warning(
            "ADMIN_USER_IDS is empty: reports are approved automatically "
            "(the publishing schedule still applies)."
        )

    print("Lost & Found bot v1.3.0 is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
