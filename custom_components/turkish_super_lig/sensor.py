"""Sensors."""

from homeassistant.components.sensor import SensorEntity

from .const import DOMAIN
from .entity import TurkishSuperLigEntity
from .helpers import score_text, static_home_away, static_match_opponent


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        NextMatchSensor(coordinator),
        LastMatchSensor(coordinator),
        MatchStatusSensor(coordinator),
    ])


class NextMatchSensor(TurkishSuperLigEntity, SensorEntity):
    _attr_name = "Next Match"
    _attr_icon = "mdi:soccer"

    def __init__(self, coordinator):
        TurkishSuperLigEntity.__init__(self, coordinator, "next_match")

    @property
    def native_value(self):
        match = self.coordinator.data.get("next_static_match")
        if not match:
            return "No scheduled match"
        return static_match_opponent(match, self.coordinator.team_name)

    @property
    def extra_state_attributes(self):
        match = self.coordinator.data.get("next_static_match")
        if not match:
            return {}
        return {
            "date": match.get("date"),
            "home": match.get("home"),
            "away": match.get("away"),
            "round": match.get("round"),
            "competition": match.get("competition"),
            "home_away": static_home_away(match, self.coordinator.team_name),
            "event_id": match.get("event_id"),
        }


class LastMatchSensor(TurkishSuperLigEntity, SensorEntity):
    _attr_name = "Last Match"
    _attr_icon = "mdi:scoreboard"

    def __init__(self, coordinator):
        TurkishSuperLigEntity.__init__(self, coordinator, "last_match")

    @property
    def native_value(self):
        return score_text(self.coordinator.data.get("last_event"))

    @property
    def extra_state_attributes(self):
        event = self.coordinator.data.get("last_event") or {}
        return {
            "event_id": event.get("idEvent"),
            "home": event.get("strHomeTeam"),
            "away": event.get("strAwayTeam"),
            "home_score": event.get("intHomeScore"),
            "away_score": event.get("intAwayScore"),
            "status": event.get("strStatus"),
            "competition": event.get("strLeague"),
        }


class MatchStatusSensor(TurkishSuperLigEntity, SensorEntity):
    _attr_name = "Match Status"
    _attr_icon = "mdi:soccer-field"

    def __init__(self, coordinator):
        TurkishSuperLigEntity.__init__(self, coordinator, "match_status")

    @property
    def native_value(self):
        event = self.coordinator.data.get("next_event")
        if not event:
            return "Scheduled"
        return str(event.get("strStatus") or "Scheduled")

    @property
    def extra_state_attributes(self):
        event = self.coordinator.data.get("next_event") or {}
        return {
            "event_id": event.get("idEvent"),
            "home": event.get("strHomeTeam"),
            "away": event.get("strAwayTeam"),
            "home_score": event.get("intHomeScore"),
            "away_score": event.get("intAwayScore"),
            "status": event.get("strStatus"),
            "competition": event.get("strLeague"),
        }
