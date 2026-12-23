"""Video demo home: sensors that `demo_home.set` controls, a speaker, and a local push receiver.

The phones are registered through Home Assistant's own mobile_app API. Their push_url points at
the view below, so every push is recorded in push.jsonl and nothing leaves the container.
"""
import json
from datetime import UTC, datetime
from pathlib import Path

from homeassistant.components.http import HomeAssistantView
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.discovery import async_load_platform

DOMAIN = "demo_home"
PLATFORMS = ("binary_sensor", "sensor", "light", "cover", "climate", "lock", "media_player")


class PushView(HomeAssistantView):
    url = "/api/demo_push"
    name = "api:demo_push"
    requires_auth = False

    def __init__(self, path: Path) -> None:
        self.path = path

    async def post(self, request):
        data = await request.json()
        hass = request.app["hass"]
        line = json.dumps({"time": datetime.now(UTC).isoformat(), **data}) + "\n"
        await hass.async_add_executor_job(self._write, line)
        return self.json({"rateLimits": {"successful": 1, "maximum": 500, "errors": 0,
                          "resetsAt": "2030-01-01T00:00:00Z"}}, status_code=201)

    def _write(self, line: str) -> None:
        with self.path.open("a") as f:
            f.write(line)


async def async_setup(hass, config):
    hass.data[DOMAIN] = {}
    hass.http.register_view(PushView(Path(hass.config.path("push.jsonl"))))

    async def set_state(call):
        for entity_id in call.data["entity_id"] if isinstance(call.data["entity_id"], list) else [call.data["entity_id"]]:
            hass.data[DOMAIN][entity_id].demo_set(call.data["value"])

    hass.services.async_register(DOMAIN, "set", set_state)
    for platform in PLATFORMS:
        hass.async_create_task(async_load_platform(hass, platform, DOMAIN, {}, config))

    async def add_voice(_now):
        from homeassistant.components.tts import DATA_COMPONENT

        from .tts import Voice

        await hass.data[DATA_COMPONENT].async_add_entities([Voice().setup(hass, "tts", "home_voice", "Home voice")])

    async_call_later(hass, 1, add_voice)
    return True
