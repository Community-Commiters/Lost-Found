# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.3.0] - 2026-12-04

### Added

- `/search` lets users browse up to ten recent published FOUND and LOST reports by common location.
- Location search results show item descriptions and exact-place details while excluding reporter contact information and unpublished reports.
- Tests for location keyboard generation, published-report filtering, privacy, and empty results.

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

[Unreleased]: https://github.com/Community-Commiters/Lost-Found/compare/v1.3.0...HEAD
[1.3.0]: https://github.com/Community-Commiters/Lost-Found/compare/v1.2.0/v1.3.0
[1.2.0]: https://github.com/Community-Commiters/Lost-Found/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/Community-Commiters/Lost-Found/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/Community-Commiters/Lost-Found/releases/tag/v1.0.0
