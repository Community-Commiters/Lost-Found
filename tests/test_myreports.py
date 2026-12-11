"""Tests for the private /myreports command."""

import pytest
from types import SimpleNamespace

import bot
from myreports import fetch_user_reports, format_user_reports, myreports_command


def test_fetch_user_reports_returns_only_callers_latest_ten(alice):
    for index in range(12):
        flow = bot.ReportFlow(
            kind=bot.KIND_FOUND,
            step=bot.Step.PREVIEW,
            user_id=alice.id,
            username="@alice",
            description=f"Item {index}",
            found_place="Library",
            found_detail="Near the entrance",
            handoff="",
            handoff_detail="",
            contact_type=bot.CONTACT_BOT,
        )
        bot.save_report(
            flow, alice, f"2026-11-20T12:{index:02d}:00", enforce_limits=False
        )

    other = bot.ReportFlow(
        kind=bot.KIND_LOST,
        step=bot.Step.PREVIEW,
        user_id=2,
        username="@bob",
        description="Someone else's item",
        found_place="Library",
        found_detail="Near the entrance",
        handoff="",
        handoff_detail="",
        contact_type=bot.CONTACT_BOT,
    )
    bot.save_report(
        other,
        SimpleNamespace(id=2, username="bob"),
        "2026-11-20T13:00:00",
        enforce_limits=False,
    )

    reports = fetch_user_reports(alice.id)
    assert len(reports) == 10
    assert reports[0]["description"] == "Item 11"
    assert reports[-1]["description"] == "Item 2"
    assert "Someone else's item" not in format_user_reports(reports)
    assert "contact_value" not in reports[0].keys()


def test_format_user_reports_explains_empty_history():
    assert "haven't submitted any reports" in format_user_reports([])


def test_myreports_rejects_group_chat(alice):
    class Message:
        replies = []

        async def reply_text(self, text):
            self.replies.append(text)

    message = Message()
    update = SimpleNamespace(
        effective_message=message,
        effective_chat=SimpleNamespace(type="group"),
        effective_user=alice,
    )
    context = SimpleNamespace()

    import asyncio
    asyncio.run(myreports_command(update, context))

    assert "private chat" in message.replies[0]


def test_myreports_sends_only_current_users_reports(alice):
    report_id = bot.save_report(
        bot.ReportFlow(
            kind=bot.KIND_LOST,
            step=bot.Step.PREVIEW,
            user_id=alice.id,
            username="@alice",
            description="Blue notebook",
            found_place="Library",
            found_detail="Study room",
            handoff="",
            handoff_detail="",
            contact_type=bot.CONTACT_BOT,
        ),
        alice,
        "2026-11-20T12:00:00",
        enforce_limits=False,
    )

    class Message:
        replies = []

        async def reply_text(self, text, **kwargs):
            self.replies.append(text)

    message = Message()
    update = SimpleNamespace(
        effective_message=message,
        effective_chat=SimpleNamespace(type="private"),
        effective_user=alice,
    )

    import asyncio
    asyncio.run(myreports_command(update, SimpleNamespace()))

    assert f"#{report_id} · LOST · Blue notebook" in message.replies[0]
    assert "Waiting for moderator review" in message.replies[0]
    assert "contact" not in message.replies[0].lower()
