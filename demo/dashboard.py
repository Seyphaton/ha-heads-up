"""Areas, policies, speaker group and the dashboard. Safe to run again."""
import asyncio, json
import aiohttp
from ha import HA

CARD = {"type": "custom:heads-up-card", "show_time": True, "show_severity": True, "empty_message": "No messages", "grid_options": {"columns": 12}}
T = lambda e, n, **k: {"type": "tile", "entity": e, "name": n, "grid_options": {"columns": 6}, **k}
H = lambda t, i: {"type": "heading", "heading": t, "icon": i}
HOUSE = {
    "title": "Home",
    "views": [{
        "title": "Home", "path": "home", "type": "sections", "max_columns": 3,
        "sections": [
            {"type": "grid", "cards": [
                H("Messages", "mdi:bell-outline"), CARD,
                H("Basement", "mdi:home-floor-negative-1"),
                T("binary_sensor.basement_leak", "Leak sensor"), T("sensor.basement_humidity", "Humidity"),
                {"type": "picture-entity", "entity": "binary_sensor.basement_leak", "show_name": False, "show_state": False, "image": "/local/basement_dry.jpg", "state_image": {"on": "/local/basement_wet.jpg", "off": "/local/basement_dry.jpg"}, "grid_options": {"columns": 12, "rows": "auto"}},
            ]},
            {"type": "grid", "cards": [
                H("Climate", "mdi:thermostat"),
                {"type": "thermostat", "entity": "climate.heating", "name": "Heating", "grid_options": {"columns": 12, "rows": 5}},
                T("sensor.living_room_temperature", "Living room"), T("sensor.bedroom_temperature", "Bedroom"),
                T("media_player.kitchen_speaker", "Kitchen speaker"), T("media_player.hallway_speaker", "Hallway speaker"),
            ]},
            {"type": "grid", "cards": [
                H("Lights", "mdi:lightbulb-group-outline"),
                T("light.living_room", "Living room", features=[{"type": "light-brightness"}]), T("light.kitchen", "Kitchen", features=[{"type": "light-brightness"}]),
                T("light.hallway", "Hallway"), T("light.porch", "Porch"),
                H("Doors and windows", "mdi:door"),
                T("lock.front_door", "Front door"), T("binary_sensor.back_door", "Back door"),
                T("cover.garage_door", "Garage"), T("binary_sensor.kitchen_window", "Window"),
                H("People", "mdi:account-group-outline"),
                T("person.mia", "Mia"), T("person.ben", "Ben"),
            ]},
        ]},
        {"title": "Show", "path": "show", "type": "sections", "max_columns": 1, "sections": [{"type": "grid", "cards": [CARD]}]},
        {"title": "Inbox", "path": "inbox", "type": "sections", "max_columns": 1, "sections": [{"type": "grid", "cards": [{"type": "custom:heads-up-inbox-card", "grid_options": {"columns": 12}}]}]},
    ],
}


MSG = "Sensor in the basement reports water."
def phone(who, n):
    return {"alias": f"Notify {who}", "action": f"notify.mobile_app_{n}", "data": {"title": "Water leak", "message": MSG, "data": {"tag": "leak"}}}
MIA, BEN = ("Mia's iPhone", "mia_s_iphone"), ("Ben's Pixel", "ben_s_pixel")
SAY = {"alias": "Say it in the kitchen", "action": "tts.speak", "target": {"entity_id": "tts.home_voice"}, "data": {"media_player_entity_id": "media_player.kitchen_speaker", "message": MSG}}
HAND = [phone(*MIA), phone(*BEN), SAY, {"alias": "Wait 5 minutes", "delay": {"minutes": 5}},
        {"alias": "Still wet? Repeat everything", "repeat": {"while": [{"condition": "state", "entity_id": "binary_sensor.basement_leak", "state": "on"}],
         "sequence": [phone(*MIA), phone(*BEN), SAY, {"alias": "Wait 10 minutes", "delay": {"minutes": 10}}]}},
        {"alias": "Clear Mia's iPhone", "action": "notify.mobile_app_mia_s_iphone", "data": {"message": "clear_notification", "data": {"tag": "leak"}}},
        {"alias": "Clear Ben's Pixel", "action": "notify.mobile_app_ben_s_pixel", "data": {"message": "clear_notification", "data": {"tag": "leak"}}}]


async def main():
    async with aiohttp.ClientSession() as s:
        ha = await HA.login(s, "mia")
        eid = next(e["entry_id"] for e in await ha.call("config_entries/get", domain="heads_up"))
        dash = await ha.call("lovelace/dashboards/list")
        if not any(d["url_path"] == "my-home" for d in dash):
            await ha.call("lovelace/dashboards/create", url_path="my-home", title="Home", icon="mdi:home", mode="storage", show_in_sidebar=True, require_admin=False)
        await ha.call("lovelace/config/save", url_path="my-home", config=HOUSE)
        for key in ("default_panel",):
            try: await ha.call("frontend/set_system_data", key="core", value={"default_panel": "my-home"})
            except RuntimeError as e: print(e)
        for sub in await ha.call("config_entries/subentries/list", entry_id=eid):
            await ha.call("config_entries/subentries/delete", entry_id=eid, subentry_id=sub["subentry_id"])
        everyone = "Everyone"
        policies = [
            {"name": "Leak: nobody reacts", "type": "escalation", "severities": ["critical"], "tags": ["water"], "after_minutes": 5,
             "channels": ["speak", "push", "popup"], "speak_recipients": ["media_player.kitchen_speaker"],
             "push_audience": "Not home", "popup_audience": "Not home"},
            {"name": "Quiet at night", "type": "quiet_hours", "from_time": "22:00:00", "to_time": "07:00:00", "action": "quiet"},
            {"name": "Wait until home", "type": "presence", "severities": ["passive"]},
            {"name": "Leak reminder", "type": "reminder", "severities": ["critical"], "tags": ["water"], "every_minutes": 10, "max_count": 3, "channels": ["push"]},
        ]
        for p in policies:
            r = await ha.flow([eid, "policy"], p, sub=True)
            print(p["name"], r["type"], r.get("errors"))
            if r["type"] == "form":
                r = await ha.post(f"config/config_entries/subentries/flow/{r['flow_id']}", p); print("  again", r["type"], r.get("errors"))
        r = await ha.flow([eid, "recipient_profile"], {"person": "person.kitchen_tablet", "shared_screen": True, "channels": ["banner"]}, sub=True)
        print("tablet", r["type"], r.get("errors"))
        await ha.call("heads_up/settings_set", presence_debounce_seconds=0)
        await ha.call("heads_up/channels_set", speak_tts_entity="tts.home_voice")
        await ha.call("heads_up/channels_set", popup_styles={"passive": "card", "info": "card", "warning": "modal", "critical": "modal"})
        autos = [
            {"id": "leak_by_hand", "alias": "Water leak alert", "triggers": [{"trigger": "state", "entity_id": "binary_sensor.basement_leak", "to": "on"}],
             "actions": HAND},
            {"id": "one_phone", "alias": "Water leak alert", "triggers": [{"trigger": "state", "entity_id": "binary_sensor.basement_leak", "to": "on"}], "actions": [phone(*BEN)]},
        ] + [{"id": i, "alias": n, "triggers": [{"trigger": "state", "entity_id": e, "to": "on"}], "actions": HAND} for i, n, e in (
            ("copy_door", "Back door alert", "binary_sensor.back_door"), ("copy_window", "Window alert", "binary_sensor.kitchen_window"), ("copy_washer", "Washer done", "binary_sensor.washer"))]
        await ha.call("heads_up/welcome_apply", items=[])
        for a in autos:
            await ha.post(f"config/automation/config/{a['id']}", {k: v for k, v in a.items() if k != "id"})
        await asyncio.sleep(1)
        await ha.service("automation.turn_off", {"entity_id": "all"})
        await ha.call("heads_up/settings_set", quick_snooze_minutes=15)

asyncio.run(main())
