"""Binary sensors: blacklist status and VPN of the public IP."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import IPWhoisConfigEntry
from .const import DOMAIN
from .coordinator import IPWhoisCoordinator
from .sensor import device_info


async def async_setup_entry(hass: HomeAssistant, entry: IPWhoisConfigEntry, add: AddEntitiesCallback) -> None:
    add([BlacklistSensor(entry.runtime_data), VpnSensor(entry.runtime_data)])


class BlacklistSensor(CoordinatorEntity[IPWhoisCoordinator], BinarySensorEntity):
    """On when the public IP is on the IPWHOIS.net blacklist."""

    _attr_has_entity_name = True
    _attr_translation_key = "blacklisted"
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_attribution = "Data from IPWHOIS.net"

    def __init__(self, coordinator: IPWhoisCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{DOMAIN}_blacklisted"
        self._attr_device_info = device_info()

    @property
    def is_on(self) -> bool | None:
        return (self.coordinator.data or {}).get("blacklisted")


class VpnSensor(CoordinatorEntity[IPWhoisCoordinator], BinarySensorEntity):
    """On when the public IP belongs to a VPN, proxy or Tor exit."""

    _attr_has_entity_name = True
    _attr_translation_key = "vpn"
    _attr_icon = "mdi:incognito"
    _attr_attribution = "Data from IPWHOIS.net"

    def __init__(self, coordinator: IPWhoisCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{DOMAIN}_vpn"
        self._attr_device_info = device_info()

    @property
    def is_on(self) -> bool | None:
        sec = (self.coordinator.data or {}).get("security")
        if not isinstance(sec, dict):
            return None
        return bool(sec.get("is_vpn") or sec.get("is_proxy") or sec.get("is_tor"))
