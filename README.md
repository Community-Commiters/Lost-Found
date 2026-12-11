# Lost&Found bot - https://t.me/NewUULostFoundBot

Current version: see [CHANGELOG.md](CHANGELOG.md).

## Setup

Copy `bot.py`, `run_bot.py`, `myreports.py`, `location_search.py` and `requirements.txt` into your repo folder. Keep your existing `.env` file. Required entries:

```
BOT_TOKEN=...
CHANNEL_ID=@your_public_channel (or private numeric chat ID)
ADMIN_USER_IDS=111111,222222   (moderators; the old ADMIN_USER_ID still works)
```

Optional entries: `TIMEZONE` (default `Asia/Tashkent`), `PUBLISH_START_HOUR` (default `9`), `PUBLISH_END_HOUR` (default `22`).

### macOS and Linux

```
cd lost-found-bot
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### Windows

```
cd lost-found-bot
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

Start the bot with:

```
python run_bot.py
```

(`python bot.py` starts the same bot.)

The bot creates `lost_found.db` automatically in the same folder.

## Commands

| Command | Who | What it does |
| --- | --- | --- |
| `/start` | everyone | Welcome message and main menu |
| `/found`, `/lost` | everyone | Start a FOUND or LOST report |
| `/search` | everyone | Browse published FOUND and LOST reports by common location |
| `/myreports` | everyone (private chat) | Check the status of your ten most recent reports |
| `/cancel` | everyone | Cancel the current report or reply |
| `/pending` | moderators | Reports waiting for review, scheduled, or failed |
| `/remove <report number> [reason]` | moderators | Delete a published post and notify the reporter |
| `/claims <report number>` | moderators | Show the claim history of a report |

Use `/search` and choose a common location to view up to ten recent published reports there. Search results show item details but never include the reporter's contact information. Reports awaiting moderation are not visible.

## Spam prevention

The bot allows up to three FOUND/LOST report flows and five claim flows per
user in a rolling hour, with at least 60 seconds between starting flows. A user is
temporarily blocked from submitting after three rate-limit violations in an
hour. A user can claim a given report only once; claim details and report
answers are limited to 500 characters. These limits are stored in SQLite and
apply to both FOUND and LOST claim flows.

## Tests

```
python -m pip install -r requirements-dev.txt
python -m pytest
```

For testing the announcements through Telegram, read "Lost&Found Telegram Bot — User Guide.pdf" in the repo folder.
