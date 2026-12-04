"""Location search behavior and result privacy."""

from types import SimpleNamespace

import location_search


def test_location_keyboard_offers_common_locations_only():
    markup = location_search.location_keyboard()
    labels = [button.text for row in markup.inline_keyboard for button in row]
    assert labels == list(location_search.SEARCHABLE_LOCATIONS)
    assert "other:" not in labels
    assert markup.inline_keyboard[0][0].callback_data == "search_location:0"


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
    assert "+998901234567" not not in result


def test_search_reports_no_matches_for_location():
    assert location_search.format_search_results("UCA", []) == (
        "No published reports found at UCA."
    )
