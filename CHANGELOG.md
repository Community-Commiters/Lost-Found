# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.3.1] - 2026-12-04

### Fixed

- Channel posts no longer show the poster's Telegram username or phone
  number (NFR-02, FR-05). The post now says to reply through the bot. The
  contact is still saved, and the bot sends it only to someone the poster
  approves. The preview and the phone-number question now tell the poster
  this.
- Buttons left over from an earlier question no longer change a report at a
  later step. Before, tapping an old location button while typing a phone
  number saved the number as the place, and tapping a hand-off button during
  a LOST report skipped the location and photo questions. The bot now says
  the button is no longer active.
- `run_bot.py` printed a version typed in by hand, separate from
  `bot.__version__` (1.2.0 shipped with `bot.__version__` still at `1.1.0`).
  Both now use `bot.__version__`, and a test checks that it matches the
  latest version in this file.
- `python bot.py` started the bot without `/help`, `/myreports` and
  `/search`. All commands are now registered in `bot.main()`, and
  `run_bot.py` calls it, so `python bot.py` and `python run_bot.py` start
  the same bot.
- `/help` did not list `/search`.
- The version links at the bottom of this file pointed to tags named
  `v1.x.x`, but the repository's tags have no `v` (`1.1.0`, `1.2.0`). The
  1.3.0 link also had `/` instead of `...`.

## [1.3.0] - 2026-12-04

### Added

- `/search` lets users browse up to ten recent published FOUND and LOST reports by common location.
- Location search results show item descriptions and exact-place details while excluding reporter contact information and unpublished reports.
- Tests for location keyboard generation, published-report filtering, privacy, and empty results.
- `/help` lists the available commands.

## [1.2.0] - 2026-12-04

### Added

- People who have submitted a report can now use `/myreports` in a private chat to check the status of their ten most recent reports.

## [1.1.0] - 2026-12-04

### Added

- `/remove <report number> [reason]` moderator command.
- `/claims <report number>` moderator command.
- New report status `removed`.
- `__version__` constant in `bot.py`.

## [1.0.0] - 2026-12-04

First release of the `python-telegram-bot` version of the Lost&Found bot.

[Unreleased]: https://github.com/Community-Commiters/Lost-Found/compare/1.3.1...HEAD
[1.3.1]: https://github.com/Community-Commiters/Lost-Found/compare/1.3.0...1.3.1
[1.3.0]: https://github.com/Community-Commiters/Lost-Found/compare/1.2.0...1.3.0
[1.2.0]: https://github.com/Community-Commiters/Lost-Found/compare/1.1.0...1.2.0
[1.1.0]: https://github.com/Community-Commiters/Lost-Found/releases/tag/1.1.0
