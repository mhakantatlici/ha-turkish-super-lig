"""Turkish Süper Lig integration."""

from homeassistant.const import Platform
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import TurkishSuperLigApi
from .const import API_BASE_URL, CONF_TEAM_ID, CONF_TEAM_NAME, DOMAIN
from .coordinator import TurkishSuperLigCoordinator

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.CALENDAR]


async def async_setup_entry(hass, entry):
    api = TurkishSuperLigApi(async_get_clientsession(hass), API_BASE_URL)
    coordinator = TurkishSuperLigCoordinator(
        hass,
        api,
        entry.data[CONF_TEAM_ID],
        entry.data[CONF_TEAM_NAME],
    )
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unloaded
