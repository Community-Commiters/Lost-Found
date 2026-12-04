# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.1.0] - 2026-12-04

### Added

- `/remove <report number> [reason]` moderator command. It deletes the
  announcement from the channel, marks the report as `removed`, and tells the
  reporter, including the reason if one was given (FR-06).
- `/claims <report number>` moderator command. It shows the claim history of a
  report: who responded, the type of response, the status (pending, approved,
  declined, notification failed), when, and the details they gave
  (FR-06, NFR-07). Long histories are split into several messages.
- New report status `removed`, with a `posted -> removed` transition that is
  atomic like the other status changes.
- `__version__` constant in `bot.py`. The version is printed at startup.
- Tests for the two new commands (`tests/test_admin_tools.py`).
- Rewritten `README.md` section listing every command, with the commands
  available to moderators.

### Changed

- The startup message now includes the bot version.
- `FakeBot` in `tests/conftest.py` supports `delete_message`, and
  `tests/test_main.py` expects the two new commands to be registered.

### Removed

- Unused modules left over from the earlier aiogram prototype: `posts.py`,
  `keyboards.py`, `states.py` and `utils.py`. `bot.py` does not import them and
  `aiogram` is not in `requirements.txt`.

### Fixed

- Once a report is removed, its "I think this is mine" / "I found this item"
  buttons stop working immediately, even if Telegram refuses to delete the
  channel message.
- `README.md`: Windows instructions used the macOS/Linux
  `source .venv/bin/activate` command; they now use `.venv\Scripts\activate`.

## [1.0.0] - YYYY-MM-DD

First release of the `python-telegram-bot` version of the Lost&Found bot.

### Added

- Step-by-step FOUND report (photo, description, location, hand-off, contact,
  preview) and shorter LOST report, with `/found`, `/lost`, `/start` and
  `/cancel`, a reply keyboard, and inline buttons.
- List of campus locations, hand-off options (Student Affairs, security,
  library staff, left in place, other) and three contact options (Telegram
  username, phone number, contact through the bot).
- Moderation: every report is reviewed before publication. Moderators
  approve, reject with an optional reason, or retry a failed publication.
  `ADMIN_USER_IDS` accepts several moderators; the old `ADMIN_USER_ID` still
  works. Without moderators, reports are approved automatically.
- `/pending` moderator command listing reports waiting for review, scheduled
  and failed.
- Publishing schedule (NFR-01): reports go out between 09:00 and 22:00 in the
  configured `TIMEZONE`, otherwise at 09:00 the next morning. A scheduler runs
  every minute and reminds moderators 30 minutes before the two-hour deadline.
- Private claim flow: "I think this is mine" on FOUND posts and "I found this
  item" on LOST posts. The poster approves or declines before any contact
  detail is shared (NFR-02), and moderators are told about every claim.
- SQLite storage (`lost_found.db`) that upgrades databases created by older
  versions of the bot.
- Protection against duplicate submissions and double publication, and
  handling of unreachable users and long announcements.
- Automated test suite (`pytest`).

[Unreleased]: https://github.com/<your-org>/lost-found-bot/compare/v1.1.0...HEAD
[1.1.0]: https://github.com/<your-org>/lost-found-bot/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/<your-org>/lost-found-bot/releases/tag/v1.0.0
