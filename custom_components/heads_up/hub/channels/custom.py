"""A custom channel: one notify call per message, to the destination the user chose (D-301).

No recipients, no buttons and nothing to take back: what a notify service or entity accepted
cannot be recalled, so an update does not send again.
"""

from __future__ import annotations

import logging
import time
from collections import deque
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

# From the package: 2026.9.4 defines it there, 2026.10 moved it to `const` (N-127).
from homeassistant.components.notify import NotifyEntityFeature  # type: ignore[attr-defined]
from homeassistant.const import ATTR_SUPPORTED_FEATURES, STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceNotFound
from homeassistant.util import dt as dt_util

from ...const import OPT_SEVERITY_DISPLAY
from ...models import Banner
from ..custom import CustomChannelConfig
from .base import Capabilities, Outcome, Result, Target
from .mail import SEVERITY_WORDS, render

if TYPE_CHECKING:
    from ...manager import BannerManager

_LOGGER = logging.getLogger(__name__)
WARN_EVERY = 3600  # seconds between log warnings per channel
WINDOW = timedelta(seconds=60)


class CustomNotifyChannel:
    available = True
    capabilities = Capabilities(
        title=True, buttons=False, clear=False, replace=False, per_user=False
    )

    def __init__(
        self, hass: HomeAssistant, manager: BannerManager, config: CustomChannelConfig
    ) -> None:
        self._hass = hass
        self._manager = manager
        self.config = config
        self.name = config.channel_id
        # Kept when the settings change, so editing a channel does not reset its cap.
        self._times: deque[datetime] = deque()
        self._warned: float = -WARN_EVERY

    @property
    def skips_quiet(self) -> bool:
        return self.config.quiet == "skip"

    def problem(self) -> str | None:
        """Why a call to the destination would not arrive, as a reason code."""
        if self.config.target_kind == "service":
            return "service_not_found" if self.config.missing(self._hass) else None
        state = self._hass.states.get(self.config.entity_id)
        if state is None:
            return "target_missing"
        return "target_unavailable" if state.state == STATE_UNAVAILABLE else None

    def _texts(self, message: Banner) -> tuple[str | None, str]:
        words = SEVERITY_WORDS.get(self._hass.config.language, SEVERITY_WORDS["en"])
        shown = (self._manager.options.get(OPT_SEVERITY_DISPLAY) or {}).get(message.severity) or {}
        values = {
            "severity": shown.get("label") or words.get(message.severity, message.severity),
            "title": message.title or message.message,
            "message": message.message,
            "id": message.id,
            "tag": message.tag or "",
        }
        # An empty template is the message's own field, so a message without a title stays one.
        title = render(self.config.title, values) if self.config.title else message.title
        body = render(self.config.message, values) if self.config.message else message.message
        return title or None, body

    def call_for(self, message: Banner) -> tuple[str, dict[str, Any]]:
        """The `notify` action and its data."""
        title, body = self._texts(message)
        if self.config.target_kind == "entity":
            state = self._hass.states.get(self.config.entity_id)
            features = int(state.attributes.get(ATTR_SUPPORTED_FEATURES) or 0) if state else 0
            data: dict[str, Any] = {"entity_id": self.config.entity_id, "message": body}
            if title and features & NotifyEntityFeature.TITLE:
                data["title"] = title
            elif title:
                data["message"] = f"{title}\n{body}"  # the entity would drop the title (N-127)
            return "send_message", data
        data = {"message": body}
        if title:
            data["title"] = title
        if self.config.service_target:
            data["target"] = list(self.config.service_target)
        if self.config.service_data:
            data["data"] = dict(self.config.service_data)
        return self.config.service, data

    def _allowed(self, message: Banner) -> bool:
        """Count one send against the cap per minute. Critical is counted, never held back."""
        now = dt_util.utcnow()
        while self._times and now - self._times[0] >= WINDOW:
            self._times.popleft()
        if len(self._times) >= self.config.per_minute and message.severity != "critical":
            return False
        self._times.append(now)
        return True

    async def deliver(self, message: Banner, target: Target) -> Outcome:
        if target.quiet and self.skips_quiet:
            return Outcome(Result.SKIPPED, "quiet_hours")
        if (problem := self.problem()) is not None:
            self._warn("%s of channel %s: %s", self.config.destination, self.name, problem)
            return Outcome(Result.FAILED, problem)
        if not self._allowed(message):
            return Outcome(Result.SKIPPED, "rate_limited")
        action, data = self.call_for(message)
        try:
            await self._hass.services.async_call("notify", action, data, blocking=True)
        except ServiceNotFound:
            self._warn("notify.%s does not exist (channel %s)", action, self.name)
            return Outcome(Result.FAILED, "service_not_found")
        except Exception as err:
            self._warn("Channel %s failed: %s", self.name, err)
            return Outcome(Result.FAILED, "send_failed")
        return Outcome(Result.SENT)

    async def update(self, message: Banner, target: Target) -> Outcome:
        return await self.deliver(message, target)  # the engine skips what was sent already

    async def clear(self, message_id: str, target: Target, ref: str | None) -> Outcome:
        return Outcome(Result.SKIPPED, "not_clearable")

    def _warn(self, message: str, *args: object) -> None:
        now = time.monotonic()
        if now - self._warned >= WARN_EVERY:
            self._warned = now
            _LOGGER.warning(message, *args)
