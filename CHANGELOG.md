# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.2.1] - 2026-12-04

### Fixed

- Channel posts no longer show the poster's Telegram username or phone
  number (NFR-02, FR-05). The contact line now says to reply through the
  bot. The contact is still saved, and the bot sends it only to someone the
  poster approves. The preview tells the poster this, and the phone-number
  prompt no longer says the number will be published.
- Buttons from an earlier question no longer change a report at a later
  step. Before, tapping an old location button while typing a phone number
  saved the number as the place, and tapping a hand-off button during a LOST
  report skipped the location and photo questions. The bot now answers that
  the button is no longer active.
- `bot.__version__` was still `1.1.0` in the 1.2.0 release, and `run_bot.py`
  printed a hard-coded version. Both now use `bot.__version__`, and a test
  checks that it matches the latest entry in this file.
- `python bot.py` started the bot without `/myreports`. All commands are now
  registered in `bot.main()`, and `run_bot.py` calls it, so both commands
  start the same bot.
- The version links at the bottom of this file pointed to `v1.x.x` tags,
  but the repository's tags have no `v` prefix (`1.1.0`, `1.2.0`).

## [1.2.0] - 2026-12-04

### Added

- People who have submitted a report can now use `/myreports` in a private chat
  to check the status of their ten most recent reports, from moderator review
  through publication or removal. The list is private and does not include
  contact details.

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
- `README.md`: Windows instructions now use `.venv\Scripts\activate`.

## [1.0.0] - 2026-12-04

First release of the `python-telegram-bot` version of the Lost&Found bot.

### Added

- Step-by-step FOUND and LOST reporting, with photos, locations, contact
  options, a preview, and `/found`, `/lost`, `/start` and `/cancel` commands.
- Moderator review before publication, scheduled publishing, failure retries,
  and the `/pending` command.
- Private claim conversations. The person who posted a report approves or
  declines before their contact details are shared.
- SQLite storage that upgrades databases created by older bot versions, plus
  an automated pytest suite.

[Unreleased]: https://github.com/Community-Commiters/Lost-Found/compare/1.2.1...HEAD
[1.2.1]: https://github.com/Community-Commiters/Lost-Found/compare/1.2.0...1.2.1
[1.2.0]: https://github.com/Community-Commiters/Lost-Found/compare/1.1.0...1.2.0
[1.1.0]: https://github.com/Community-Commiters/Lost-Found/releases/tag/1.1.0
