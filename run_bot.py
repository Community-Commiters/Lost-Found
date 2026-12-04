"""Entry point for the Lost & Found bot: `python run_bot.py`.

All handlers, including /help, /myreports and /search, are registered in
bot.main(), so this file and `python bot.py` start exactly the same bot.
"""

from bot import main

if __name__ == "__main__":
    main()
