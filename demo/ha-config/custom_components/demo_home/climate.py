from homeassistant.components.climate import ClimateEntity, ClimateEntityFeature, HVACAction, HVACMode
from homeassistant.const import UnitOfTemperature

from .base import Demo


class Heating(Demo, ClimateEntity):
    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_hvac_modes = [HVACMode.OFF, HVACMode.HEAT]
    _attr_hvac_mode = HVACMode.HEAT
    _attr_hvac_action = HVACAction.HEATING
    _attr_supported_features = ClimateEntityFeature.TARGET_TEMPERATURE
    _attr_native_current_temperature = 21.4
    _attr_native_target_temperature = 21.5
    _attr_target_temperature_step = 0.5

    async def async_set_temperature(self, **kw):
        self._attr_native_target_temperature = kw.get("temperature")
        self.async_write_ha_state()

    async def async_set_hvac_mode(self, hvac_mode):
        self._attr_hvac_mode = hvac_mode
        self.async_write_ha_state()


async def async_setup_platform(hass, config, add, info=None):
    add([Heating().setup(hass, "climate", "heating", "Heating")])
