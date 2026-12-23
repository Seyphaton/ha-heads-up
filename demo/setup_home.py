"""Build the demo home from an empty config: users, phones, areas, Heads Up, policies, dashboard."""
import asyncio, json, secrets
import aiohttp
from ha import BASE, CLIENT, CREDS, HA


async def main():
    async with aiohttp.ClientSession() as s:
        creds = {u: {"password": secrets.token_urlsafe(12)} for u in ("mia", "ben", "tablet")}
        r = await s.post(f"{BASE}/api/onboarding/users", json={"client_id": CLIENT, "name": "Mia", "username": "mia", "password": creds["mia"]["password"], "language": "en"})
        r.raise_for_status()
        ha = await HA.code(s, (await r.json())["auth_code"])
        CREDS.write_text(json.dumps(creds)); CREDS.chmod(0o600)
        for step, body in (("core_config", {}), ("analytics", {}), ("integration", {"client_id": CLIENT, "redirect_uri": f"{BASE}/?auth_callback=1"})):
            r = await s.post(f"{BASE}/api/onboarding/{step}", json=body, headers=ha.h); print(step, r.status)
        ids = {}
        for u in await ha.call("config/auth/list"):
            if u["name"] == "Mia": ids["mia"] = u["id"]
        for name, key, group in (("Ben", "ben", "system-users"), ("Kitchen tablet", "tablet", "system-users")):
            u = await ha.call("config/auth/create", name=name, group_ids=[group]); ids[key] = u["user"]["id"]
            await ha.call("config/auth_provider/homeassistant/create", user_id=ids[key], username=key, password=creds[key]["password"])
        # Phones through Home Assistant's own registration endpoint; push goes to the local view.
        phones = {}
        for user, dev, make, model, osname in (("mia", "Mia's iPhone", "Apple", "iPhone", "iOS"), ("ben", "Ben's Pixel", "Google", "Pixel", "Android")):
            me = await HA.login(s, user)
            r = await me.post("mobile_app/registrations", {"app_id": "demo", "app_name": "Home Assistant", "app_version": "2026.11", "device_name": dev, "manufacturer": make, "model": model, "device_id": f"demo-{user}", "os_name": osname, "os_version": "26" if make == "Apple" else "16", "supports_encryption": False,
                "app_data": {"push_token": f"demo-{user}", "push_url": "http://127.0.0.1:8123/api/demo_push"}})
            phones[user] = r["webhook_id"]
        creds["_webhooks"] = phones; CREDS.write_text(json.dumps(creds))
        await asyncio.sleep(2)
        for user in ("mia", "ben"):
            r = await s.post(f"{BASE}/api/webhook/{phones[user]}", json={"type": "update_location", "data": {"location_name": "home", "gps_accuracy": 10}}); print("location", user, r.status)
        ents = await ha.call("config/entity_registry/list")
        trackers = {("mia" if "mia" in e["entity_id"] else "ben"): e["entity_id"] for e in ents if e["entity_id"].startswith("device_tracker.")}
        print(trackers)
        have = {p["user_id"]: p for p in (await ha.call("person/list"))["storage"]}
        for key, name in (("mia", "Mia"), ("ben", "Ben"), ("tablet", "Kitchen tablet")):
            data = {"name": name, "user_id": ids[key], "device_trackers": [trackers[key]] if key in trackers else []}
            if ids[key] in have: await ha.call("person/update", person_id=have[ids[key]]["id"], **data)
            else: await ha.call("person/create", **data)
        r = await ha.flow("heads_up", {}); print("heads_up", r["type"])
    print("done")

asyncio.run(main())
