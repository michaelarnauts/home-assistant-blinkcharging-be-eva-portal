"""DataUpdateCoordinator for Blink Charging."""
from __future__ import annotations

import logging
from dataclasses import dataclass, field

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from blinkcharging_be_eva_portal import (
    BlinkChargingAuthError,
    BlinkChargingClient,
    BlinkChargingError,
    ChargePoint,
    ChargePointSummary,
    UserInfo,
)
from .const import DOMAIN, SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)


@dataclass
class BlinkChargingData:
    """Typed payload stored on the coordinator."""

    user: UserInfo
    charge_points: dict[int, ChargePoint] = field(default_factory=dict)
    summaries: dict[int, ChargePointSummary] = field(default_factory=dict)


class BlinkChargingCoordinator(DataUpdateCoordinator[BlinkChargingData]):
    """Polls the Blink portal on a fixed interval."""

    def __init__(
        self,
        hass: HomeAssistant,
        client: BlinkChargingClient,
        entry: ConfigEntry,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN} ({entry.data.get('username', '?')})",
            update_interval=SCAN_INTERVAL,
        )
        self.client = client
        self.entry = entry

    async def _async_update_data(self) -> BlinkChargingData:
        try:
            user = await self.client.async_get_user_info()
            summaries = await self.client.async_get_charge_points()
            chargers: dict[int, ChargePoint] = {}
            for s in summaries:
                try:
                    chargers[s.id] = await self.client.async_get_charge_point(s.id)
                except BlinkChargingError as err:
                    _LOGGER.warning("Failed to fetch charger %s: %s", s.id, err)
            return BlinkChargingData(
                user=user,
                charge_points=chargers,
                summaries={s.id: s for s in summaries},
            )
        except BlinkChargingAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except BlinkChargingError as err:
            raise UpdateFailed(str(err)) from err
