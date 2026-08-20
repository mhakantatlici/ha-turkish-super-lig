"""Binary sensors."""

from datetime import timedelta

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .entity import TurkishSuperLigEntity
from .helpers import local_datetime


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([PlaysTomorrowSensor(coordinator)])


class PlaysTomorrowSensor(TurkishSuperLigEntity, BinarySensorEntity):
    _attr_name = "Plays Tomorrow"
    _attr_icon = "mdi:calendar-alert"

    def __init__(self, coordinator):
        TurkishSuperLigEntity.__init__(self, coordinator, "plays_tomorrow")

    @property
    def is_on(self):
        match = self.coordinator.data.get("next_static_match")
        if not match:
            return False

        kickoff = local_datetime(match.get("date"))
        if not kickoff:
            return False

        return kickoff.date() == (dt_util.now() + timedelta(days=1)).date()
