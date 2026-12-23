import { describe, expect, it } from "vitest";
import { runFlow } from "../../custom_components/heads_up/frontend/panel/ui.js";

// A fake Home Assistant: the first call starts the flow, the second sends the data.
function fakeHass(send) {
  const calls = [];
  return {
    calls,
    callApi: async (method, path, body) => {
      calls.push(`${method} ${path}`);
      if (method === "POST" && path.endsWith("/flow")) return { flow_id: "f1" };
      if (method === "POST") return send(body);
      return {};
    },
  };
}

describe("saving through a flow", () => {
  it("is ok when the flow creates the entry", async () => {
    const hass = fakeHass(() => ({ type: "create_entry" }));
    expect(await runFlow(hass, "e", "rule", undefined, {})).toEqual({ ok: true, errors: {} });
  });

  it("returns the errors of the form and cancels the flow", async () => {
    const hass = fakeHass(() => ({ type: "form", errors: { state: "state_invalid" } }));
    expect(await runFlow(hass, "e", "rule", undefined, {})).toEqual({ ok: false, errors: { state: "state_invalid" } });
    expect(hass.calls.at(-1)).toMatch(/^DELETE /);
  });

  it("gives the reason Home Assistant sends when it refuses the data", async () => {
    const hass = fakeHass(() => {
      throw { body: { message: "extra keys not allowed @ data['show']" } };
    });
    const result = await runFlow(hass, "e", "rule", undefined, {});
    expect(result.ok).toBe(false);
    expect(result.errors).toEqual({ base: "flow_failed", reason: "extra keys not allowed @ data['show']" });
  });

  it("keeps the general text when there is no reason", async () => {
    const hass = fakeHass(() => {
      throw {};
    });
    expect((await runFlow(hass, "e", "rule", undefined, {})).errors).toEqual({ base: "flow_failed" });
  });
});
