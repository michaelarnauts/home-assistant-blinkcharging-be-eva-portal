"""Base entity for Blink Charging."""
from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from blinkcharging_be_eva_portal import ChargePoint, Connector

from .const import DOMAIN, MANUFACTURER
from .coordinator import BlinkChargingCoordinator


class BlinkChargingEntity(CoordinatorEntity[BlinkChargingCoordinator]):
    """Entity tied to one connector on one charge point."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: BlinkChargingCoordinator,
        charge_point_id: int,
        connector_id: int,
        key: str,
    ) -> None:
        super().__init__(coordinator)
        self._charge_point_id = charge_point_id
        self._connector_id = connector_id
        self._attr_unique_id = f"{charge_point_id}_{connector_id}_{key}"
        self._attr_device_info = _build_device_info(coordinator, charge_point_id)

    @property
    def _charger(self) -> ChargePoint | None:
        return self.coordinator.data.charge_points.get(self._charge_point_id)

    @property
    def _connector(self) -> Connector | None:
        cp = self._charger
        if cp is None:
            return None
        for c in cp.connectors:
            if c.id == self._connector_id:
                return c
        return None

    @property
    def available(self) -> bool:
        return super().available and self._charger is not None and self._connector is not None


def _build_device_info(
    coordinator: BlinkChargingCoordinator, charge_point_id: int
) -> DeviceInfo:
    cp = coordinator.data.charge_points.get(charge_point_id)
    summary = coordinator.data.summaries.get(charge_point_id)

    # Prefer the full detail payload; fall back to the summary fields that
    # the /list endpoint provides.
    name = (cp.public_identifier if cp else None) or (summary.chargeboxidentifier if summary else None)
    model = (cp.charger_type if cp else None) or (summary.model if summary else None)
    manufacturer = (cp.vendor if cp else None) or MANUFACTURER
    sw_version = None
    serial = (cp.public_identifier if cp else None) or (summary.chargeboxidentifier if summary else None)
    description = (cp.description if cp else None) or (summary.description if summary else None)

    return DeviceInfo(
        identifiers={(DOMAIN, str(charge_point_id))},
        name=name or f"Blink charger {charge_point_id}",
        manufacturer=manufacturer,
        model=model,
        sw_version=sw_version,
        serial_number=serial,
        suggested_area="Garage",
        configuration_url="https://eva.blinkcharging.be/",
        model_id=description,
    )
