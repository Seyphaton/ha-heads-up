import { describe, expect, it } from "vitest";
import {
  blankValues,
  fromRule,
  OPERATORS,
  sentence,
  storedShape,
  STRINGS,
  toFlowData,
  unavailableNote,
  validate,
  watchesText,
} from "../../custom_components/heads_up/frontend/panel/rules.js";

const T = STRINGS.en;
const rule = {
  name: "Door",
  data: {
    entity_id: "binary_sensor.door",
    operator: "equals",
    state: ["on"],
    message: "Door open",
    severity: "warning",
    people: ["person.anna"],
    dismissible: true,
    snoozable: true,
    snooze_options: [900, 3600],
    for: 120,
    actions: [{ key: "ack", label: "Got it", dismiss: true }],
    enabled: false,
  },
};

describe("watch rule form", () => {
  it("passes snooze_custom only when it is on", () => {
    expect(fromRule(rule).snooze_custom).toBe(false);
    expect(toFlowData(fromRule(rule), rule)).not.toHaveProperty("snooze_custom");
    const on = { ...rule, data: { ...rule.data, snooze_custom: true } };
    expect(fromRule(on).snooze_custom).toBe(true);
    expect(toFlowData(fromRule(on), on).snooze_custom).toBe(true);
  });

  it("keeps the policy a rule names, sends none as a name and leaves an empty choice out", () => {
    expect(fromRule(rule).policy).toBe("");
    expect(fromRule({ ...rule, data: { ...rule.data, policy: "By hand" } }).policy).toBe("By hand");
    expect(toFlowData({ ...fromRule(rule), policy: "By hand" }, rule).policy).toBe("By hand");
    expect(toFlowData({ ...fromRule(rule), policy: "none" }, rule).policy).toBe("none");
    expect(toFlowData(fromRule(rule), rule)).not.toHaveProperty("policy");
  });

  it("has the policy texts in every language", () => {
    for (const [code, language] of Object.entries(STRINGS)) {
      for (const key of ["f_policy", "policy_all", "policy_none", "policy_hint"]) expect(language[key], `${code} ${key}`).toBeTruthy();
      expect(language.errors.policy_unknown, code).toBeTruthy();
    }
  });

  it("reads a stored rule into form values", () => {
    expect(fromRule(rule)).toMatchObject({
      name: "Door", kind: "entity", entity_id: "binary_sensor.door", state: "on", for_minutes: "2",
      snoozable: "on", snooze_minutes: ["15", "60"], enabled: false, dismissible: true, people: ["person.anna"],
    });
    expect(fromRule({ name: "T", data: { template: "{{ true }}", message: "x" } }).kind).toBe("template");
  });

  it("sends the flow input with the duration, minutes and the buttons", () => {
    const data = toFlowData(fromRule(rule), rule);
    expect(data).toMatchObject({
      name: "Door", entity_id: "binary_sensor.door", operator: "equals", state: ["on"], message: "Door open",
      for: { hours: 0, minutes: 2, seconds: 0 }, snoozable: true, snooze_options: ["15", "60"],
      actions: [{ key: "ack", label: "Got it", dismiss: true }], enabled: false,
    });
    expect(data.template).toBeUndefined();
  });

  it("sends only the template for a template rule and no value for empty operators", () => {
    const template = { ...blankValues(), name: "T", kind: "template", template: " {{ true }} ", message: "x", entity_id: "light.a" };
    expect(toFlowData(template)).toMatchObject({ template: "{{ true }}" });
    expect(toFlowData(template).entity_id).toBeUndefined();
    const empty = { ...blankValues(), name: "E", entity_id: "sensor.a", operator: "empty", state: "on", message: "x" };
    expect(toFlowData(empty).state).toBeUndefined();
  });

  it("stores what an unavailable entity counts as, only for an entity rule", () => {
    const values = { ...blankValues(), name: "A", entity_id: "light.a", message: "x", unavailable: "met" };
    expect(toFlowData(values).treat_unavailable_as).toBe("met");
    expect(fromRule({ name: "A", data: toFlowData(values) }).unavailable).toBe("met");
    expect(toFlowData({ ...values, kind: "template", template: "{{ true }}" }).treat_unavailable_as).toBeUndefined();
    expect(toFlowData({ ...values, unavailable: "" }).treat_unavailable_as).toBeUndefined();
  });

  it("notes in the list when an unavailable entity counts", () => {
    const t = { unavailable_short: "or unavailable" };
    expect(unavailableNote({ entity_id: "light.a", treat_unavailable_as: "met" }, t)).toBe(" (or unavailable)");
    expect(unavailableNote({ entity_id: "light.a" }, t)).toBe("");
    expect(unavailableNote({ template: "{{ true }}", treat_unavailable_as: "met" }, t)).toBe("");
  });

  it("leaves unset optional fields out", () => {
    const data = toFlowData({ ...blankValues(), name: "A", entity_id: "light.a", message: "x" });
    for (const key of ["title", "icon", "image", "color", "icon_url", "subtitle", "progress", "attribute", "for", "dismiss_scope", "snoozable", "snooze_scope", "snooze_options", "actions"]) {
      expect(data[key], key).toBeUndefined();
    }
  });

  it("sends the push appearance fields trimmed and reads them back", () => {
    const values = { ...blankValues(), name: "A", entity_id: "light.a", message: "x", color: " #03a9f4 ", icon_url: "/local/a.png", subtitle: " Front " };
    const data = toFlowData(values);
    expect(data).toMatchObject({ color: "#03a9f4", icon_url: "/local/a.png", subtitle: "Front" });
    expect(fromRule({ name: "A", data })).toMatchObject({ color: "#03a9f4", icon_url: "/local/a.png", subtitle: "Front" });
  });

  it("sends the progress bar as one object and reads it back", () => {
    const values = { ...blankValues(), name: "A", entity_id: "light.a", message: "x", progress_entity: " sensor.p ", progress_min: "10", progress_max: "", progress_interval: "20" };
    const data = toFlowData(values);
    expect(data.progress).toEqual({ entity_id: "sensor.p", min: 10, interval: 20 });
    expect(fromRule({ name: "A", data })).toMatchObject({ progress_entity: "sensor.p", progress_min: "10", progress_max: "", progress_interval: "20" });
    expect(toFlowData({ ...values, progress_entity: "" }).progress).toBeUndefined();
  });

  it("writes the rule in its stored shape for the YAML editor and reads it back", () => {
    const values = {
      ...fromRule(rule),
      color: "#03a9f4", progress_entity: "sensor.p", progress_max: "80", for_minutes: "2",
      snooze_minutes: ["15", "60"], actions: [{ key: "ok", label: "Got it", dismiss: true }], tap_action: { action: "url", url_path: "https://a.b" },
    };
    const stored = storedShape(values);
    expect(stored.for).toBe(120);
    expect(stored.snooze_options).toEqual([900, 3600]);
    const { name, ...rest } = stored;
    const back = fromRule({ name, data: rest });
    for (const key of ["name", "kind", "entity_id", "operator", "state", "for_minutes", "message", "color", "progress_entity", "progress_max", "snooze_minutes", "actions", "tap_action", "enabled"]) {
      expect(back[key], key).toEqual(values[key]);
    }
    expect(storedShape(blankValues()).for).toBeUndefined();
  });

  it("checks name, message and condition before saving", () => {
    expect(validate(blankValues(), [], null)).toEqual({ name: "name_required", message: "message_required", entity_id: "entity_or_template_required" });
    const ok = { ...blankValues(), name: "Door", entity_id: "light.a", message: "x" };
    expect(validate(ok, ["door"], null)).toEqual({ name: "name_exists" });
    expect(validate(ok, ["Door"], "Door")).toEqual({});
  });

  it("words the rule", () => {
    expect(watchesText(rule.data, T)).toBe("watches binary_sensor.door equals on");
    expect(watchesText({ template: "{{ x }}" }, T)).toBe("watches a template");
    expect(watchesText({ entity_id: "sensor.a", operator: "empty" }, T)).toBe("watches sensor.a is empty");
    expect(sentence(fromRule(rule), T)).toBe("Shows “Door open” (Warning) while binary_sensor.door equals on. The condition must hold for 2 min first.");
  });

  it("has the same keys and placeholders in every language", () => {
    const holders = (v) => (String(v).match(/\{[a-z]+\}/g) || []).sort();
    const keys = Object.keys(STRINGS.en).sort();
    for (const [code, language] of Object.entries(STRINGS)) {
      expect(Object.keys(language).sort(), code).toEqual(keys);
      for (const key of keys.filter((k) => typeof STRINGS.en[k] === "string")) expect(holders(language[key]), `${code}.${key}`).toEqual(holders(STRINGS.en[key]));
      expect(Object.keys(language.operators).sort(), code).toEqual([...OPERATORS].sort());
      expect(Object.keys(language.errors).sort(), code).toEqual(Object.keys(STRINGS.en.errors).sort());
    }
  });

  it("reads who sees a rule: an audience, chosen people or everyone", () => {
    expect(fromRule({ name: "A", data: { audience: "parents" } })).toMatchObject({ who: "audience", audience: "parents" });
    expect(fromRule(rule).who).toBe("people");
    expect(fromRule({ name: "B", data: {} }).who).toBe("everyone");
  });

  it("sends an audience without people, and people only when chosen people is picked", () => {
    const base = { ...blankValues(), name: "W", entity_id: "binary_sensor.w", message: "Open", people: ["person.anna"] };
    const audience = toFlowData({ ...base, who: "audience", audience: "parents" });
    expect(audience.audience).toBe("parents");
    expect(audience.people).toEqual([]);
    expect(toFlowData({ ...base, who: "everyone" })).toMatchObject({ people: [] });
    expect(toFlowData({ ...base, who: "everyone" }).audience).toBeUndefined();
    expect(toFlowData({ ...base, who: "people" }).people).toEqual(["person.anna"]);
  });

  it("has the table and dialog texts in every language", () => {
    const keys = ["col_rule", "col_watches", "col_shows", "f_who", "who_everyone", "who_people", "who_hint", "d_when", "d_who", "d_dismiss", "turn_off", "turn_on", "unsaved_confirm"];
    for (const [code, language] of Object.entries(STRINGS)) for (const key of keys) expect(language[key], `${code} ${key}`).toBeTruthy();
  });
});

describe("a rule for several entities", () => {
  const several = {
    name: "Low",
    data: { entity_pattern: "sensor.*_battery", areas: ["hall"], operator: "below", state: ["15"], message: "{name} low", severity: "warning" },
  };

  it("reads and writes its filters without an entity", () => {
    const values = fromRule(several);
    expect(values.kind).toBe("several");
    const data = toFlowData(values, several);
    expect(data).toMatchObject({ entity_pattern: "sensor.*_battery", areas: ["hall"], state: ["15"] });
    expect(data).not.toHaveProperty("entity_id");
    expect(data).not.toHaveProperty("labels");
  });

  it("needs at least one filter", () => {
    const values = { ...blankValues(), name: "n", message: "m", kind: "several", exclude: "sensor.a" };
    expect(validate(values, [], undefined)).toEqual({ entity_pattern: "filter_required" });
  });

  it("is listed by its pattern", () => {
    expect(watchesText(several.data, T)).toBe("watches sensor.*_battery below 15");
  });

  it("stores a summary, and nothing for one banner each", () => {
    const summary = { ...several, data: { ...several.data, show: "summary" } };
    expect(fromRule(summary).show).toBe("summary");
    expect(toFlowData(fromRule(summary), summary).show).toBe("summary");
    expect(fromRule(several).show).toBe("each");
    expect(toFlowData(fromRule(several), several)).not.toHaveProperty("show");
  });

  it("says in words that it shows one summary", () => {
    const values = { ...fromRule(several), show: "summary" };
    expect(sentence(values, T)).toContain("one summary");
    expect(sentence({ ...values, show: "each" }, T)).not.toContain("one summary");
  });
});

describe("is older than", () => {
  const old = { name: "Silent", data: { entity_id: "sensor.seen", operator: "older_than", state: ["86400"], message: "m" } };

  it("shows the age with its unit", () => {
    const values = fromRule(old);
    expect([values.age, values.age_unit, values.state]).toEqual(["24", "hours", ""]);
    expect(watchesText(old.data, T)).toBe("watches sensor.seen is older than 24 hours");
  });

  it("gives the flow a duration and the YAML editor seconds", () => {
    expect(toFlowData(fromRule(old), old).age).toEqual({ seconds: 86400 });
    expect(storedShape(fromRule(old)).state).toEqual(["86400"]);
    expect(storedShape(fromRule(old))).not.toHaveProperty("age");
  });

  it("rejects an age under one minute", () => {
    const values = { ...fromRule(old), age: "0.5", age_unit: "minutes" };
    expect(validate(values, [], "Silent")).toEqual({ age: "age_invalid" });
  });
});
