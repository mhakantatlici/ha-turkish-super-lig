"""Coordinator for Turkish Süper Lig."""

from __future__ import annotations

from datetime import datetime, timezone
import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import TurkishSuperLigApi, TurkishSuperLigApiError
from .const import SCHEDULE_URL, UPDATE_INTERVAL
from .helpers import parse_datetime

_LOGGER = logging.getLogger(__name__)


class TurkishSuperLigCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Fetch static schedule + live result data."""

    def __init__(self, hass: HomeAssistant, api: TurkishSuperLigApi, team_id: str, team_name: str):
        super().__init__(
            hass,
            _LOGGER,
            name=f"Turkish Süper Lig - {team_name}",
            update_interval=UPDATE_INTERVAL,
            always_update=False,
        )
        self.api = api
        self.team_id = team_id
        self.team_name = team_name

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            schedule = await self.api.get_static_schedule(SCHEDULE_URL)
            next_event = await self.api.get_next_event(self.team_id)
            last_event = await self.api.get_last_event(self.team_id)
        except TurkishSuperLigApiError as err:
            raise UpdateFailed(f"Unable to update Turkish Süper Lig data: {err}") from err

        team_matches = [
            match for match in schedule
            if match.get("home") == self.team_name or match.get("away") == self.team_name
        ]

        team_matches.sort(
            key=lambda match: parse_datetime(match.get("date"))
            or datetime.max.replace(tzinfo=timezone.utc)
        )

        now = datetime.now(timezone.utc)
        future = [
            match for match in team_matches
            if parse_datetime(match.get("date"))
            and parse_datetime(match.get("date")) >= now
        ]

        return {
            "schedule": team_matches,
            "next_static_match": future[0] if future else None,
            "next_event": next_event,
            "last_event": last_event,
            "updated_at": now.isoformat(),
        }
