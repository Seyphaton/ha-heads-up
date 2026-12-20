import { describe, expect, it } from "vitest";
import { NO_FILTER, filterMessages, hasFilter, STRINGS } from "../../custom_components/heads_up/frontend/panel/messages.js";

const list = [
  { id: "a", title: "Door open", message: "The front door is open", severity: "warning", source: "rule", active: true, ended: null, delivered_channels: ["banner", "push"], created_at: "2026-12-10T10:00:00", states: [] },
  { id: "b", title: "Leak", message: "Water in the cellar", severity: "critical", source: "action", active: false, ended: "2026-12-11T09:00:00", delivered_channels: ["banner"], created_at: "2026-12-11T08:00:00", states: [{ state: "acknowledged" }] },
  { id: "c", title: null, message: "Washer done", severity: "info", source: "action", active: false, ended: null, delivered_channels: [], created_at: "2026-12-12T23:30:00", states: [] },
];
const ids = (filter) => filterMessages(list, { ...NO_FILTER, ...filter }).map((m) => m.id);

describe("message log filters", () => {
  it("keeps everything without a filter", () => {
    expect(ids({})).toEqual(["a", "b", "c"]);
    expect(hasFilter(NO_FILTER)).toBe(false);
    expect(hasFilter({ ...NO_FILTER, text: "x" })).toBe(true);
  });

  it("searches title, text and ID without regard to case", () => {
    expect(ids({ text: "DOOR" })).toEqual(["a"]);
    expect(ids({ text: "cellar" })).toEqual(["b"]);
    expect(ids({ text: "c" })).toContain("c");
    expect(ids({ text: "  washer " })).toEqual(["c"]);
  });

  it("filters by severity, source, state and channel", () => {
    expect(ids({ severity: "critical" })).toEqual(["b"]);
    expect(ids({ source: "rule" })).toEqual(["a"]);
    expect(ids({ source: "call" })).toEqual(["b", "c"]);
    expect(ids({ state: "active" })).toEqual(["a"]);
    expect(ids({ state: "ended" })).toEqual(["b"]);
    expect(ids({ state: "acknowledged" })).toEqual(["b"]);
    expect(ids({ channel: "push" })).toEqual(["a"]);
    expect(ids({ channel: "banner" })).toEqual(["a", "b"]);
  });

  it("filters by day, both ends included", () => {
    expect(ids({ from: "2026-12-11" })).toEqual(["b", "c"]);
    expect(ids({ to: "2026-12-11" })).toEqual(["a", "b"]);
    expect(ids({ from: "2026-12-12", to: "2026-12-12" })).toEqual(["c"]);
    expect(ids({ from: "2026-12-13" })).toEqual([]);
  });

  it("combines the filters", () => {
    expect(ids({ source: "call", state: "ended" })).toEqual(["b"]);
    expect(ids({ text: "door", severity: "critical" })).toEqual([]);
  });

  it("has the same texts in every language", () => {
    const keys = Object.keys(STRINGS.en).sort();
    for (const language of ["de", "fr", "es"]) expect(Object.keys(STRINGS[language]).sort()).toEqual(keys);
  });
});
