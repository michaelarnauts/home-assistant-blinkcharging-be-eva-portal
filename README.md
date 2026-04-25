# Home Assistant Blink Charging integration

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)

Custom Home Assistant integration for the Blink Charging Belgium / Blue Corner portal at [eva.blinkcharging.be](https://eva.blinkcharging.be).

This integration is configured through the Home Assistant UI and polls the Blink cloud every 30 seconds.

> Unofficial. Not affiliated with Blink Charging or Blue Corner.

## Installation

### HACS

1. In HACS, add `https://github.com/michaelarnauts/home-assistant-blinkcharging-be-eva-portal` as a custom repository of type `Integration`.
2. Install the `Blink Charging` integration.
3. Restart Home Assistant.
4. Go to **Settings -> Devices & services -> Add integration** and select `Blink Charging`.
5. Enter your Blink portal email address and password.

### Manual

1. Copy `custom_components/blinkcharging` into your Home Assistant `config/custom_components/` directory.
2. Restart Home Assistant.
3. Add the integration from **Settings -> Devices & services**.

## Entities

Per connector, the integration creates:

- `binary_sensor.*_online`, `*_plugged`, `*_charging`, `*_problem`
- `sensor.*_connector_state`, `*_session_state`
- `sensor.*_total_energy` for the Energy Dashboard
- `sensor.*_current_power`, `*_session_energy`, `*_session_started`
- Diagnostic sensors including connector current limit, voltage, and online state timestamp
