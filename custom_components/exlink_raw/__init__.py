"""Send allow-listed raw Samsung ExLink frames through the core samsung_exlink connection.

The core integration owns the serial link (entry.runtime_data.tv). This integration
borrows it, so frames share the library's write lock and ACK handling instead of
opening the port a second time.
"""

from __future__ import annotations

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
)
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
import homeassistant.helpers.config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import ACK, ALLOWED, BRIGHTNESS, DOMAIN, EXLINK_DOMAIN

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

ATTR_ENTRY = "config_entry_id"
BYTE = vol.All(vol.Coerce(int), vol.Range(min=0, max=255))

SET_BRIGHTNESS_SCHEMA = vol.Schema(
    {
        vol.Required("value"): vol.All(vol.Coerce(int), vol.Range(min=0, max=50)),
        vol.Optional(ATTR_ENTRY): cv.string,
    }
)
SEND_RAW_SCHEMA = vol.Schema(
    {
        vol.Required("cmd1"): BYTE,
        vol.Required("cmd2"): BYTE,
        vol.Required("cmd3"): BYTE,
        vol.Required("value"): BYTE,
        vol.Optional(ATTR_ENTRY): cv.string,
    }
)


def _tv(hass: HomeAssistant, entry_id: str | None):
    """Return the SamsungTV object of the loaded samsung_exlink entry."""
    entries = [
        entry
        for entry in hass.config_entries.async_entries(EXLINK_DOMAIN)
        if entry.state is ConfigEntryState.LOADED
        and (entry_id is None or entry.entry_id == entry_id)
    ]
    if len(entries) != 1:
        raise ServiceValidationError(
            f"Expected one loaded {EXLINK_DOMAIN} entry, found {len(entries)}; "
            f"pass {ATTR_ENTRY} to choose"
        )
    return entries[0].runtime_data.tv


async def _send(
    hass: HomeAssistant,
    entry_id: str | None,
    cmd1: int,
    cmd2: int,
    cmd3: int,
    value: int,
) -> ServiceResponse:
    """Check the frame against the allow list, send it and report the reply."""
    allowed = ALLOWED.get((cmd1, cmd2, cmd3))
    if allowed is None:
        raise ServiceValidationError(
            f"Frame {cmd1:02x} {cmd2:02x} {cmd3:02x} is not on the allow list"
        )
    low, high = allowed
    if not low <= value <= high:
        raise ServiceValidationError(f"Value {value} is outside {low}-{high}")
    tv = _tv(hass, entry_id)
    try:
        response = await tv.send_raw(cmd1, cmd2, cmd3, value)
    except Exception as err:  # noqa: BLE001 - surface any library error to the caller
        raise HomeAssistantError(f"ExLink send failed: {err}") from err
    reply = bytes(response) if isinstance(response, (bytes, bytearray)) else b""
    return {"response": reply.hex(" "), "ack": reply == ACK}


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the actions."""

    async def set_brightness(call: ServiceCall) -> ServiceResponse:
        return await _send(
            hass, call.data.get(ATTR_ENTRY), *BRIGHTNESS, call.data["value"]
        )

    async def send_raw(call: ServiceCall) -> ServiceResponse:
        data = call.data
        return await _send(
            hass,
            data.get(ATTR_ENTRY),
            data["cmd1"],
            data["cmd2"],
            data["cmd3"],
            data["value"],
        )

    hass.services.async_register(
        DOMAIN,
        "set_brightness",
        set_brightness,
        schema=SET_BRIGHTNESS_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN,
        "send_raw",
        send_raw,
        schema=SEND_RAW_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Nothing to set up per entry; the entry only makes Home Assistant load the actions."""
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload the entry."""
    return True
