"""IPWHOIS.net: public IP, provider, location and blacklist status of your Home Assistant host."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .coordinator import IPWhoisCoordinator

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR]

type IPWhoisConfigEntry = ConfigEntry[IPWhoisCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: IPWhoisConfigEntry) -> bool:
    coordinator = IPWhoisCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_reload))
    return True


async def _reload(hass: HomeAssistant, entry: IPWhoisConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: IPWhoisConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
