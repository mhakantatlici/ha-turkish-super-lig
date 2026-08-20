"""Constants for Turkish Süper Lig."""

from datetime import timedelta

DOMAIN = "turkish_super_lig"
API_BASE_URL = "https://www.thesportsdb.com/api/v1/json/123"
SCHEDULE_URL = (
    "https://raw.githubusercontent.com/mhakantatlici/"
    "ha-turkish-super-lig/main/data/2026-27.json"
)
TEAMS_URL = (
    "https://raw.githubusercontent.com/mhakantatlici/"
    "ha-turkish-super-lig/main/data/teams.json"
)
UPDATE_INTERVAL = timedelta(minutes=10)

CONF_TEAM_ID = "team_id"
CONF_TEAM_NAME = "team_name"
