from homeassistant.components.binary_sensor import BinarySensorEntity

from .base import Demo

ITEMS = (("basement_leak", "Basement leak sensor", "moisture"), ("back_door", "Back door", "door"),
         ("front_door", "Front door", "door"), ("kitchen_window", "Kitchen window", "window"),
         ("washer", "Washer", "running"))


class Sensor(Demo, BinarySensorEntity):
    _attr_is_on = False

    def demo_set(self, value):
        self._attr_is_on = value in (True, "on", "true")
        self.async_write_ha_state()


async def async_setup_platform(hass, config, add, info=None):
    out = []
    for slug, name, cls in ITEMS:
        e = Sensor().setup(hass, "binary_sensor", slug, name)
        e._attr_device_class = cls
        out.append(e)
    add(out)
