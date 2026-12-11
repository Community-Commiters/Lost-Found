"""/remove and /claims: moderator tools for taking posts down and reviewing claims."""

from types import SimpleNamespace

from telegram.error import TelegramError

import bot
from tests.conftest import MOD_ID, make_user, save

CHANNEL = bot.CHANNEL_ID


async def run(h, user, handler, *args):
    """Run a command handler with command arguments."""
    message = SimpleNamespace(replies=[])

    async def reply_text(text, **kwargs):
        message.replies.append(SimpleNamespace(text=text, **kwargs))

    message.reply_text = reply_text
    update = SimpleNamespace(effective_message=message, effective_user=user)
    context = h.context(user)
    context.args = list(args)
    await handler(update, context)
    return message


def status(report_id):
    return bot.fetch_report(report_id)["status"]


# --- /remove ------------------------------------------------------------------


async def test_remove_is_moderator_only(h, bob):
    report_id = save(status=bot.REPORT_POSTED)
    msg = await run(h, bob, bot.remove_command, str(report_id))
    assert msg.replies[-1].text == "This command is for moderators only."
    assert status(report_id) == bot.REPORT_POSTED


async def test_remove_usage_and_unknown_report(h, mod):
    msg = await run(h, mod, bot.remove_command)
    assert msg.replies[-1].text.startswith("Usage: /remove")
    msg = await run(h, mod, bot.remove_command, "abc")
    assert msg.replies[-1].text.startswith("Usage: /remove")
    msg = await run(h, mod, bot.remove_command, "404")
    assert msg.replies[-1].text == "Report #404 does not exist."


async def test_remove_only_works_on_posted_reports(h, mod):
    report_id = save()  # pending_review
    msg = await run(h, mod, bot.remove_command, str(report_id))
    assert "not published (status: pending_review)" in msg.replies[-1].text
    assert h.bot.calls == []


async def test_remove_deletes_channel_post_and_notifies_reporter(h, mod):
    report_id = save(status=bot.REPORT_POSTED)
    with bot.db_session() as db:
        db.execute("UPDATE reports SET channel_message_id = 777 WHERE id = ?", (report_id,))

    msg = await run(h, mod, bot.remove_command, f"#{report_id}", "duplicate", "post")

    row = bot.fetch_report(report_id)
    assert row["status"] == bot.REPORT_REMOVED
    assert row["moderated_by"] == MOD_ID and row["reject_reason"] == "duplicate post"
    deletion = h.bot.to(CHANNEL)[0]
    assert deletion.method == "delete_message" and deletion.message_id == 777
    assert "The channel post was deleted" in msg.replies[-1].text
    note = h.bot.texts_to(1)[-1]
    assert "was removed from the channel" in note and "Reason: duplicate post" in note


async def test_remove_without_reason(h, mod):
    report_id = save(status=bot.REPORT_POSTED)
    await run(h, mod, bot.remove_command, str(report_id))
    assert bot.fetch_report(report_id)["reject_reason"] is None
    assert "Reason:" not in h.bot.texts_to(1)[-1]


async def test_remove_still_marks_report_when_channel_delete_fails(h, mod):
    report_id = save(status=bot.REPORT_POSTED)
    h.bot.fail_for(CHANNEL, TelegramError("message can't be deleted"), method="delete_message")
    msg = await run(h, mod, bot.remove_command, str(report_id))
    assert status(report_id) == bot.REPORT_REMOVED
    assert "could not delete the channel post" in msg.replies[-1].text


async def test_removed_report_can_no_longer_be_claimed(h, mod, bob):
    report_id = save(status=bot.REPORT_POSTED)
    await run(h, mod, bot.remove_command, str(report_id))
    q = await h.press(bob, f"claim:{report_id}")
    assert q.answers[-1].text == "This announcement is no longer available."


async def test_remove_twice_is_refused(h, mod):
    report_id = save(status=bot.REPORT_POSTED)
    await run(h, mod, bot.remove_command, str(report_id))
    msg = await run(h, mod, bot.remove_command, str(report_id))
    assert "not published (status: removed)" in msg.replies[-1].text


# --- /claims --------------------------------------------------------------------


async def test_claims_is_moderator_only(h, bob):
    msg = await run(h, bob, bot.claims_command, "1")
    assert msg.replies[-1].text == "This command is for moderators only."


async def test_claims_usage_and_unknown_report(h, mod):
    msg = await run(h, mod, bot.claims_command)
    assert msg.replies[-1].text == "Usage: /claims <report number>"
    msg = await run(h, mod, bot.claims_command, "404")
    assert msg.replies[-1].text == "Report #404 does not exist."


async def test_claims_for_report_without_claims(h, mod):
    report_id = save(status=bot.REPORT_POSTED)
    msg = await run(h, mod, bot.claims_command, str(report_id))
    assert "No one has responded" in msg.replies[-1].text


async def test_claims_lists_history_in_order(h, mod):
    report_id = save(status=bot.REPORT_POSTED)
    first = bot.save_claim(
        report_id, make_user(2, "bob"), "red scratch", bot.CLAIM_GOT_ITEM,
        enforce_limits=False,
    )
    second = bot.save_claim(
        report_id, make_user(3, None), "x" * 300, bot.CLAIM_CONTACT_POSTER,
        enforce_limits=False,
    )
    bot.set_claim_status(first, bot.CLAIM_APPROVED)

    msg = await run(h, mod, bot.claims_command, str(report_id))
    text = msg.replies[-1].text
    assert text.index(f"Claim #{first} — approved") < text.index(f"Claim #{second} — pending")
    assert "Responder: @bob (ID 2)" in text
    assert "Responder: no username (ID 3)" in text
    assert "Response: I got my lost item" in text
    assert "Details: red scratch" in text
    assert "x" * 200 + "…" in text and "x" * 201 not in text


async def test_claims_splits_long_history_into_several_messages(h, mod):
    report_id = save(status=bot.REPORT_POSTED)
    for n in range(30):
        bot.save_claim(
            report_id, make_user(10 + n, f"user{n}"), "d" * 200,
            bot.CLAIM_GOT_ITEM, enforce_limits=False,
        )
    msg = await run(h, mod, bot.claims_command, str(report_id))
    assert len(msg.replies) > 1
    assert all(len(r.text) <= 4096 for r in msg.replies)


def test_fetch_claims_for_report_only_returns_that_report():
    a, b = save(status=bot.REPORT_POSTED), save(status=bot.REPORT_POSTED)
    bot.save_claim(a, make_user(2), "one", bot.CLAIM_GOT_ITEM, enforce_limits=False)
    bot.save_claim(b, make_user(2), "two", bot.CLAIM_GOT_ITEM, enforce_limits=False)
    assert [c["detail"] for c in bot.fetch_claims_for_report(a)] == ["one"]


def test_version_is_semver():
    import re

    assert re.fullmatch(r"\d+\.\d+\.\d+", bot.__version__)
