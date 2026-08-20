"""Config flow for Turkish Süper Lig."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.config_entries import ConfigFlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import TurkishSuperLigApi, TurkishSuperLigApiError
from .const import (
    API_BASE_URL,
    CONF_TEAM_ID,
    CONF_TEAM_NAME,
    DOMAIN,
    TEAMS_URL,
)


class TurkishSuperLigConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        api = TurkishSuperLigApi(async_get_clientsession(self.hass), API_BASE_URL)

        try:
            teams = await api.get_teams(TEAMS_URL)
        except TurkishSuperLigApiError:
            return self.async_abort(reason="cannot_connect")

        options = {
            str(team["id"]): str(team["name"])
            for team in teams
            if team.get("id") and team.get("name")
        }

        if user_input is not None:
            team_id = user_input[CONF_TEAM_ID]
            team_name = options[team_id]

            await self.async_set_unique_id(f"tsl_{team_id}")
            self._abort_if_unique_id_configured()

            return self.async_create_entry(
                title=team_name,
                data={
                    CONF_TEAM_ID: team_id,
                    CONF_TEAM_NAME: team_name,
                },
            )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({
                vol.Required(CONF_TEAM_ID): vol.In(options),
            }),
            errors={},
        )
