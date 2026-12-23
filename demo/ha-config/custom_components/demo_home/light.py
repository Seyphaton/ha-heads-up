from homeassistant.components.light import ATTR_BRIGHTNESS, ColorMode, LightEntity

from .base import Demo

ITEMS = (("kitchen", "Kitchen", True, 200), ("living_room", "Living room", True, 120),
         ("hallway", "Hallway", False, 255), ("porch", "Porch", False, 255))


class Light(Demo, LightEntity):
    _attr_color_mode = ColorMode.BRIGHTNESS
    _attr_supported_color_modes = {ColorMode.BRIGHTNESS}

    def demo_set(self, value):
        self._attr_is_on = value in (True, "on", "true")
        self.async_write_ha_state()

    async def async_turn_on(self, **kw):
        self._attr_brightness = kw.get(ATTR_BRIGHTNESS, self._attr_brightness)
        self.demo_set(True)

    async def async_turn_off(self, **kw):
        self.demo_set(False)


async def async_setup_platform(hass, config, add, info=None):
    out = []
    for slug, name, on, b in ITEMS:
        e = Light().setup(hass, "light", slug, name)
        e._attr_is_on, e._attr_brightness = on, b
        out.append(e)
    add(out)
