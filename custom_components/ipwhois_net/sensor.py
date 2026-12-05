"""Sensors: public IP, provider, ASN, country and city."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import IPWhoisConfigEntry
from .const import DOMAIN
from .coordinator import IPWhoisCoordinator


@dataclass(frozen=True, kw_only=True)
class IPWhoisSensorDescription(SensorEntityDescription):
    value: Callable[[dict[str, Any]], Any]


SENSORS = (
    IPWhoisSensorDescription(key="ip", translation_key="ip", icon="mdi:ip-network", value=lambda d: d.get("ip")),
    IPWhoisSensorDescription(key="isp", translation_key="isp", icon="mdi:router-network", value=lambda d: d.get("isp")),
    IPWhoisSensorDescription(
        key="asn", translation_key="asn", icon="mdi:numeric",
        value=lambda d: f"AS{d['asn']}" if d.get("asn") else None,
    ),
    IPWhoisSensorDescription(key="country", translation_key="country", icon="mdi:earth", value=lambda d: d.get("country")),
    IPWhoisSensorDescription(key="city", translation_key="city", icon="mdi:city", value=lambda d: d.get("city")),
    IPWhoisSensorDescription(
        key="type", translation_key="type", icon="mdi:lan", entity_registry_enabled_default=False,
        value=lambda d: d.get("type"),
    ),
)


def device_info() -> DeviceInfo:
    return DeviceInfo(
        identifiers={(DOMAIN, "connection")},
        name="Internet connection",
        manufacturer="IPWHOIS.net",
        entry_type=DeviceEntryType.SERVICE,
        configuration_url="https://ipwhois.net/what-is-my-ip-address",
    )


async def async_setup_entry(hass: HomeAssistant, entry: IPWhoisConfigEntry, add: AddEntitiesCallback) -> None:
    add(IPWhoisSensor(entry.runtime_data, d) for d in SENSORS)


class IPWhoisSensor(CoordinatorEntity[IPWhoisCoordinator], SensorEntity):
    _attr_has_entity_name = True
    _attr_attribution = "Data from IPWHOIS.net"

    def __init__(self, coordinator: IPWhoisCoordinator, description: IPWhoisSensorDescription) -> None:
        super().__init__(coordinator)
        self.entity_description: IPWhoisSensorDescription = description
        self._attr_unique_id = f"{DOMAIN}_{description.key}"
        self._attr_device_info = device_info()

    @property
    def native_value(self) -> Any:
        return self.entity_description.value(self.coordinator.data or {})

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if self.entity_description.key != "ip":
            return None
        d = self.coordinator.data or {}
        return {
            "version": d.get("version"),
            "region": d.get("region"),
            "country_code": d.get("country_code"),
            "organization": d.get("organization"),
            "report_url": d.get("report_url"),
        }
