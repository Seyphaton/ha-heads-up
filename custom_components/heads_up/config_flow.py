"""Config flow for Heads Up: one entry, no input; options flow for limits and defaults (D-026).

Watch rules are subentries of that entry (DESIGN §17, D-052).
"""

from __future__ import annotations

from typing import Any

import probatio as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    ConfigSubentry,
    ConfigSubentryFlow,
    OptionsFlow,
    SubentryFlowResult,
)
from homeassistant.core import callback
from homeassistant.data_entry_flow import section
from homeassistant.exceptions import TemplateError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.selector import (
    AreaSelector,
    AreaSelectorConfig,
    BooleanSelector,
    DurationSelector,
    DurationSelectorConfig,
    EntitySelector,
    EntitySelectorConfig,
    IconSelector,
    LabelSelector,
    LabelSelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    ObjectSelector,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
)
from homeassistant.helpers.template import Template

from .conditions import (
    DEFAULT_OPERATOR,
    NO_STATE_OPERATORS,
    OLDER_THAN,
    OPERATORS,
    check_state,
)
from .const import (
    AUDIENCE_SUBENTRY,
    CHANNEL_SUBENTRY,
    DEFAULT_OPTIONS,
    DEFAULT_SEVERITY,
    DISMISS_SCOPES,
    DOMAIN,
    GROUP_SUBENTRY,
    MAX_FOR_SECONDS,
    MAX_MESSAGE,
    MAX_TITLE,
    OPT_DEFAULT_SNOOZE_OPTIONS,
    OPT_DEFAULT_TIMEOUT,
    OPT_INSTALL_TOKEN,
    OPT_SHOW_PANEL,
    OPT_SPEAK_SEVERITY_VOLUME,
    OPT_SPEAK_VOLUME_BANDS,
    POLICY_AUTOMATIC,
    POLICY_NONE,
    POLICY_SUBENTRY,
    PROFILE_SUBENTRY,
    RULE_SUBENTRY,
    SEVERITIES,
    SHOW_EACH,
    SHOW_SUMMARY,
    SNOOZE_PRESET_MINUTES,
    SNOOZE_SCOPES,
)
from .hub import settings
from .hub.flows import (
    AudienceSubentryFlow,
    ChannelSubentryFlow,
    PolicySubentryFlow,
    RecipientGroupSubentryFlow,
    RecipientProfileSubentryFlow,
)
from .hub.identity import NAME_PREFIX
from .matching import MATCH_KEYS, is_multi
from .services import (
    ACTIONS_SCHEMA,
    COLOR,
    IMAGE,
    PROGRESS,
    SUBTITLE,
    TAP_ACTION_SCHEMA,
    UNAVAILABLE_AS,
)


class HeadsUpConfigFlow(ConfigFlow, domain=DOMAIN):
    """Create the single Heads Up entry."""

    VERSION = 3  # 2: keys, not names (D-200); 3: policies in two lanes (D-224)
    MINOR_VERSION = 2  # 3.2: no Not for severities, no From watch rule (D-280)

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        # Duplicate entries are prevented by "single_config_entry" in manifest.json.
        if user_input is not None:
            # The sidebar entry is the user's choice at setup (D-107, D-117).
            return self.async_create_entry(
                title="Heads Up",
                data={},
                options={OPT_SHOW_PANEL: bool(user_input.get(OPT_SHOW_PANEL, True))},
            )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(OPT_SHOW_PANEL, default=True): BooleanSelector()}),
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> HeadsUpOptionsFlow:
        return HeadsUpOptionsFlow()

    @classmethod
    @callback
    def async_get_supported_subentry_types(
        cls, config_entry: ConfigEntry
    ) -> dict[str, type[ConfigSubentryFlow]]:
        # The order of the "Add ..." buttons on the integration page: where (channel), who
        # (audience, recipient group, recipient profile), then when (policy), then watch rules,
        # as in the panel (D-132).
        return {
            CHANNEL_SUBENTRY: ChannelSubentryFlow,
            AUDIENCE_SUBENTRY: AudienceSubentryFlow,
            GROUP_SUBENTRY: RecipientGroupSubentryFlow,
            PROFILE_SUBENTRY: RecipientProfileSubentryFlow,
            POLICY_SUBENTRY: PolicySubentryFlow,
            RULE_SUBENTRY: RuleSubentryFlow,
        }


def _seconds_to_duration(seconds: int) -> dict[str, int]:
    days, rest = divmod(seconds, 86400)
    hours, rest = divmod(rest, 3600)
    minutes, secs = divmod(rest, 60)
    return {"days": days, "hours": hours, "minutes": minutes, "seconds": secs}


class HeadsUpOptionsFlow(OptionsFlow):
    """The same sections, order and wording as the panel's Settings page (D-122)."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            flat: dict[str, Any] = {}
            for name, _ in settings.SECTIONS:
                flat.update(user_input.get(name) or {})
            for key in settings.RANGES:
                if key in flat:
                    flat[key] = int(flat[key])  # number selectors return floats
            # An empty duration field means "no default timeout" (D-031).
            duration = flat.get(OPT_DEFAULT_TIMEOUT)
            flat[OPT_DEFAULT_TIMEOUT] = (
                int(cv.time_period_dict(duration).total_seconds()) if duration else 0
            )
            if flat[OPT_DEFAULT_TIMEOUT] > settings.MAX_TIMEOUT_SECONDS:
                return self._show(errors={OPT_DEFAULT_TIMEOUT: "timeout_too_long"})
            # Volume bands and severity volumes come as YAML objects (D-217).
            for key, check in (
                (OPT_SPEAK_VOLUME_BANDS, settings.check_bands),
                (OPT_SPEAK_SEVERITY_VOLUME, settings.check_severity_volume),
            ):
                try:
                    flat[key] = check(
                        flat.get(key) or ([] if key == OPT_SPEAK_VOLUME_BANDS else {})
                    )
                except vol.Invalid as err:
                    return self._show(errors={key: str(err.msg)})
            flat[OPT_DEFAULT_SNOOZE_OPTIONS] = settings.snooze_seconds(
                flat.get(OPT_DEFAULT_SNOOZE_OPTIONS)
            )
            kept = {
                key: flat[key] if key in flat else DEFAULT_OPTIONS[key]
                for key in settings.EDITABLE
                if key in flat or key in DEFAULT_OPTIONS
            }
            # Everything else (install token, push and popup settings, welcome_seen) stays.
            return self.async_create_entry(data={**self.config_entry.options, **kept})
        return self._show()

    def _show(self, errors: dict[str, str] | None = None) -> ConfigFlowResult:
        current = {**DEFAULT_OPTIONS, **self.config_entry.options}
        sections: dict[Any, Any] = {}
        for name, items in settings.SECTIONS:
            fields: dict[Any, Any] = {}
            for key, kind in items:
                field, selector = _option_field(key, kind, current)
                fields[field] = selector
            sections[vol.Required(name)] = section(vol.Schema(fields), {"collapsed": False})
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(sections),
            errors=errors,
            description_placeholders={
                "install_token": str(self.config_entry.options.get(OPT_INSTALL_TOKEN) or "")
            },
        )


def _required(key: str, value: Any) -> Any:
    # Both: the default fills a missing value, the suggested value fills the form (the frontend
    # does not apply defaults inside sections).
    return vol.Required(key, default=value, description={"suggested_value": value})


def _option_field(key: str, kind: str, current: dict[str, Any]) -> tuple[Any, Any]:
    if kind == "bool":
        return _required(key, current[key]), BooleanSelector()
    if kind == "int":
        low, high = settings.RANGES[key]
        return (
            _required(key, current[key]),
            NumberSelector(
                NumberSelectorConfig(min=low, max=high, step=1, mode=NumberSelectorMode.BOX)
            ),
        )
    if kind == "choice":
        return (
            _required(key, current[key]),
            SelectSelector(
                SelectSelectorConfig(
                    options=list(settings.CHOICES[key]),
                    translation_key=key.removeprefix("default_"),
                )
            ),
        )
    if kind == "duration":
        field = (
            vol.Optional(key, description={"suggested_value": _seconds_to_duration(current[key])})
            if current[key]
            else vol.Optional(key)
        )
        return field, DurationSelector(DurationSelectorConfig(enable_day=True))
    if kind == "minutes":
        return (
            _required(key, [str(s // 60) for s in current[key]]),
            SelectSelector(
                SelectSelectorConfig(
                    options=[str(m) for m in SNOOZE_PRESET_MINUTES],
                    multiple=True,
                    translation_key="snooze_minutes",
                )
            ),
        )
    raise ValueError(kind)  # every kind of SECTIONS is handled above


# The two fixed choices of the rule's Policy dropdown, by language: automatic, none.
POLICY_LABELS = {
    "en": ("Automatic", "None"),
    "de": ("Automatisch", "Keine"),
    "fr": ("Automatique", "Aucune"),
    "es": ("Automática", "Ninguna"),
}

_RULE_SCHEMA = vol.Schema(
    {
        vol.Required("name"): TextSelector(),
        # Exactly one of entity_id and template (DESIGN §22).
        vol.Optional("entity_id"): EntitySelector(),
        # Instead of one entity: filters that pick several, one banner each (DESIGN §33).
        vol.Optional("entity_pattern"): TextSelector(),
        vol.Optional("labels"): LabelSelector(LabelSelectorConfig(multiple=True)),
        vol.Optional("areas"): AreaSelector(AreaSelectorConfig(multiple=True)),
        vol.Optional("device_classes"): SelectSelector(
            SelectSelectorConfig(options=[], multiple=True, custom_value=True)
        ),
        vol.Optional("exclude_entities"): EntitySelector(EntitySelectorConfig(multiple=True)),
        # One banner for each match, or one summary of them all (DESIGN §33.6, D-329).
        vol.Optional("show"): SelectSelector(
            SelectSelectorConfig(options=[SHOW_EACH, SHOW_SUMMARY], translation_key="show")
        ),
        vol.Required("operator", default=DEFAULT_OPERATOR): SelectSelector(
            SelectSelectorConfig(options=list(OPERATORS), translation_key="operator")
        ),
        # No prefilled value: an empty field means "on" for equals and not_equals (D-068).
        vol.Optional("state"): TextSelector(TextSelectorConfig(multiple=True)),
        # The age of `older_than`; stored as its state (D-326).
        vol.Optional("age"): DurationSelector(DurationSelectorConfig(enable_day=True)),
        vol.Optional("attribute"): TextSelector(),
        # Left out, an unavailable entity hides the banner (D-053, D-323).
        vol.Optional("treat_unavailable_as"): SelectSelector(
            SelectSelectorConfig(
                options=list(UNAVAILABLE_AS), translation_key="treat_unavailable_as"
            )
        ),
        # Plain text, not TemplateSelector: that one rejects a bad template before our own error.
        vol.Optional("template"): TextSelector(TextSelectorConfig(multiline=True)),
        vol.Optional("for"): DurationSelector(DurationSelectorConfig(enable_day=True)),
        vol.Required("message"): TextSelector(TextSelectorConfig(multiline=True)),
        vol.Optional("title"): TextSelector(),
        vol.Required("severity", default=DEFAULT_SEVERITY): SelectSelector(
            SelectSelectorConfig(options=list(SEVERITIES), translation_key="severity")
        ),
        vol.Optional("icon"): IconSelector(),
        vol.Optional("people", default=[]): EntitySelector(
            EntitySelectorConfig(domain="person", multiple=True)
        ),
        vol.Required("dismissible", default=False): BooleanSelector(),
        vol.Optional("dismiss_scope"): SelectSelector(
            SelectSelectorConfig(options=list(DISMISS_SCOPES), translation_key="dismiss_scope")
        ),
        vol.Optional("snoozable"): BooleanSelector(),
        vol.Optional("snooze_scope"): SelectSelector(
            SelectSelectorConfig(options=list(SNOOZE_SCOPES), translation_key="snooze_scope")
        ),
        vol.Optional("snooze_options"): SelectSelector(
            SelectSelectorConfig(
                options=[str(m) for m in SNOOZE_PRESET_MINUTES],
                multiple=True,
                translation_key="snooze_minutes",
            )
        ),
        vol.Optional("snooze_custom"): BooleanSelector(),
        vol.Optional("actions"): ObjectSelector(),
        vol.Optional("tap_action"): ObjectSelector(),
        vol.Optional("image"): TextSelector(),
        vol.Optional("color"): TextSelector(),
        vol.Optional("icon_url"): TextSelector(),
        vol.Optional("subtitle"): TextSelector(),
        vol.Optional("progress"): ObjectSelector(),
        # `automatic`, `none` or a policy key: a dropdown made when the form opens (D-202).
        vol.Optional("policy"): TextSelector(),
        vol.Required("enabled", default=True): BooleanSelector(),
    }
)


def _states(user_input: dict[str, Any]) -> list[str]:
    operator = user_input.get("operator", DEFAULT_OPERATOR)
    if operator in NO_STATE_OPERATORS:
        return []
    if operator == OLDER_THAN and (seconds := _for_seconds(user_input.get("age"))):
        return [str(seconds)]
    states = [s.strip() for s in user_input.get("state") or [] if s.strip()]
    if not states and operator in ("equals", "not_equals"):
        return ["on"]
    return states


def _pattern(user_input: dict[str, Any]) -> str:
    return str(user_input.get("entity_pattern") or "").strip()


def _rule_data(user_input: dict[str, Any]) -> dict[str, Any]:
    """Subentry data: everything but the name; empty optional fields are left out."""
    data = {key: value for key, value in user_input.items() if key != "name"}
    template = (data.pop("template", None) or "").strip()
    data.pop("age", None)
    data["entity_pattern"] = (data.get("entity_pattern") or "").strip()
    for key in MATCH_KEYS:
        if not data.get(key):
            data.pop(key, None)
    if is_multi(data):
        data.pop("entity_id", None)
        if data.get("show") != SHOW_SUMMARY:
            data.pop("show", None)  # one banner for each is the default and is not stored
    else:
        data.pop("exclude_entities", None)
        data.pop("show", None)
    if template:
        # A template replaces the entity and everything compared on it.
        for key in (
            "entity_id",
            "operator",
            "state",
            "attribute",
            "treat_unavailable_as",
            "show",
            *MATCH_KEYS,
        ):
            data.pop(key, None)
        data["template"] = template
    elif states := _states(user_input):
        data["state"] = states
    else:
        data.pop("state", None)
    data["message"] = data["message"].strip()
    for key in ("attribute", "title", "icon", "policy", "audience"):
        if not (data.get(key) or "").strip():
            data.pop(key, None)
    if data.get("audience"):
        data.pop("people", None)  # an audience and people are alternatives
    if "policy" in data:
        data["policy"] = data["policy"].strip()
    # Buttons and tap action go through the same schemas as the action (DESIGN §22).
    if data.get("actions"):
        data["actions"] = ACTIONS_SCHEMA(data["actions"])
    else:
        data.pop("actions", None)
    if data.get("tap_action"):
        data["tap_action"] = TAP_ACTION_SCHEMA(data["tap_action"])
    else:
        data.pop("tap_action", None)
    if (data.get("image") or "").strip():
        data["image"] = IMAGE(data["image"].strip())
    else:
        data.pop("image", None)
    for key, check in (("icon_url", IMAGE), ("color", COLOR), ("subtitle", SUBTITLE)):
        if (data.get(key) or "").strip():
            data[key] = check(data[key].strip())
        else:
            data.pop(key, None)
    if data.get("progress"):
        data["progress"] = PROGRESS(data["progress"])
    else:
        data.pop("progress", None)
    # The duration selector gives a dict; the rule stores seconds, none when empty (D-066).
    seconds = _for_seconds(data.pop("for", None))
    if seconds:
        data["for"] = seconds
    # The form offers minutes; the rule stores seconds. Unset fields use the option defaults.
    if minutes := data.pop("snooze_options", None):
        data["snooze_options"] = settings.snooze_seconds(minutes)
    return data


def _for_seconds(value: Any) -> int:
    if not value:
        return 0
    if isinstance(value, dict):
        return int(cv.time_period_dict(value).total_seconds())
    return int(value)


class RuleSubentryFlow(ConfigSubentryFlow):
    """Add or change a watch rule (D-052)."""

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        return self._rule_step("user", user_input, None)

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        return self._rule_step("reconfigure", user_input, self._get_reconfigure_subentry())

    def _rule_step(
        self, step_id: str, user_input: dict[str, Any] | None, subentry: ConfigSubentry | None
    ) -> SubentryFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = self._validate(user_input)
            if not errors:
                data = self._with_policy_key(_rule_data(user_input))
                if subentry is None:
                    return self.async_create_entry(title=user_input["name"], data=data)
                return self.async_update_and_abort(
                    self._get_entry(), subentry, title=user_input["name"], data=data
                )
        suggested = user_input or (
            {"name": subentry.title, **subentry.data} if subentry is not None else None
        )
        if suggested and suggested.get("snooze_options"):
            suggested = {
                **suggested,
                "snooze_options": [str(s // 60) for s in suggested["snooze_options"]],
            }
        if suggested and suggested.get("operator") == OLDER_THAN and suggested.get("state"):
            age = suggested["state"][0]
            suggested = {**suggested, "age": _seconds_to_duration(int(float(age)))}
            del suggested["state"]
        if suggested and isinstance(suggested.get("for"), int):
            suggested = {**suggested, "for": _seconds_to_duration(suggested["for"])}
        return self.async_show_form(
            step_id=step_id,
            data_schema=self.add_suggested_values_to_schema(
                self._schema_with_policies((suggested or {}).get("policy")), suggested
            ),
            errors=errors,
            # The frontend reads a literal {name} in a translation as a missing placeholder.
            description_placeholders={"name_token": "{name}"},
        )

    def _hub(self) -> Any:
        return getattr(getattr(self._get_entry(), "runtime_data", None), "hub", None)

    def _schema_with_policies(self, current: str | None) -> vol.Schema:
        """The rule form with its Policy field as a dropdown: Automatic, None, then every policy.
        The label is the name, the value the key, so renaming a policy does not unset the rule
        (D-202). A policy that is gone stays listed as missing, so the form still opens."""
        automatic, none = POLICY_LABELS.get(self.hass.config.language, POLICY_LABELS["en"])
        options = [
            SelectOptionDict(value=POLICY_AUTOMATIC, label=automatic),
            SelectOptionDict(value=POLICY_NONE, label=none),
        ]
        hub = self._hub()
        known = {p.key for p in hub.policies.all()} if hub is not None else set()
        if hub is not None:
            options += [SelectOptionDict(value=p.key, label=p.name) for p in hub.policies.all()]
        if current and current not in known and current not in (POLICY_AUTOMATIC, POLICY_NONE):
            shown = current[len(NAME_PREFIX) :] if current.startswith(NAME_PREFIX) else current
            options.append(SelectOptionDict(value=current, label=f"{shown} (missing)"))
        fields: dict[Any, Any] = {}
        for k, v in _RULE_SCHEMA.schema.items():
            if str(k) == "policy":
                continue
            fields[k] = v
            if str(k) == "icon":
                # Who sees the banner: an audience, as of the moment the banner appears (D-242).
                audiences = hub.resolver.audience_choices() if hub is not None else []
                fields[vol.Optional("audience")] = SelectSelector(
                    SelectSelectorConfig(
                        options=[SelectOptionDict(value=k2, label=n) for k2, n in audiences],
                        mode=SelectSelectorMode.DROPDOWN,
                        custom_value=True,
                    )
                )
        fields[vol.Optional("policy", default=POLICY_AUTOMATIC)] = SelectSelector(
            SelectSelectorConfig(
                options=options, mode=SelectSelectorMode.DROPDOWN, custom_value=True
            )
        )
        return vol.Schema(fields)

    def _with_policy_key(self, data: dict[str, Any]) -> dict[str, Any]:
        """The stored policy of a rule: nothing for automatic, `none`, or the policy's key."""
        value = str(data.get("policy") or "").strip()
        if not value or value.casefold() == POLICY_AUTOMATIC:
            data.pop("policy", None)
        elif value.casefold() == POLICY_NONE:
            data["policy"] = POLICY_NONE
        else:
            found = self._hub().policies.get(value) if self._hub() is not None else None
            data["policy"] = found.key if found is not None else value
        return data

    def _validate(self, user_input: dict[str, Any]) -> dict[str, str]:
        errors: dict[str, str] = {}
        template = (user_input.get("template") or "").strip()
        entity_id = user_input.get("entity_id")
        multi = is_multi({**user_input, "entity_pattern": _pattern(user_input)})
        if (entity_id or multi) and template:
            errors["template"] = "entity_and_template"
        elif template:
            try:
                Template(template, self.hass).ensure_valid()
            except TemplateError:
                errors["template"] = "template_invalid"
        elif entity_id and multi:
            errors["entity_id"] = "entity_and_filters"
        elif not entity_id and not multi:
            errors["entity_id"] = "entity_or_template_required"
        else:
            if entity_id and self.hass.states.get(entity_id) is None:
                errors["entity_id"] = "entity_not_found"
            operator = user_input.get("operator", DEFAULT_OPERATOR)
            if error := check_state(operator, _states(user_input)):
                errors["age" if operator == OLDER_THAN else "state"] = error
        message = user_input["message"].strip()
        if not message:
            errors["message"] = "message_required"
        elif len(message) > MAX_MESSAGE:
            errors["message"] = "message_too_long"
        else:
            try:
                Template(message, self.hass).ensure_valid()
            except TemplateError:
                errors["message"] = "message_template_invalid"
        if _for_seconds(user_input.get("for")) > MAX_FOR_SECONDS:
            errors["for"] = "for_too_long"
        if user_input.get("snoozable") and not user_input.get("dismissible"):
            errors["snoozable"] = "snoozable_needs_dismissible"
        if user_input.get("audience") and user_input.get("people"):
            errors["audience"] = "audience_or_people"
        elif (
            (audience := user_input.get("audience"))
            and (hub := self._hub()) is not None
            and hub.resolver.audience(audience) is None
        ):
            errors["audience"] = "audience_unknown"
        if image := (user_input.get("image") or "").strip():
            try:
                IMAGE(image)
            except vol.Invalid:
                errors["image"] = "image_invalid"
        for key, check in (("icon_url", IMAGE), ("color", COLOR), ("subtitle", SUBTITLE)):
            if value := (user_input.get(key) or "").strip():
                try:
                    check(value)
                except vol.Invalid:
                    errors[key] = f"{key}_invalid"
        for field, schema in (
            ("actions", ACTIONS_SCHEMA),
            ("tap_action", TAP_ACTION_SCHEMA),
            ("progress", PROGRESS),
        ):
            if user_input.get(field):
                try:
                    checked = schema(user_input[field])
                except vol.Invalid:
                    errors[field] = f"{field}_invalid"
                    continue
                dismisses = field == "actions" and any(button["dismiss"] for button in checked)
                if dismisses and not user_input.get("dismissible"):
                    errors[field] = "actions_dismiss_needs_dismissible"
        if len(user_input.get("title") or "") > MAX_TITLE:
            errors["title"] = "title_too_long"
        if policy := (user_input.get("policy") or "").strip():
            hub = self._hub()
            if (
                policy.casefold() not in (POLICY_NONE, POLICY_AUTOMATIC)
                and not policy.startswith(NAME_PREFIX)
                and hub is not None
                and hub.policies.get(policy) is None
            ):
                errors["policy"] = "policy_unknown"
        return errors
