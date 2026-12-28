import { describe, expect, it } from "vitest";
import { STRINGS, buttonsFor, colorOf } from "../../custom_components/heads_up/frontend/panel/summary.js";

describe("the messages of a summary", () => {
  it("offers the message's own buttons, then Acknowledge and Dismiss", () => {
    const item = { actions: [{ key: "open", label: "Open", destructive: false }], ack: true, dismissible: true };
    expect(buttonsFor(item).map((b) => b.payload.type)).toEqual(["heads_up/action", "heads_up/acknowledge", "heads_up/dismiss"]);
    expect(buttonsFor({})).toEqual([]);
  });

  it("uses only a safe color", () => {
    expect(colorOf({ color: "#f00" })).toBe("#f00");
    expect(colorOf({ color: "red;x:y", severity: "warning" })).toContain("--warning-color");
  });

  it("has every text in every language", () => {
    for (const table of Object.values(STRINGS)) expect(Object.keys(table)).toEqual(Object.keys(STRINGS.en));
  });
});
