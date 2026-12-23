"""Small client for the local dev instance only."""
import asyncio, json
from pathlib import Path
import aiohttp

BASE = "http://127.0.0.1:8125"
CLIENT = f"{BASE}/"
HERE = Path(__file__).parent
CREDS = HERE / "credentials.json"  # generated, local demo users only


class HA:
    def __init__(self, s, tokens, ws):
        self.s, self.t, self.ws, self.n = s, tokens, ws, 0

    @classmethod
    async def login(cls, s, user):
        c = json.loads(CREDS.read_text())[user]
        r = await (await s.post(f"{BASE}/auth/login_flow", json={"client_id": CLIENT, "handler": ["homeassistant", None], "redirect_uri": CLIENT})).json()
        r = await (await s.post(f"{BASE}/auth/login_flow/{r['flow_id']}", json={"client_id": CLIENT, "username": user, "password": c["password"]})).json()
        return await cls.code(s, r["result"])

    @classmethod
    async def code(cls, s, code):
        t = await (await s.post(f"{BASE}/auth/token", data={"grant_type": "authorization_code", "code": code, "client_id": CLIENT})).json()
        ws = await s.ws_connect(f"{BASE}/api/websocket", max_msg_size=0)
        await ws.receive_json(); await ws.send_json({"type": "auth", "access_token": t["access_token"]})
        assert (await ws.receive_json())["type"] == "auth_ok"
        return cls(s, t, ws)

    @property
    def h(self):
        return {"Authorization": f"Bearer {self.t['access_token']}"}

    async def call(self, type_, **kw):
        self.n += 1; i = self.n
        await self.ws.send_json({"id": i, "type": type_, **kw})
        while True:
            m = await self.ws.receive_json(timeout=60)
            if m.get("id") == i and m["type"] == "result":
                if not m["success"]:
                    raise RuntimeError((type_, m["error"]))
                return m["result"]

    async def post(self, path, data=None):
        r = await self.s.post(f"{BASE}/api/{path}", json=data or {}, headers=self.h)
        body = await r.text()
        assert r.status < 300, (path, r.status, body[:400])
        return json.loads(body) if body else None

    async def service(self, name, data=None, response=False):
        d, n = name.split(".")
        return await self.post(f"services/{d}/{n}" + ("?return_response" if response else ""), data)

    async def flow(self, handler, *steps, sub=False):
        base = "config/config_entries/" + ("subentries/flow" if sub else "flow")
        r = await self.post(base, {"handler": handler, "show_advanced_options": False})
        for step in steps:
            if r["type"] not in ("form", "menu"):
                break
            r = await self.post(f"{base}/{r['flow_id']}", step)
        return r
