"""Sensors for Blink Charging."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    EntityCategory,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfPower,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from blinkcharging_be_eva_portal import ChargePoint, Connector

from .const import DOMAIN
from .coordinator import BlinkChargingCoordinator
from .entity import BlinkChargingEntity

CONNECTOR_STATES = ["AVAILABLE", "OCCUPIED", "RESERVED", "UNAVAILABLE", "FAULTED"]
SESSION_STATES = ["PARKING", "CHARGING", "FINISHED", "SUSPENDED"]


@dataclass(frozen=True, kw_only=True)
class BlinkSensorDescription(SensorEntityDescription):
    """Describes a Blink sensor."""

    value_fn: Callable[[ChargePoint, Connector], Any]


def _wh_to_kwh(wh: int | None) -> float | None:
    return None if wh is None else round(wh / 1000, 3)


def _connector_state(cp: ChargePoint, c: Connector) -> str | None:
    if cp.online_state == "OFFLINE":
        return "UNAVAILABLE"
    return c.state if c.state in CONNECTOR_STATES else None


def _session_state(_cp: ChargePoint, c: Connector) -> str | None:
    s = c.session_state
    return s if s in SESSION_STATES else None


def _session_energy_wh(_cp: ChargePoint, c: Connector) -> int | None:
    ses = c.active_session
    return ses.consumption_wh if ses is not None else None


def _live_power_w(_cp: ChargePoint, c: Connector) -> int | None:
    ses = c.active_session
    if ses is None:
        return 0
    return ses.current_speed_w or 0


def _session_started(_cp: ChargePoint, c: Connector) -> datetime | None:
    ses = c.active_session
    return ses.session_start if ses is not None else None


SENSORS: tuple[BlinkSensorDescription, ...] = (
    BlinkSensorDescription(
        key="connector_state",
        translation_key="connector_state",
        device_class=SensorDeviceClass.ENUM,
        options=CONNECTOR_STATES,
        value_fn=_connector_state,
    ),
    BlinkSensorDescription(
        key="session_state",
        translation_key="session_state",
        device_class=SensorDeviceClass.ENUM,
        options=SESSION_STATES,
        value_fn=_session_state,
    ),
    BlinkSensorDescription(
        key="total_energy",
        translation_key="total_energy",
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        suggested_display_precision=2,
        value_fn=lambda _cp, c: _wh_to_kwh(c.last_meter_value_wh),
    ),
    BlinkSensorDescription(
        key="current_power",
        translation_key="current_power",
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfPower.WATT,
        value_fn=_live_power_w,
    ),
    BlinkSensorDescription(
        key="session_energy",
        translation_key="session_energy",
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL,
        native_unit_of_measurement=UnitOfEnergy.WATT_HOUR,
        value_fn=_session_energy_wh,
    ),
    BlinkSensorDescription(
        key="session_started",
        translation_key="session_started",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=_session_started,
    ),
    BlinkSensorDescription(
        key="connector_current_limit",
        translation_key="connector_current_limit",
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda _cp, c: c.current_a,
    ),
    BlinkSensorDescription(
        key="connector_voltage",
        translation_key="connector_voltage",
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda _cp, c: c.voltage_v,
    ),
    BlinkSensorDescription(
        key="online_state_datetime",
        translation_key="online_state_datetime",
        device_class=SensorDeviceClass.TIMESTAMP,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda cp, _c: cp.online_state_datetime,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: BlinkChargingCoordinator = hass.data[DOMAIN][entry.entry_id]
    entities: list[BlinkSensor] = []
    for cp in coordinator.data.charge_points.values():
        for conn in cp.connectors:
            for desc in SENSORS:
                entities.append(BlinkSensor(coordinator, cp.id, conn.id, desc))
    async_add_entities(entities)


class BlinkSensor(BlinkChargingEntity, SensorEntity):
    """Sensor for one connector."""

    entity_description: BlinkSensorDescription

    def __init__(
        self,
        coordinator: BlinkChargingCoordinator,
        charge_point_id: int,
        connector_id: int,
        description: BlinkSensorDescription,
    ) -> None:
        super().__init__(coordinator, charge_point_id, connector_id, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        cp = self._charger
        conn = self._connector
        if cp is None or conn is None:
            return None
        return self.entity_description.value_fn(cp, conn)
