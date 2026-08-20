"""Base entities."""

from homeassistant.helpers.update_coordinator import CoordinatorEntity


class TurkishSuperLigEntity(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, suffix: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"tsl_{coordinator.team_id}_{suffix}"
        self._attr_device_info = {
            "identifiers": {("turkish_super_lig", coordinator.team_id)},
            "name": f"Turkish Süper Lig - {coordinator.team_name}",
            "manufacturer": "TheSportsDB + GitHub",
            "model": "Turkish Süper Lig",
        }
