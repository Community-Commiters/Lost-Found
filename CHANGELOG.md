# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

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

[Unreleased]: https://github.com/Community-Commiters/Lost-Found/compare/v1.2.0...HEAD
[1.2.0]: https://github.com/Community-Commiters/Lost-Found/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/Community-Commiters/Lost-Found/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/Community-Commiters/Lost-Found/releases/tag/v1.0.0
