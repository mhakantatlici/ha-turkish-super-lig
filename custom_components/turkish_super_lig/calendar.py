"""Calendar entity."""

from datetime import timedelta

from homeassistant.components.calendar import CalendarEntity, CalendarEvent

from .const import DOMAIN
from .entity import TurkishSuperLigEntity
from .helpers import local_datetime


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([SeasonCalendar(coordinator)])


class SeasonCalendar(TurkishSuperLigEntity, CalendarEntity):
    _attr_name = "Season Matches"
    _attr_icon = "mdi:calendar-star"

    def __init__(self, coordinator):
        TurkishSuperLigEntity.__init__(self, coordinator, "season_calendar")

    def _to_event(self, match):
        start = local_datetime(match.get("date"))
        if not start:
            return None

        return CalendarEvent(
            start=start,
            end=start + timedelta(hours=2, minutes=15),
            summary=f"{match.get('home')} vs {match.get('away')}",
            description=str(match.get("competition") or "Turkish Super Lig"),
            location=match.get("venue"),
            uid=str(match.get("event_id") or f"{match.get('round')}-{match.get('home')}-{match.get('away')}"),
        )

    @property
    def event(self):
        match = self.coordinator.data.get("next_static_match")
        return self._to_event(match) if match else None

    async def async_get_events(self, hass, start_date, end_date):
        result = []
        for match in self.coordinator.data.get("schedule", []):
            event = self._to_event(match)
            if event and event.end > start_date and event.start < end_date:
                result.append(event)
        return sorted(result, key=lambda event: event.start)
