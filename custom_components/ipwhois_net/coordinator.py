"""Fetches the public IP of the Home Assistant host and its blacklist status."""

from __future__ import annotations

import asyncio
import logging
from datetime import timedelta
from typing import Any

import aiohttp

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CONF_API_KEY, CONF_SCAN_MINUTES, DEFAULT_SCAN_MINUTES, DOMAIN, ENDPOINT, VERSION

_LOGGER = logging.getLogger(__name__)


class IPWhoisError(Exception):
    """The lookup failed."""


async def fetch(session: aiohttp.ClientSession, api_key: str, params: dict[str, str] | None = None,
                host: str | None = None) -> dict[str, Any]:
    """One request to the IPWHOIS.net lookup endpoint."""
    headers = {"User-Agent": f"IPWHOIS.net Home Assistant integration/{VERSION}", "Accept": "application/json"}
    if api_key:
        headers["X-API-Key"] = api_key
    if host:
        headers["X-Lookup-Host"] = host
    try:
        async with asyncio.timeout(15):
            async with session.get(ENDPOINT, params=params, headers=headers) as res:
                body = await res.json(content_type=None)
                status = res.status
    except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as err:
        raise IPWhoisError("Could not reach ipwhois.net") from err
    if status == 429:
        raise IPWhoisError("Daily lookup limit reached; add a free API key from ipwhois.net/account/api")
    if status != 200 or not isinstance(body, dict) or not body.get("success"):
        msg = (body.get("error") or {}).get("message") if isinstance(body, dict) else None
        raise IPWhoisError(msg or f"ipwhois.net answered with HTTP {status}")
    return body


class IPWhoisCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Keeps the public IP, its network and its blacklist status up to date."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        minutes = int(entry.options.get(CONF_SCAN_MINUTES, DEFAULT_SCAN_MINUTES))
        super().__init__(hass, _LOGGER, name=DOMAIN, update_interval=timedelta(minutes=minutes), config_entry=entry)
        self._api_key = (entry.options.get(CONF_API_KEY) or entry.data.get(CONF_API_KEY) or "").strip()
        self._session = async_get_clientsession(hass)

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            me = (await fetch(self._session, self._api_key, params={"self": "1"})).get("self") or {}
            ip = me.get("ip")
            if not ip:
                raise UpdateFailed("ipwhois.net did not return a public IP")
            listed = None
            host = (await fetch(self._session, self._api_key, host=ip)).get("host") or {}
            blacklist = host.get("blacklist")
            if isinstance(blacklist, dict) and isinstance(blacklist.get("listed"), bool):
                listed = blacklist["listed"]
        except IPWhoisError as err:
            raise UpdateFailed(str(err)) from err
        return {**me, "blacklisted": listed}
