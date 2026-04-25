"""Constants for the Blink Charging integration."""
from __future__ import annotations

from datetime import timedelta

DOMAIN = "blinkcharging"
MANUFACTURER = "Blink Charging / Blue Corner"

# Config entry keys
CONF_USERNAME = "username"
CONF_PASSWORD = "password"

# Polling
SCAN_INTERVAL = timedelta(seconds=30)

# coordinator.data keys
DATA_USER = "user"
DATA_CHARGE_POINTS = "charge_points"
DATA_SUMMARIES = "summaries"
