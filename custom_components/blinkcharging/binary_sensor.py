"""Binary sensors for Blink Charging."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from blinkcharging_be_eva_portal import ChargePoint, Connector

from .const import DOMAIN
from .coordinator import BlinkChargingCoordinator
from .entity import BlinkChargingEntity


@dataclass(frozen=True, kw_only=True)
class BlinkBinarySensorDescription(BinarySensorEntityDescription):
    """Describes a Blink binary sensor."""

    is_on_fn: Callable[[ChargePoint, Connector], bool | None]


BINARY_SENSORS: tuple[BlinkBinarySensorDescription, ...] = (
    BlinkBinarySensorDescription(
        key="online",
        translation_key="online",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        entity_category=EntityCategory.DIAGNOSTIC,
        is_on_fn=lambda cp, _c: cp.is_online,
    ),
    BlinkBinarySensorDescription(
        key="plugged",
        translation_key="plugged",
        device_class=BinarySensorDeviceClass.PLUG,
        is_on_fn=lambda _cp, c: c.is_plugged,
    ),
    BlinkBinarySensorDescription(
        key="charging",
        translation_key="charging",
        device_class=BinarySensorDeviceClass.BATTERY_CHARGING,
        is_on_fn=lambda _cp, c: c.is_charging,
    ),
    BlinkBinarySensorDescription(
        key="problem",
        translation_key="problem",
        device_class=BinarySensorDeviceClass.PROBLEM,
        entity_category=EntityCategory.DIAGNOSTIC,
        is_on_fn=lambda cp, _c: bool(cp.current_error),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: BlinkChargingCoordinator = hass.data[DOMAIN][entry.entry_id]
    entities: list[BlinkBinarySensor] = []
    for cp in coordinator.data.charge_points.values():
        for conn in cp.connectors:
            for desc in BINARY_SENSORS:
                entities.append(BlinkBinarySensor(coordinator, cp.id, conn.id, desc))
    async_add_entities(entities)


class BlinkBinarySensor(BlinkChargingEntity, BinarySensorEntity):
    """Binary sensor for one connector."""

    entity_description: BlinkBinarySensorDescription

    def __init__(
        self,
        coordinator: BlinkChargingCoordinator,
        charge_point_id: int,
        connector_id: int,
        description: BlinkBinarySensorDescription,
    ) -> None:
        super().__init__(coordinator, charge_point_id, connector_id, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool | None:
        cp = self._charger
        conn = self._connector
        if cp is None or conn is None:
            return None
        return self.entity_description.is_on_fn(cp, conn)
