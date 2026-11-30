"""Dev-only stub services for the hub end-to-end checks (work package H0a).

Never shipped with the integration and never loaded outside the dev container. It registers two
recording notify services (like `notify.mobile_app_<device>`), the notify entity
`notify.hub_stub_screen`, two fake media players (one with the
announce feature) and the service `hub_stub.reset`. Every call is recorded with its data in
`sensor.hub_stub_calls` (state: number of calls, attribute `calls`: the last 50) so `dev/smoke.py`
can check what the hub sent, including tags and buttons.
"""

from datetime import UTC, datetime
from typing import Any

from homeassistant.components.notify import NotifyEntity, NotifyEntityFeature
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers.discovery import async_load_platform
from homeassistant.helpers.typing import ConfigType

DOMAIN = "hub_stub"
SENSOR = "sensor.hub_stub_calls"
NOTIFY_SERVICES = ("mobile_app_stub_phone", "mobile_app_stub_tablet")
MAX_CALLS = 50


class StubScreen(NotifyEntity):
    """A notify entity that records what it is sent (custom channels, D-301)."""

    _attr_name = "Hub stub screen"
    _attr_unique_id = "hub_stub_screen"
    _attr_supported_features = NotifyEntityFeature.TITLE

    def __init__(self, record: Any) -> None:
        self.entity_id = "notify.hub_stub_screen"
        self._record = record

    async def async_send_message(self, message: str, title: str | None = None) -> None:
        self._record("notify", "hub_stub_screen", {"message": message, "title": title})


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the stub services and platforms."""
    calls: list[dict[str, Any]] = []

    def publish() -> None:
        hass.states.async_set(SENSOR, len(calls), {"calls": calls[-MAX_CALLS:]})

    def record(domain: str, service: str, data: dict[str, Any]) -> None:
        calls.append(
            {
                "domain": domain,
                "service": service,
                "data": data,
                "time": datetime.now(UTC).isoformat(),
            }
        )
        publish()

    hass.data[DOMAIN] = record

    def make_handler(name: str):  # type: ignore[no-untyped-def]
        async def handler(call: ServiceCall) -> None:
            record("notify", name, dict(call.data))

        return handler

    for name in NOTIFY_SERVICES:
        hass.services.async_register("notify", name, make_handler(name))

    async def reset(call: ServiceCall) -> None:
        calls.clear()
        publish()

    hass.services.async_register(DOMAIN, "reset", reset)
    publish()
    await hass.data["notify"].async_add_entities([StubScreen(record)])
    hass.async_create_task(async_load_platform(hass, "media_player", DOMAIN, {}, config))
    return True
