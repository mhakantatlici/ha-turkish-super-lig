"""Formatting helpers."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from homeassistant.util import dt as dt_util


def parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc)
    except (TypeError, ValueError):
        return None


def local_datetime(value: str | None) -> datetime | None:
    parsed = parse_datetime(value)
    return dt_util.as_local(parsed) if parsed else None


def event_datetime(item: dict[str, Any] | None) -> datetime | None:
    if not item:
        return None
    timestamp = item.get("strTimestamp")
    if timestamp:
        return parse_datetime(timestamp)

    date = item.get("dateEvent")
    time = item.get("strTime") or "00:00:00"
    if not date:
        return None
    return parse_datetime(f"{date}T{time}+00:00")


def score_value(value: Any) -> str | None:
    if value is None or value == "":
        return None
    return str(value)


def score_text(item: dict[str, Any] | None) -> str:
    if not item:
        return "No result"
    home = str(item.get("strHomeTeam") or "Home")
    away = str(item.get("strAwayTeam") or "Away")
    hs = score_value(item.get("intHomeScore"))
    aws = score_value(item.get("intAwayScore"))
    if hs is None or aws is None:
        return f"{home} vs {away}"
    return f"{home} {hs}–{aws} {away}"


def static_match_opponent(match: dict[str, Any], team_name: str) -> str:
    return match["away"] if match["home"] == team_name else match["home"]


def static_home_away(match: dict[str, Any], team_name: str) -> str:
    return "Home" if match["home"] == team_name else "Away"
