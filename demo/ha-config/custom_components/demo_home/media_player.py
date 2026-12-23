import logging

from homeassistant.components.media_player import MediaPlayerEntity, MediaPlayerEntityFeature, MediaPlayerState

from .base import Demo

LOG = logging.getLogger(__name__)


class Speaker(Demo, MediaPlayerEntity):
    _attr_state = MediaPlayerState.IDLE
    _attr_device_class = "speaker"
    _attr_supported_features = MediaPlayerEntityFeature.PLAY_MEDIA | MediaPlayerEntityFeature.MEDIA_ANNOUNCE | MediaPlayerEntityFeature.VOLUME_SET
    _attr_volume_level = 0.4

    async def async_play_media(self, media_type, media_id, **kw):
        LOG.info("play_media %s %s", self.entity_id, media_id)

    async def async_set_volume_level(self, volume):
        self._attr_volume_level = volume
        self.async_write_ha_state()


async def async_setup_platform(hass, config, add, info=None):
    add([Speaker().setup(hass, "media_player", s, n) for s, n in
         (("kitchen_speaker", "Kitchen speaker"), ("hallway_speaker", "Hallway speaker"))])
