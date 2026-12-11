"""Location search behavior and result privacy."""

import re
from types import SimpleNamespace
from unittest.mock import AsyncMock

import location_search


def test_location_keyboard_offers_common_locations_then_other_places():
    markup = location_search.location_keyboard()
    labels = [button.text for row in markup.inline_keyboard for button in row]
    assert labels == list(location_search.SEARCHABLE_LOCATIONS) + ["Other places"]
    assert "other:" not in labels
    assert markup.inline_keyboard[0][0].callback_data == "search_location:0"
    assert markup.inline_keyboard[-1][0].callback_data == "search_location:other"


def test_callback_pattern_accepts_index_and_other_only():
    pattern, _ = location_search.callback_route()
    assert re.match(pattern, "search_location:3")
    assert re.match(pattern, "search_location:other")
    assert not re.match(pattern, "search_location:abc")


def _callback_update(choice):
    message = SimpleNamespace(reply_text=AsyncMock())
    query = SimpleNamespace(answer=AsyncMock(), message=message)
    update = SimpleNamespace(callback_query=query)
    pattern, _ = location_search.callback_route()
    context = SimpleNamespace(match=re.match(pattern, f"search_location:{choice}"))
    return update, context, message


async def test_other_places_button_lists_manually_typed_locations():
    import bot

    from tests.conftest import make_flow, save

    report_id = save(
        flow=make_flow(
            found_place=bot.OTHER_LOCATION,
            found_detail="Sports hall bench",
            contact_value="@hidden",
        ),
        status=bot.REPORT_POSTED,
    )
    pending_id = save(
        flow=make_flow(found_place=bot.OTHER_LOCATION, found_detail="Gym"),
        status=bot.REPORT_PENDING_REVIEW,
    )

    update, context, message = _callback_update("other")
    await location_search.on_location_chosen(update, context)

    text = message.reply_text.await_args.args[0]
    assert text.startswith("Published reports at Other places:")
    assert f"#{report_id} · FOUND" in text
    assert "Sports hall bench" in text
    assert f"#{pending_id}" not in text
    assert "@hidden" not in text


async def test_out_of_range_location_index_is_rejected():
    update, context, message = _callback_update("99")
    await location_search.on_location_chosen(update, context)
    message.reply_text.assert_awaited_once_with("Invalid location selection.")


def test_search_results_include_both_report_kinds_and_hide_contact():
    import bot

    from tests.conftest import make_flow, make_user, save

    found_id = save(
        flow=make_flow(found_place="Library", found_detail="2nd floor", contact_value="@private"),
        status=bot.REPORT_POSTED,
    )
    lost_id = save(
        flow=make_flow(
            kind=bot.KIND_LOST,
            found_place="Library",
            found_detail="near desk",
            contact_value="+998901234567",
        ),
        status=bot.REPORT_POSTED,
    )

    reports = location_search.fetch_posted_reports("Library")
    result = location_search.format_search_results("Library", reports)

    assert f"#{lost_id} · LOST" in result
    assert f"#{found_id} · FOUND" in result
    assert "2nd floor" in result
    assert "near desk" in result
    assert "@private" not in result
    assert "+998901234567" not in result


def test_search_reports_no_matches_for_location():
    assert location_search.format_search_results("UCA", []) == (
        "No published reports found at UCA."
    )
