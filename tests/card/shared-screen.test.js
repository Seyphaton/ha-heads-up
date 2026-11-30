import { describe, expect, it } from "vitest";

import { leftOut, STRINGS as AUD } from "../../custom_components/heads_up/frontend/panel/audiences.js";
import { homeEntities, isDefault, profileValues, setScreen, STRINGS, toProfileData } from "../../custom_components/heads_up/frontend/panel/recipients.js";

const profile = { person: "person.screen", devices: [], removed: [], primary: null, channels: ["banner", "push", "popup", "inbox"], mail_address: "", enabled: true, shared_screen: false, screen_zone: "", home_entity: "", zone_entities: {} };
const screen = { ...profile, channels: ["banner", "popup"], shared_screen: true };

describe("shared screens in the recipient editor", () => {
  it("keeps the values of a person as they were", () => {
    expect(profileValues(profile)).not.toHaveProperty("shared_screen");
  });

  it("stores a screen with its zone and never calls it the default", () => {
    const values = profileValues({ ...screen, screen_zone: "zone.work" });
    expect(isDefault(values)).toBe(false);
    expect(toProfileData("person.screen", values, false)).toEqual({ channels: ["banner", "popup"], shared_screen: true, screen_zone: "zone.work" });
  });

  it("stores no zone for a screen at home", () => {
    expect(toProfileData("person.screen", profileValues(screen), false)).toEqual({ channels: ["banner", "popup"], shared_screen: true });
  });

  it("gives untouched channels the choice of the type, both ways", () => {
    const on = setScreen(profileValues(profile), true);
    expect(on.channels).toEqual(["banner", "popup"]);
    expect(setScreen(on, false).channels).toEqual(["banner", "push", "popup", "inbox"]);
    expect(isDefault(setScreen(on, false))).toBe(true);
  });

  it("keeps channels that were chosen by hand", () => {
    expect(setScreen(profileValues({ ...profile, channels: ["push"] }), true).channels).toEqual(["push"]);
  });

  it("sends a fixed answer for Home in its own field", () => {
    const values = profileValues({ ...profile, home_entity: "never", zone_entities: { "zone.work": "always" } });
    expect(isDefault(values)).toBe(false);
    expect(toProfileData("person.screen", values, false)).toEqual({ channels: ["banner", "push", "popup", "inbox"], home_fixed: "never", zone_entities: { "zone.work": "always" } });
  });

  it("does not list a fixed answer as an entity", () => {
    expect(homeEntities({ states: { "input_boolean.a": {} } }, "always")).toEqual(["input_boolean.a"]);
  });

  it("has the new words in every language", () => {
    for (const lang of Object.values(STRINGS)) {
      for (const key of ["kind", "kind_person", "kind_screen", "kind_hint", "screen", "screen_zone", "screen_zone_hint", "place_always", "place_never"]) expect(lang[key]).toBeTruthy();
    }
    for (const lang of Object.values(AUD)) expect(lang.left_out_label && lang.left_out_hint).toBeTruthy();
  });
});

describe("who an audience leaves out", () => {
  it("names each person with the reason", () => {
    const audience = { left_out: [{ person: "person.anna", reason: "presence_unknown" }, { person: "person.gone", reason: "person_not_found" }] };
    expect(leftOut(audience, [{ id: "person.anna", name: "Anna" }], (code) => code.toUpperCase())).toEqual([
      { person: "person.anna", name: "Anna", reason: "PRESENCE_UNKNOWN" },
      { person: "person.gone", name: "person.gone", reason: "PERSON_NOT_FOUND" },
    ]);
  });

  it("is empty when nobody is left out", () => {
    expect(leftOut({}, [], (code) => code)).toEqual([]);
  });
});
