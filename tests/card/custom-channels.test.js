import { describe, expect, it } from "vitest";

import { blankValues, fromChannel, parseData, storedYaml, STRINGS, toFlowData, validate } from "../../custom_components/heads_up/frontend/panel/custom_channels.js";
import { channelName, elementName, shortName, withChannels } from "../../custom_components/heads_up/frontend/heads-up-panel.js";
import { groupEntries } from "../../custom_components/heads_up/frontend/panel/messages.js";
import { shownData } from "../../custom_components/heads_up/frontend/panel/ui.js";
import * as testSend from "../../custom_components/heads_up/frontend/panel/test_send.js";

const entity = { ...blankValues(), name: "TV", entity_id: "notify.tv" };
const action = { ...blankValues(), name: "Chat", target_kind: "service", service: "family" };

describe("channel form", () => {
  it("sends only the fields of the chosen kind", () => {
    expect(toFlowData({ ...entity, service: "family", target: "1", data: "{}" }, true)).toEqual({ name: "TV", target_mode: "fixed", target_kind: "entity", entity_id: "notify.tv", quiet: "send", per_minute: 10 });
    expect(toFlowData({ ...action, target: " 1, 2 ,", data: '{"silent": true}', title: " {title} " }, true)).toEqual({
      name: "Chat", target_mode: "fixed", target_kind: "service", service: "family", service_target: ["1", "2"], service_data: { silent: true }, title: "{title}", quiet: "send", per_minute: 10,
    });
  });

  it("sends the ID only for a new channel", () => {
    expect(toFlowData({ ...entity, channel_id: "custom_tv" }, true).channel_id).toBe("custom_tv");
    expect(toFlowData({ ...entity, channel_id: "custom_tv" }, false).channel_id).toBeUndefined();
  });

  it("reads a stored channel back as it saves it", () => {
    const data = { channel_id: "custom_chat", target_mode: "fixed", target_kind: "service", service: "family", service_target: ["1"], service_data: { a: 1 }, message: "{message}", quiet: "skip", per_minute: 3 };
    const values = fromChannel({ name: "Chat", data });
    expect(toFlowData(values, false)).toEqual({ name: "Chat", target_kind: "service", service: "family", service_target: ["1"], service_data: { a: 1 }, message: "{message}", quiet: "skip", per_minute: 3 });
  });

  it("leaves the ID out of the stored settings, and takes it without the prefix", () => {
    expect(storedYaml({ name: "TV", data: { channel_id: "custom_tv", quiet: "send" } })).toEqual({ name: "TV", quiet: "send" });
    expect(validate({ ...entity, channel_id: "living_room" }, true)).toEqual([]);
    for (const language of Object.values(STRINGS)) {
      expect([language.id, language.id_hint, language.errors.channel_id_invalid].join(" ")).not.toContain("custom_");
    }
  });

  it("accepts extra data only as an object", () => {
    expect(parseData(" ")).toBeUndefined();
    expect(parseData("[1]")).toBeNull();
    expect(parseData("{x")).toBeNull();
  });

  it("names the problems with the codes of the server", () => {
    expect(validate(entity, true)).toEqual([]);
    expect(validate(blankValues(), true)).toEqual(["name_required", "notify_entity_required"]);
    expect(validate({ ...action, service: "", data: "x" }, true)).toEqual(["notify_service_required", "service_data_not_mapping"]);
    expect(validate({ ...entity, channel_id: "My TV" }, true)).toEqual(["channel_id_invalid"]);
    expect(validate({ ...entity, channel_id: "tv", message: "{person}", per_minute: 0 }, true)).toEqual(["custom_template_placeholder", "per_minute_range"]);
  });

  it("has the same texts in every language", () => {
    const keys = (table) => Object.entries(table).flatMap(([k, v]) => (typeof v === "object" ? Object.keys(v).map((n) => `${k}.${n}`) : [k])).sort();
    for (const language of ["de", "fr", "es"]) expect(keys(STRINGS[language])).toEqual(keys(STRINGS.en));
  });
});

describe("channel names and lists", () => {
  it("adds the names to both tables that name channels", () => {
    const out = withChannels({ channel: { push: "Push" }, channel_names: {}, other: 1 }, { custom_tv: "TV" });
    expect(out.channel).toEqual({ push: "Push", custom_tv: "TV" });
    expect(out.channel_names).toEqual({ custom_tv: "TV" });
    expect(out.other).toBe(1);
  });

  it("never shows the prefix of an ID, also for a channel without a name", () => {
    const out = withChannels({ channel: { push: "Push" } }, { custom_tv: "TV" });
    expect(channelName("custom_gone_one", out)).toBe("gone_one");
    expect(channelName("custom_tv", out)).toBe("TV");
    expect(channelName("push", out)).toBe("Push");
    expect(out.channel.unknown).toBeUndefined();
    expect(shortName("custom_a")).toBe("a");
  });

  it("shows stored data with the channels' short names", () => {
    expect(shownData({ channels: ["push", "custom_tv"], targets: { custom_tv: { recipients: ["person.a"] }, push: {} }, type: "deliver" })).toEqual({
      channels: ["push", "tv"], targets: { tv: { recipients: ["person.a"] }, push: {} }, type: "deliver",
    });
  });

  it("names the panel element after the version of its files", () => {
    expect(elementName("https://x/heads_up/heads-up-panel.js?v=3.1.0-beta.2-ab12cd34")).toBe("heads-up-panel-ab12cd34");
    expect(elementName("file:///heads-up-panel.js")).toBe("heads-up-panel");
  });

  it("groups the log of a channel of the user's own like any channel", () => {
    const entry = { time: "2026-11-29T10:00:00Z", channel: "custom_tv", result: "sent", reason: null, recipient: null };
    expect(groupEntries([entry], (v) => v, {})[0].channel).toBe("custom_tv");
  });

  it("writes a call without a target for it", () => {
    const values = { ...testSend.blankValues(), message: "x", channels: ["push", "custom_tv"], push_recipients: ["person.anna"] };
    expect(testSend.validate(values)).toEqual([]);
    const call = testSend.buildCall(values);
    expect(call.recipients).toEqual(["person.anna"]);
    expect(call.to).toBeUndefined();
    expect(testSend.fromCall(call).channels).toEqual(["push", "custom_tv"]);
    expect(testSend.behaviourUnused(["custom_tv"])).toBe("behaviour_none");
  });
});
