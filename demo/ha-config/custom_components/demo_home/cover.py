from homeassistant.components.cover import CoverDeviceClass, CoverEntity, CoverEntityFeature

from .base import Demo


class Garage(Demo, CoverEntity):
    _attr_is_closed = True
    _attr_device_class = CoverDeviceClass.GARAGE
    _attr_supported_features = CoverEntityFeature.OPEN | CoverEntityFeature.CLOSE

    def demo_set(self, value):
        self._attr_is_closed = value == "closed"
        self.async_write_ha_state()

    async def async_open_cover(self, **kw):
        self.demo_set("open")

    async def async_close_cover(self, **kw):
        self.demo_set("closed")


async def async_setup_platform(hass, config, add, info=None):
    add([Garage().setup(hass, "cover", "garage_door", "Garage door")])
