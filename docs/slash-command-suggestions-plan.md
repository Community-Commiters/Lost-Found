# Slash-command suggestions: pre-implementation plan

Planning recorded before changes to bot.py or tests.
Implementation start (UTC): 
2026-12-11 09:50:09 UTC

## Weakness and criteria

Telegram slash-command suggestions are not reliably available because the bot
does not publish its registered commands with set_my_commands(). Choose a
solution based on development cost, implementation risk, maintainability,
user experience, and security.

## Alternatives

| Option | Estimated time | Production lines | Assessment |
| --- | --- | --- | --- |
| A. Do nothing | 0 hours | 0 | No risk, but the discovery problem remains. |
| B. Publish all commands globally | 0.5 hours | 5–15 | Simple, but exposes moderator commands in regular users' suggestions. |
| C. Role-based visibility | 1–2 hours | 15–35 | Good UX with limited changes; low–medium risk. Selected. |
| D. Centralized command configuration | 3–4 hours | 50–100 | More structure, but unnecessary complexity for this feature. |

C publishes 7 commands by default and all 10 in each configured moderator's
private chat. Existing moderator permission checks remain the authorization
boundary; hiding a command is not access control.

## Predictions to check after implementation

- Development time: 1–2 hours, measured from the start above.
- Changed production lines: 15–35; count test and documentation lines separately.
- Tests affected: a small number, primarily application-startup tests.
- New registration tests: approximately 4–6 cases.
- Existing test regressions: none expected.
- New bugs: low risk. Check empty and multiple moderator IDs and what happens
  if Telegram cannot apply a chat-specific list for a moderator.
