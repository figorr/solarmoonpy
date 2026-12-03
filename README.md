# ☀️🌙 solarmoonpy
[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
![Version](https://img.shields.io/pypi/v/solarmoonpy)

Solar and moon calculations for Meteocat Home Assistant integration.

**solarmoonpy** is a Python library that provides accurate calculations of solar and lunar positions, specifically designed to integrate with Home Assistant and Meteocat data. 

This project enables you to obtain information such as sunrise, sunset, moon phases, and more, for advanced automations in your home automation system.

## 🚀 Features

- ☀️ Solar position calculations (sunrise, sunset, noon, etc.).
- 🌙 Moon phase and position calculations.
- Integration with meteorological data from Meteocat.
- Compatible with Home Assistant for automations based on solar and lunar events.
- Lightweight, easy to use, and well-documented.
- Configurable for different geographic locations.

## 🌙 Exact moon phases

`find_last_phase_exact(date, target)` returns the last exact phase at or before the end of the given UTC date. `next_moon_phase(reference, target)` returns the first one strictly after `reference`, which can be a `date` (interpreted as 00:00 UTC) or a `datetime` (aware values are converted to UTC).

`target` is `0` for the new moon, `90` for the first quarter, `180` for the full moon and `270` for the last quarter. The returned datetimes are timezone-aware UTC values and are accurate to about two minutes.
