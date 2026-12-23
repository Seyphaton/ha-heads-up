from homeassistant.components.sensor import SensorEntity

from .base import Demo

ITEMS = (("living_room_temperature", "Living room", "temperature", "°C", 21.4),
         ("bedroom_temperature", "Bedroom", "temperature", "°C", 18.6),
         ("basement_humidity", "Basement humidity", "humidity", "%", 58),
         ("house_power", "Power", "power", "W", 412))


class Sensor(Demo, SensorEntity):
    _attr_state_class = "measurement"

    def demo_set(self, value):
        self._attr_native_value = value
        self.async_write_ha_state()


async def async_setup_platform(hass, config, add, info=None):
    out = []
    for slug, name, cls, unit, val in ITEMS:
        e = Sensor().setup(hass, "sensor", slug, name)
        e._attr_device_class, e._attr_native_unit_of_measurement, e._attr_native_value = cls, unit, val
        out.append(e)
    add(out)
