"""Local DJ enquiry triage with explicit time zones and review-only replies."""

import re
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


@dataclass(frozen=True)
class SetTime:
    start: datetime
    end: datetime
    venue: str


def clock(day, hour, zone):
    d = datetime.fromisoformat(f"{day.isoformat()}T{hour}")
    local = d.replace(tzinfo=zone)
    utc = local.astimezone(UTC)
    if utc.astimezone(zone).replace(tzinfo=None) != d:
        raise ValueError("Time skipped by a clock change")
    if local.replace(fold=1).utcoffset() != local.utcoffset():
        raise ValueError("Ambiguous clock change. Confirm the UTC offset")
    return utc


def parse(body):
    fields = {}
    for k in ["Date", "Set", "Zone", "Venue", "Fee"]:
        found = re.findall(
            rf"^{k}:[ \t]*(.+)$", body, flags=re.MULTILINE | re.IGNORECASE
        )
        if len(found) > 1:
            raise ValueError(f"Multiple values for {k}")
        if found and found[0].strip():
            fields[k] = found[0].strip()
    if missing := ({"Date", "Set", "Zone", "Venue"} - fields.keys()):
        raise ValueError("Please confirm " + ", ".join(sorted(missing)))
    match = re.fullmatch(r"(\d\d:\d\d)\s*[-–]\s*(\d\d:\d\d)", fields["Set"])
    if not match or match[1] == match[2]:
        raise ValueError("Please confirm set times using HH:MM–HH:MM")
    try:
        day = date.fromisoformat(fields["Date"])
        zone = ZoneInfo(fields["Zone"])
    except (ValueError, ZoneInfoNotFoundError) as e:
        raise ValueError("Confirm an ISO date and IANA time zone") from e
    start = clock(day, match[1], zone)
    end = clock(day + timedelta(days=int(match[2] < match[1])), match[2], zone)
    if not timedelta(0) < end - start <= timedelta(hours=12):
        raise ValueError("Please confirm the duration")
    return SetTime(start, end, fields["Venue"]), fields


def look_up(body, calendar, travel_minutes=60):
    try:
        candidate, fields = parse(body)
    except (ValueError, OverflowError) as e:
        return {
            "status": "Needs details",
            "reason": str(e),
            "draft": "Thanks for reaching out. Could you confirm the date, set times, venue, time zone and fee?",
        }
    if travel_minutes < 0:
        raise ValueError("Travel time must be nonnegative")
    gap = timedelta(minutes=travel_minutes)
    clashes = [
        s.venue
        for s in calendar
        if candidate.start < s.end + gap and candidate.end > s.start - gap
    ]
    if clashes:
        return {
            "status": "Conflict",
            "reason": "Check travel or overlap with " + ", ".join(clashes),
            "draft": "Thanks for the invitation. I have a timing conflict. Is there flexibility on the set time?",
        }
    request = (
        "Could you confirm the proposed fee?"
        if "Fee" not in fields
        else "Could you share the technical details and payment terms?"
    )
    return {
        "status": "Open for review",
        "reason": f"No conflicts with the supplied calendar. {candidate.start:%d %b %H:%M} to {candidate.end:%d %b %H:%M} UTC.",
        "draft": f"Thanks for inviting me to {fields['Venue']} on {fields['Date']}. {request} I’ll confirm after reviewing the details.",
    }


def pending(thread):
    return bool(thread) and thread[-1]["direction"] == "in"
