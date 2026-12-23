from . import DOMAIN


class Demo:
    _attr_should_poll = False

    def setup(self, hass, domain, slug, name):
        self.entity_id = f"{domain}.{slug}"
        self._attr_name = name
        self._attr_unique_id = f"demo_{domain}_{slug}"
        hass.data[DOMAIN][self.entity_id] = self
        return self
