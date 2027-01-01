import { describe, expect, it } from "vitest";
import { STRINGS, statusText, summaryFromUrl } from "../../custom_components/heads_up/frontend/panel/mine.js";
import { isAdmin, userPage } from "../../custom_components/heads_up/frontend/heads-up-panel.js";

describe("the panel of a user who is no administrator", () => {
  it("has two pages only", () => {
    expect(isAdmin({ user: { is_admin: false } })).toBe(false);
    expect([userPage("messages"), userPage("test"), userPage("recipients")]).toEqual(["messages", "status", "status"]);
  });

  it("opens a summary from the address and words the status", () => {
    expect(summaryFromUrl("?message=hu_sum_1")).toBe("hu_sum_1");
    expect(statusText(0, STRINGS.en)).toBe("No open warnings.");
    expect(statusText(3, STRINGS.en)).toBe("3 open warnings");
  });

  it("has every text in every language", () => {
    for (const table of Object.values(STRINGS)) expect(Object.keys(table)).toEqual(Object.keys(STRINGS.en));
  });
});
