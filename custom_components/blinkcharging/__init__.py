"""Blink Charging (Blue Corner) integration."""
from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers.httpx_client import get_async_client

from blinkcharging_be_eva_portal import (
    BlinkChargingAuthError,
    BlinkChargingClient,
    BlinkChargingError,
)

from .const import CONF_PASSWORD, CONF_USERNAME, DOMAIN
from .coordinator import BlinkChargingCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.BINARY_SENSOR, Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Blink Charging from a config entry."""
    http = get_async_client(hass)
    client = BlinkChargingClient(
        entry.data[CONF_USERNAME],
        entry.data[CONF_PASSWORD],
        http=http,
    )
    await client.__aenter__()

    coordinator = BlinkChargingCoordinator(hass, client, entry)
    try:
        await coordinator.async_config_entry_first_refresh()
    except BlinkChargingAuthError as err:
        await client.async_close()
        raise ConfigEntryAuthFailed(str(err)) from err
    except BlinkChargingError as err:
        await client.async_close()
        raise ConfigEntryNotReady(str(err)) from err

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        coordinator: BlinkChargingCoordinator = hass.data[DOMAIN].pop(entry.entry_id)
        await coordinator.client.async_close()
    return unload_ok
