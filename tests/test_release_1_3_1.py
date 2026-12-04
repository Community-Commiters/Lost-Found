"""Regression tests for the bugs fixed in 1.3.1."""

import re
from pathlib import Path

import bot
import run_bot

from tests.conftest import MOD_ID

Step = bot.Step
ROOT = Path(__file__).resolve().parents[1]


def loc(name):
    return f"location:{bot.FOUND_LOCATIONS.index(name)}"


# --- NFR-02 / FR-05: no personal contact details in channel posts -------------


async def _found_report_with(h, user, contact_steps):
    await h.command(user, bot.start_found)
    await h.press(user, bot.CB_SKIP_PHOTO)
    await h.text(user, "Black wallet")
    await h.press(user, loc("Library"))
    await h.text(user, "2nd floor")
    await h.press(user, f"handoff:{bot.HANDOFF_OPTIONS.index(bot.HANDOFF_TOOK_IT)}")
    for kind, value in contact_steps:
        if kind == "press":
            await h.press(user, value)
        else:
            await h.text(user, value)
    return h.bot.texts_to(user.id)[-1]


async def test_found_preview_and_post_never_show_telegram_username(h, alice):
    preview = await _found_report_with(h, alice, [("press", "contact:telegram")])
    assert "@alice" not in preview.split("———")[0]
    await h.press(alice, bot.CB_PUBLISH)
    announcement = bot.build_announcement(bot.fetch_report(1))
    assert "@alice" not in announcement
    assert "📞 Contact: through the bot" in announcement


async def test_lost_post_never_shows_phone_number(h, alice):
    await h.command(alice, bot.start_lost)
    await h.text(alice, "Blue umbrella")
    await h.press(alice, loc("UCA"))
    await h.text(alice, "UCA 204")
    await h.press(alice, bot.CB_SKIP_PHOTO)
    await h.press(alice, "contact:phone")
    await h.text(alice, "+998 90 123 45 67")
    await h.press(alice, bot.CB_PUBLISH)
    announcement = bot.build_announcement(bot.fetch_report(1))
    assert "+998" not in announcement
    assert "I found this item" in announcement


async def test_contact_is_still_shared_after_the_poster_approves(h, alice):
    await _found_report_with(h, alice, [("press", "contact:phone"), ("text", "+998 90 555 00 11")])
    await h.press(alice, bot.CB_PUBLISH)
    report = bot.fetch_report(1)
    assert report["contact_value"] == "+998 90 555 00 11"
    assert bot.build_contact_label(report) == "Phone: +998 90 555 00 11"


async def test_phone_prompt_no_longer_says_number_is_published(h, alice):
    await _found_report_with(h, alice, [])
    q = await h.press(alice, "contact:phone")
    assert "publishing in the announcement" not in q.message.last
    assert "approve" in q.message.last


# --- stale buttons from earlier questions --------------------------------------


async def test_old_location_button_is_ignored_at_a_later_step(h, alice):
    await _found_report_with(h, alice, [])
    await h.press(alice, "contact:phone")
    assert h.flow(alice).step is Step.PHONE
    q = await h.press(alice, loc("UCA"))
    flow = h.flow(alice)
    assert flow.step is Step.PHONE and flow.found_place == "Library"
    assert "no longer active" in q.message.last
    await h.text(alice, "+998 90 123 45 67")
    assert h.flow(alice).contact_value == "+998 90 123 45 67"


async def test_old_handoff_button_is_ignored_in_a_lost_report(h, alice):
    await h.command(alice, bot.start_lost)
    q = await h.press(alice, "handoff:0")
    assert h.flow(alice).step is Step.DESCRIPTION and h.flow(alice).handoff == ""
    assert "no longer active" in q.message.last


async def test_contact_button_still_works_after_choosing_phone(h, alice):
    await _found_report_with(h, alice, [])
    await h.press(alice, "contact:phone")
    await h.press(alice, "contact:bot")  # changed their mind
    assert h.flow(alice).step is Step.PREVIEW


async def test_location_can_be_changed_before_typing_the_detail(h, alice):
    await h.command(alice, bot.start_found)
    await h.press(alice, bot.CB_SKIP_PHOTO)
    await h.text(alice, "Keys")
    await h.press(alice, loc("Library"))
    await h.press(alice, loc("UCA"))  # picked the wrong place first
    assert h.flow(alice).found_place == "UCA" and h.flow(alice).step is Step.LOCATION_DETAIL


# --- one version, one set of commands ------------------------------------------


def test_version_matches_latest_changelog_entry():
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    released = re.findall(r"^## \[(\d+\.\d+\.\d+)\]", changelog, re.M)
    assert released[0] == bot.__version__


def test_run_bot_uses_bot_main():
    assert run_bot.main is bot.main


def test_changelog_links_use_existing_tag_names():
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "/v1." not in changelog and "...v1" not in changelog


async def test_help_lists_search(h, alice):
    msg = await h.command(alice, bot.help_command)
    for command in ("/start", "/found", "/lost", "/search", "/myreports", "/cancel", "/help"):
        assert command in msg.last
