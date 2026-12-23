from homeassistant.components.lock import LockEntity

from .base import Demo


class Lock(Demo, LockEntity):
    _attr_is_locked = True

    def demo_set(self, value):
        self._attr_is_locked = value == "locked"
        self.async_write_ha_state()

    async def async_lock(self, **kw):
        self.demo_set("locked")

    async def async_unlock(self, **kw):
        self.demo_set("unlocked")


async def async_setup_platform(hass, config, add, info=None):
    add([Lock().setup(hass, "lock", "front_door", "Front door")])
