"""Setup and options for IPWHOIS.net."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import CONF_API_KEY, CONF_SCAN_MINUTES, DEFAULT_SCAN_MINUTES, DOMAIN, MIN_SCAN_MINUTES
from .coordinator import IPWhoisError, fetch


class IPWhoisConfigFlow(ConfigFlow, domain=DOMAIN):
    """One entry per Home Assistant: it describes this host's own connection."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        errors: dict[str, str] = {}
        if user_input is not None:
            key = (user_input.get(CONF_API_KEY) or "").strip()
            try:
                await fetch(async_get_clientsession(self.hass), key, params={"self": "1"})
            except IPWhoisError:
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(title="IPWHOIS.net", data={CONF_API_KEY: key})
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Optional(CONF_API_KEY, default=""): str}),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return IPWhoisOptionsFlow()


class IPWhoisOptionsFlow(OptionsFlow):
    """API key and how often to check."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        current_key = self.config_entry.options.get(CONF_API_KEY, self.config_entry.data.get(CONF_API_KEY, ""))
        current_minutes = self.config_entry.options.get(CONF_SCAN_MINUTES, DEFAULT_SCAN_MINUTES)
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_API_KEY, default=current_key): str,
                    vol.Optional(CONF_SCAN_MINUTES, default=current_minutes): vol.All(
                        vol.Coerce(int), vol.Range(min=MIN_SCAN_MINUTES, max=1440)
                    ),
                }
            ),
        )
