"""An admin login without a person, for panel shots without anybody's popup on them. Run once."""
import asyncio, json, secrets, aiohttp
from pathlib import Path
from ha import HA
async def main():
    f = Path(__file__).parent / "credentials.json"; creds = json.loads(f.read_text())
    if "panel" in creds: return
    async with aiohttp.ClientSession() as s:
        ha = await HA.login(s, "mia")
        u = await ha.call("config/auth/create", name="Panel", group_ids=["system-admin"])
        creds["panel"] = {"password": secrets.token_urlsafe(12)}
        await ha.call("config/auth_provider/homeassistant/create", user_id=u["user"]["id"], username="panel", password=creds["panel"]["password"])
    f.write_text(json.dumps(creds)); f.chmod(0o600)
asyncio.run(main())
