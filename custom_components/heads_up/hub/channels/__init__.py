"""Channel registry. H1 registers the banner channel; every other channel is a placeholder
until its package exists (H3 push, H5 speak, H6 popup, H7 persistent) and replaces it.
Custom channels come and go with their subentries (D-301).
"""

from __future__ import annotations

from collections.abc import Callable, Iterable

from ...const import CHANNELS
from ...models import Banner
from ..custom import CustomChannelConfig, is_custom
from .banner import BannerChannel
from .base import Capabilities, Channel, Outcome, Result, Target
from .custom import CustomNotifyChannel

__all__ = [
    "Capabilities",
    "Channel",
    "ChannelRegistry",
    "CustomNotifyChannel",
    "Outcome",
    "Result",
    "Target",
]


class UnavailableChannel:
    available = False
    capabilities = Capabilities(False, False, False, False, False)

    def __init__(self, name: str) -> None:
        self.name = name

    async def deliver(self, message: Banner, target: Target) -> Outcome:
        return Outcome(Result.SKIPPED, "channel_unavailable")

    async def update(self, message: Banner, target: Target) -> Outcome:
        return Outcome(Result.SKIPPED, "channel_unavailable")

    async def clear(self, message_id: str, target: Target, ref: str | None) -> Outcome:
        return Outcome(Result.SKIPPED, "channel_unavailable")


class ChannelRegistry:
    def __init__(self) -> None:
        self._channels: dict[str, Channel] = {n: UnavailableChannel(n) for n in CHANNELS}
        self._channels["banner"] = BannerChannel()
        self._custom: dict[str, CustomNotifyChannel] = {}

    def register(self, channel: Channel) -> None:
        self._channels[channel.name] = channel

    def get(self, name: str) -> Channel:
        """A name that matches nothing, such as a deleted custom channel that a stored message
        still holds, gives a channel that delivers nothing."""
        if (channel := self._channels.get(name) or self._custom.get(name)) is not None:
            return channel
        return UnavailableChannel(name)

    def sync_custom(
        self,
        configs: Iterable[CustomChannelConfig],
        make: Callable[[CustomChannelConfig], CustomNotifyChannel],
    ) -> None:
        """Follow the subentries: an existing channel keeps its object and takes the settings."""
        found: dict[str, CustomNotifyChannel] = {}
        for config in configs:
            if (channel := self._custom.get(config.channel_id)) is None:
                channel = make(config)
            channel.apply(config)
            found[config.channel_id] = channel
        self._custom = found

    def custom(self) -> list[CustomChannelConfig]:
        return [c.config for c in self._custom.values()]

    def custom_ids(self) -> list[str]:
        return list(self._custom)

    def per_person(self, name: str) -> bool:
        """Whether this is a custom channel with a destination for each person."""
        channel = self._custom.get(name)
        return channel is not None and channel.config.per_person

    def personal_ids(self) -> list[str]:
        return [i for i, c in self._custom.items() if c.config.per_person]

    def missing(self, names: Iterable[str]) -> list[str]:
        """The custom channels among these names that do not exist."""
        return [n for n in names if is_custom(n) and n not in self._custom]

    def stop_all(self) -> None:
        """Drop listeners that channels registered."""
        for channel in self._channels.values():
            if stop := getattr(channel, "stop", None):
                stop()
