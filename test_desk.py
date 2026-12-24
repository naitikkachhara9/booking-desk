import pytest

from desk import look_up, parse, pending


def message(day="2027-07-01", slot="22:00-01:00", zone="Europe/Berlin"):
    return f"Date: {day}\nVenue: Example\nZone: {zone}\nSet: {slot}"


def test_midnight():
    event, _ = parse(message())
    assert (event.end - event.start).total_seconds() == 10800


def test_travel():
    calendar = [parse(message())[0]]
    request = message("2027-07-02", "01:30-02:30")
    assert look_up(request, calendar, 60)["status"] == "Conflict"
    assert look_up(request, calendar, 30)["status"] == "Open for review"


def test_timezones():
    assert (
        look_up(message(slot="20:15-21:15", zone="UTC"), [parse(message())[0]])[
            "status"
        ]
        == "Conflict"
    )


@pytest.mark.parametrize("day", ["2027-03-28", "2027-10-31"])
def test_clock_changes(day):
    assert look_up(message(day, "02:00-04:00"), [])["status"] == "Needs details"


def test_ambiguous():
    assert look_up(message() + "\nDate: 2027-08-02", [])["status"] == "Needs details"
    assert look_up("Are you free?", [])["status"] == "Needs details"


def test_inbox():
    assert not pending([])
    assert pending([{"direction": "in"}])
    assert not pending([{"direction": "in"}, {"direction": "out"}])


def test_blank_venue_is_not_a_booking():
    body = message().replace("Venue: Example", "Venue:   ")
    assert look_up(body, [])["status"] == "Needs details"


def test_negative_travel_buffer():
    with pytest.raises(ValueError):
        look_up(message(), [], -1)
