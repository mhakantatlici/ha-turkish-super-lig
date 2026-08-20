"""API helpers for Turkish Süper Lig."""

from __future__ import annotations

from typing import Any

from aiohttp import ClientError, ClientSession


class TurkishSuperLigApiError(Exception):
    """Base API error."""


class TurkishSuperLigApi:
    """Async client for static GitHub data + TheSportsDB."""

    def __init__(self, session: ClientSession, api_base_url: str) -> None:
        self._session = session
        self._api_base_url = api_base_url.rstrip("/")

    async def _get_json(self, url: str, params: dict[str, Any] | None = None) -> Any:
        try:
            async with self._session.get(
                url,
                params=params,
                headers={
                    "Accept": "application/json",
                    "User-Agent": "HomeAssistant-TurkishSuperLig/0.1.0",
                },
                timeout=20,
            ) as response:
                response.raise_for_status()
                return await response.json()
        except (ClientError, TimeoutError, ValueError) as err:
            raise TurkishSuperLigApiError(str(err)) from err

    async def get_static_schedule(self, url: str) -> list[dict[str, Any]]:
        payload = await self._get_json(url)
        if not isinstance(payload, list):
            raise TurkishSuperLigApiError("Unexpected schedule format")
        return payload

    async def get_teams(self, url: str) -> list[dict[str, Any]]:
        payload = await self._get_json(url)
        if not isinstance(payload, list):
            raise TurkishSuperLigApiError("Unexpected teams format")
        return payload

    async def get_next_event(self, team_id: str) -> dict[str, Any] | None:
        payload = await self._get_json(
            f"{self._api_base_url}/eventsnext.php",
            {"id": team_id},
        )
        events = (payload or {}).get("events") or []
        return events[0] if events else None

    async def get_last_event(self, team_id: str) -> dict[str, Any] | None:
        payload = await self._get_json(
            f"{self._api_base_url}/eventslast.php",
            {"id": team_id},
        )
        results = (payload or {}).get("results") or []
        return results[0] if results else None
