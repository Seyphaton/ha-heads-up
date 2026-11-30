import { describe, expect, it } from "vitest";

import { blankValues, destinationText, fromChannel, STRINGS, testPersons, toFlowData, validate } from "../../custom_components/heads_up/frontend/panel/custom_channels.js";
import { channelState, filledTargets, isDefault, ownChoice, ownValue, personChannels, profileValues, toProfileData } from "../../custom_components/heads_up/frontend/panel/recipients.js";
import * as testSend from "../../custom_components/heads_up/frontend/panel/test_send.js";
import * as policies from "../../custom_components/heads_up/frontend/panel/policies.js";
import { channelLabel, composeChannels, timelineText } from "../../custom_components/heads_up/frontend/heads-up-inbox-card.js";

const value = { ...blankValues(), name: "Chat", target_mode: "person_value", service: "family" };
const own = { ...blankValues(), name: "App", target_mode: "person_target" };
const profile = { devices: [], removed: [], channels: ["banner", "push", "popup", "inbox"], enabled: true };

describe("channel form per person", () => {
  it("sends no destination of its own for each person's own", () => {
    expect(toFlowData({ ...own, entity_id: "notify.x", service: "y", target: "1" }, true)).toEqual({ name: "App", target_mode: "person_target", quiet: "send", per_minute: 10 });
  });

  it("sends the shared action and data for a value per person", () => {
    expect(toFlowData({ ...value, target: "1", data: '{"a": 1}' }, true)).toEqual({ name: "Chat", target_mode: "person_value", target_kind: "service", service: "family", service_data: { a: 1 }, quiet: "send", per_minute: 10 });
  });

  it("keeps the mode out of an edit and reads it back", () => {
    const values = fromChannel({ name: "Chat", data: { channel_id: "custom_chat", target_mode: "person_value", service: "family" } });
    expect(values.target_mode).toBe("person_value");
    expect(toFlowData(values, false).target_mode).toBeUndefined();
  });

  it("allows the person placeholders only with a destination each", () => {
    expect(validate({ ...value, message: "{person} {person_id}" }, true)).toEqual([]);
    expect(validate({ ...own, title: "{person}" }, true)).toEqual([]);
    expect(validate({ ...blankValues(), name: "T", entity_id: "notify.t", title: "{person}" }, true)).toEqual(["custom_template_placeholder"]);
    expect(validate({ ...value, service: "" }, true)).toEqual(["notify_service_required"]);
  });

  it("says where it sends and who can be tested", () => {
    const channel = { channel_id: "custom_chat", mode: "person_value", destination: "notify.family" };
    expect(destinationText(channel, STRINGS.en)).toBe("notify.family · a value per person");
    expect(destinationText({ mode: "person_target", destination: "" }, STRINGS.en)).toBe(STRINGS.en.own_each);
    expect(testPersons(channel, [{ person: "person.a", name: "A", custom_targets: { custom_chat: { values: ["1"] } } }, { person: "person.b", name: "B" }])).toEqual([{ value: "person.a", label: "A" }]);
  });
});

describe("recipient destinations", () => {
  it("stores only what is filled, trimmed", () => {
    expect(filledTargets({ custom_b: { values: [" 1", " "] }, custom_a: { service: "x" }, custom_c: {}, custom_d: { values: [""] } })).toEqual({ custom_a: { service: "x" }, custom_b: { values: ["1"] } });
  });

  it("writes a choice of the list and reads it back", () => {
    for (const stored of [{ entity_id: "notify.a" }, { service: "family" }]) expect(ownValue(ownChoice(stored))).toEqual(stored);
    expect(ownValue("")).toEqual({});
  });

  it("keeps the own channels and destinations of a profile", () => {
    const values = profileValues({ ...profile, channels: ["inbox", "custom_chat"], custom_targets: { custom_chat: { values: ["1"] } } });
    expect(toProfileData("person.a", values, false)).toEqual({ channels: ["inbox", "custom_chat"], custom_targets: { custom_chat: { values: ["1"] } } });
    expect(isDefault(values)).toBe(false);
    expect(isDefault(profileValues(profile))).toBe(true);
    expect(isDefault({ ...profileValues(profile), custom_targets: { custom_chat: { values: ["1"] } } })).toBe(false);
  });

  it("warns about an accepted channel without a destination", () => {
    const p = { channels: ["custom_chat"], custom_targets: {} };
    expect(channelState(p, "custom_chat")).toEqual({ channel: "custom_chat", state: "on", warn: "destination" });
    expect(channelState(p, "custom_other").state).toBe("off");
  });

  it("lists only the channels with a destination per person", () => {
    const data = { custom_channels: [{ channel_id: "custom_a", mode: "fixed" }, { channel_id: "custom_b", mode: "person_value" }] };
    expect(personChannels(data).map((c) => c.channel_id)).toEqual(["custom_b"]);
  });
});

describe("calls and policies", () => {
  const ids = { personal: ["custom_chat"] };

  it("gives a channel per person the recipients of the call", () => {
    const values = { ...testSend.blankValues(), message: "x", channels: ["custom_chat", "custom_tv"], custom_chat_recipients: ["person.a"] };
    expect(testSend.validate({ ...values, custom_chat_recipients: [] }, ids.personal)).toEqual([{ code: "target_required", channel: "custom_chat" }]);
    const call = testSend.buildCall(values, ids);
    expect(call.recipients).toEqual(["person.a"]);
    expect(testSend.fromCall(call, ids).custom_chat_recipients).toEqual(["person.a"]);
  });

  it("needs a target for it in a policy that names it", () => {
    const values = { ...policies.blankValues("deliver"), name: "N", channels: ["custom_chat"] };
    expect(policies.validate(values, [], "", ["custom_chat"])).toEqual({ custom_chat_target: "target_exclusive" });
    const filled = { ...values, custom_chat_recipients: ["person.a"] };
    expect(policies.toFlowData(filled, ["custom_chat"]).custom_chat_recipients).toEqual(["person.a"]);
  });

  it("stores a Presence choice that leaves a channel per person out", () => {
    const values = { ...policies.blankValues("presence"), name: "N", channels: ["push", "popup", "mail", "inbox"] };
    expect(policies.toFlowData(values, []).channels).toBeUndefined();
    expect(policies.toFlowData(values, ["custom_chat"]).channels).toEqual(["push", "popup", "mail", "inbox"]);
    expect(policies.toFlowData({ ...values, channels: [...values.channels, "custom_chat"] }, ["custom_chat"]).channels).toBeUndefined();
  });
});

describe("the inbox card", () => {
  it("offers the custom channels somebody can receive", () => {
    expect(composeChannels(false, [{ id: "custom_chat", name: "Chat" }])).toEqual(["inbox", "push", "popup", "custom_chat"]);
    expect(composeChannels(true, undefined)).toEqual(["inbox", "push", "popup", "mail"]);
  });

  it("calls a custom channel by its name", () => {
    expect(channelLabel("custom_chat", { push: "Push" }, { custom_chat: "Chat" })).toBe("Chat");
    expect(channelLabel("custom_gone", { push: "Push" }, {})).toBe("custom_gone");
    const line = timelineText({ kind: "delivered", channel: "custom_chat" }, { timeline: { delivered: "Delivered" }, channels: {}, with_channel: "{what} · {channel}" }, { custom_chat: "Chat" });
    expect(line).toContain("Chat");
  });
});
