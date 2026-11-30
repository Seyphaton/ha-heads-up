"""Smoke test against the local dev HA (http://127.0.0.1:8124). Dev instance only (D-003).

Run after `make dev-up` + `make dev-onboard`:
  uv run python dev/smoke.py create   # creates banners, checks sensor, per-user dismiss
  (restart the container)
  uv run python dev/smoke.py verify   # checks the banners survived the restart, then clears
  uv run python dev/smoke.py rules    # watch rule added through the subentry flow
  (restart the container)
  uv run python dev/smoke.py rules_verify
  uv run python dev/smoke.py stub     # the dev-only stub services record calls (hub work, H0a)
  uv run python dev/smoke.py hub_core # notify, shortcuts, trace (hub work, H1)
  (restart the container)
  uv run python dev/smoke.py hub_core_verify
  uv run python dev/smoke.py policies # policy form, `policy` field, acknowledge (hub work, H4a)
  uv run python dev/smoke.py policies_verify
  uv run python dev/smoke.py editors  # the panel's way: flows over REST, reconfigure, delete (H9c)
  uv run python dev/smoke.py hub_e2e  # bell, duplicates, acknowledge, panel data (H10)
  (restart the container)
  uv run python dev/smoke.py hub_e2e_verify
  uv run python dev/smoke.py inbox    # the inbox channel and its own-items-only commands (Phase 22)
  (restart the container)
  uv run python dev/smoke.py inbox_verify
  uv run python dev/smoke.py messages   # messages between people, two users (Phase 23)
  uv run python dev/smoke.py messages_verify
  uv run python dev/smoke.py channels   # custom channels against the stub notify entity and service
  uv run python dev/smoke.py channels_person  # a channel with a target value per person
  (restart the container)
  uv run python dev/smoke.py channels_verify
  uv run python dev/smoke.py screens  # a shared screen and a fixed place through the flow (D-316)
"""

import asyncio
import sys
from pathlib import Path
from typing import Any

import aiohttp

BASE = "http://127.0.0.1:8124"
CLIENT_ID = f"{BASE}/"
CREDS = dict(
    line.split("=", 1)
    for line in (Path(__file__).parent / "dev-credentials.env").read_text().split()
)


async def token(s: aiohttp.ClientSession, user: str) -> str:
    r = await s.post(
        f"{BASE}/auth/login_flow",
        json={
            "client_id": CLIENT_ID,
            "handler": ["homeassistant", None],
            "redirect_uri": CLIENT_ID,
        },
    )
    flow = await r.json()
    r = await s.post(
        f"{BASE}/auth/login_flow/{flow['flow_id']}",
        json={
            "client_id": CLIENT_ID,
            "username": CREDS[f"DEV_{user}_USER"],
            "password": CREDS[f"DEV_{user}_PASSWORD"],
        },
    )
    code = (await r.json())["result"]
    r = await s.post(
        f"{BASE}/auth/token",
        data={"grant_type": "authorization_code", "code": code, "client_id": CLIENT_ID},
    )
    return str((await r.json())["access_token"])


class WS:
    def __init__(self, ws: aiohttp.ClientWebSocketResponse) -> None:
        self.ws, self.n = ws, 0

    async def send(self, payload: dict[str, Any]) -> int:
        self.n += 1
        await self.ws.send_json({"id": self.n, **payload})
        return self.n

    async def recv(self, msg_id: int) -> dict[str, Any]:
        while True:
            m: dict[str, Any] = await self.ws.receive_json(timeout=5)
            if m.get("id") == msg_id:
                return m


async def connect(s: aiohttp.ClientSession, access_token: str) -> WS:
    ws = await s.ws_connect(f"{BASE}/api/websocket")
    await ws.receive_json()
    await ws.send_json({"type": "auth", "access_token": access_token})
    assert (await ws.receive_json())["type"] == "auth_ok"
    return WS(ws)


async def call(s: aiohttp.ClientSession, tok: str, service: str, data: dict[str, Any]) -> Any:
    if service == "notify":
        data = {"severity": "info", **data}  # `notify` has no default severity (D-192)
    r = await s.post(
        f"{BASE}/api/services/heads_up/{service}?return_response",
        json=data,
        headers={"Authorization": f"Bearer {tok}"},
    )
    body = await r.json()
    assert r.status == 200, body
    return body["service_response"]


async def call_service(
    s: aiohttp.ClientSession, tok: str, domain: str, service: str, data: dict[str, Any]
) -> None:
    r = await s.post(
        f"{BASE}/api/services/{domain}/{service}",
        json=data,
        headers={"Authorization": f"Bearer {tok}"},
    )
    assert r.status == 200, await r.text()


async def stub_calls(s: aiohttp.ClientSession, tok: str) -> list[dict[str, Any]]:
    """Calls recorded by the dev-only stub component (dev/stub_components/hub_stub)."""
    r = await s.get(
        f"{BASE}/api/states/sensor.hub_stub_calls", headers={"Authorization": f"Bearer {tok}"}
    )
    assert r.status == 200, "the hub_stub component is not loaded (restart the dev container)"
    return list((await r.json())["attributes"]["calls"])


async def sensor(s: aiohttp.ClientSession, tok: str) -> str:
    r = await s.get(
        f"{BASE}/api/states/sensor.heads_up_active_banners",
        headers={"Authorization": f"Bearer {tok}"},
    )
    return str((await r.json())["state"])


async def subscribe(ws: WS) -> list[dict[str, Any]]:
    msg_id = await ws.send({"type": "heads_up/subscribe"})
    assert (await ws.recv(msg_id))["success"]
    return list((await ws.recv(msg_id))["event"]["banners"])


async def create() -> None:
    async with aiohttp.ClientSession() as s:
        admin, user = await token(s, "ADMIN"), await token(s, "USER")
        print(
            "create:",
            await call(
                s,
                admin,
                "create_banner",
                {"id": "smoke_warn", "message": "Smoke warning", "timeout": 0},
            ),
        )
        print(
            "create:",
            await call(
                s,
                user,
                "create_banner",
                {
                    "id": "smoke_crit",
                    "message": "Smoke critical",
                    "severity": "critical",
                    "timeout": 3600,
                },
            ),
        )
        print("generated:", await call(s, admin, "create_banner", {"message": "No id"}))
        print("sensor:", await sensor(s, admin))

        ws_admin, ws_user = await connect(s, admin), await connect(s, user)
        msg_id = await ws_admin.send({"type": "heads_up/dismiss", "banner_id": "smoke_warn"})
        print("admin dismiss:", (await ws_admin.recv(msg_id))["success"])
        print("admin sees:", sorted(b["id"] for b in await subscribe(ws_admin)))
        print("user sees:", sorted(b["id"] for b in await subscribe(ws_user)))
        msg_id = await ws_user.send({"type": "heads_up/admin_clear", "banner_id": "smoke_crit"})
        print("user admin_clear:", (await ws_user.recv(msg_id))["error"]["code"])


async def verify() -> None:
    async with aiohttp.ClientSession() as s:
        admin, user = await token(s, "ADMIN"), await token(s, "USER")
        print("sensor after restart:", await sensor(s, admin))
        print("admin sees:", sorted(b["id"] for b in await subscribe(await connect(s, admin))))
        print("user sees:", sorted(b["id"] for b in await subscribe(await connect(s, user))))
        print("clear_all:", await call(s, admin, "clear_all", {}))
        print("sensor:", await sensor(s, admin))


async def toggle(s: aiohttp.ClientSession, tok: str, on: bool) -> None:
    r = await s.post(
        f"{BASE}/api/services/input_boolean/{'turn_on' if on else 'turn_off'}",
        json={"entity_id": "input_boolean.test_window"},
        headers={"Authorization": f"Bearer {tok}"},
    )
    assert r.status == 200
    await asyncio.sleep(0.5)


async def conditions() -> None:
    """Condition + people targeting against real entities (person.dev_user from dev-onboard)."""
    async with aiohttp.ClientSession() as s:
        admin, user = await token(s, "ADMIN"), await token(s, "USER")
        await toggle(s, admin, False)
        data = {
            "id": "smoke_cond",
            "message": "Window open",
            "condition": {"entity_id": "input_boolean.test_window"},
            "people": ["person.dev_user"],
        }
        print("create while off:", (await call(s, admin, "create_banner", data))["status"])
        print("sensor:", await sensor(s, admin))
        await toggle(s, admin, True)
        print("on -> sensor:", await sensor(s, admin))
        print("admin sees:", [b["id"] for b in await subscribe(await connect(s, admin))])
        print("user sees:", [b["id"] for b in await subscribe(await connect(s, user))])
        await toggle(s, admin, False)
        print("off -> sensor:", await sensor(s, admin))
        print("user sees:", [b["id"] for b in await subscribe(await connect(s, user))])


async def for_template() -> None:
    """Condition `for` and a template condition on the real test_window (D-066, D-067)."""
    async with aiohttp.ClientSession() as s:
        admin = await token(s, "ADMIN")
        await toggle(s, admin, False)
        entity = "input_boolean.test_window"
        waits = {"id": "smoke_for", "message": "Open", "condition": {"entity_id": entity, "for": 4}}
        templ = {
            "id": "smoke_tpl",
            "message": "Template",
            "mode": "recurring",
            "condition": {"template": "{{ is_state('" + entity + "', 'on') }}"},
        }
        print("create for:", (await call(s, admin, "create_banner", waits))["status"])
        print("create template:", (await call(s, admin, "create_banner", templ))["status"])
        await toggle(s, admin, True)

        # Only the banners of this run count: the instance may hold others (rules, own banners).
        async def mine() -> list[str]:
            ws = await connect(s, admin)
            return sorted(b["id"] for b in await subscribe(ws) if b["id"].startswith("smoke_"))

        seen = await mine()
        assert seen == ["smoke_tpl"], seen
        print("on, right away:", seen)
        await asyncio.sleep(5)
        seen = await mine()
        assert seen == ["smoke_for", "smoke_tpl"], seen
        print("after 5 s:", seen)
        await toggle(s, admin, False)
        seen = await mine()
        assert seen == [], seen
        print("off:", seen)
        for banner_id in ("smoke_for", "smoke_tpl"):
            await call(s, admin, "clear_banner", {"id": banner_id})


async def empty_operators() -> None:
    """`not_empty` in an action and in a rule made through the real form without a State (D-068)."""
    async with aiohttp.ClientSession() as s:
        admin = await token(s, "ADMIN")
        headers = {"Authorization": f"Bearer {admin}"}
        entity = "sensor.smoke_note"

        async def put(state: str) -> None:
            r = await s.post(f"{BASE}/api/states/{entity}", json={"state": state}, headers=headers)
            assert r.status in (200, 201)
            await asyncio.sleep(0.5)

        # Banners that were there before this phase (own rules, other banners) are ignored.
        async def visible() -> set[str]:
            return {b["id"] for b in await subscribe(await connect(s, admin))}

        before = await visible()

        async def seen() -> list[str]:
            return sorted(await visible() - before)

        await put("")
        data = {
            "id": "smoke_note",
            "message": "Note",
            "mode": "recurring",
            "condition": {"entity_id": entity, "operator": "not_empty"},
        }
        print("create:", (await call(s, admin, "create_banner", data))["status"])
        eid = await entry_id(s, admin)
        r = await s.post(
            f"{BASE}/api/config/config_entries/subentries/flow",
            json={"handler": [eid, "rule"], "show_advanced_options": False},
            headers=headers,
        )
        flow = await r.json()
        r = await s.post(
            f"{BASE}/api/config/config_entries/subentries/flow/{flow['flow_id']}",
            json={
                "name": "Smoke note rule",
                "entity_id": entity,
                "operator": "not_empty",
                "message": "{name} has text",
            },
            headers=headers,
        )
        print("rule flow:", (await r.json())["type"])
        assert await seen() == [], await seen()
        await put("hello")
        shown = await seen()
        assert "smoke_note" in shown and len(shown) == 2, shown
        print("with text:", shown)
        await put("")
        assert await seen() == [], await seen()
        print("empty again: []")
        await call(s, admin, "clear_banner", {"id": "smoke_note"})
        ws = await connect(s, admin)
        msg_id = await ws.send({"type": "config_entries/subentries/list", "entry_id": eid})
        for sub in (await ws.recv(msg_id))["result"]:
            if sub["title"] == "Smoke note rule":
                msg_id = await ws.send(
                    {
                        "type": "config_entries/subentries/delete",
                        "entry_id": eid,
                        "subentry_id": sub["subentry_id"],
                    }
                )
                await ws.recv(msg_id)
        await s.delete(f"{BASE}/api/states/{entity}", headers=headers)


async def ids(ws: WS) -> list[str]:
    return [b["id"] for b in await subscribe(ws) if b["id"] == "smoke_snooze"]


async def snooze() -> None:
    """Dismiss button and a per-user snooze that survives the restart (D-069, D-070)."""
    async with aiohttp.ClientSession() as s:
        admin, user = await token(s, "ADMIN"), await token(s, "USER")
        data = {
            "id": "smoke_snooze",
            "message": "Snooze me",
            "timeout": 0,
            "snoozable": True,
            "actions": [{"key": "ack", "label": "Got it", "dismiss": True}],
        }
        print("create:", (await call(s, admin, "create_banner", data))["status"])
        ws_user = await connect(s, user)
        first = [b for b in await subscribe(ws_user) if b["id"] == "smoke_snooze"]
        assert first[0]["snoozable"] is True and first[0]["actions"][0]["key"] == "ack", first
        msg_id = await ws_user.send(
            {"type": "heads_up/snooze", "banner_id": "smoke_snooze", "seconds": 3600}
        )
        assert (await ws_user.recv(msg_id))["success"]
        assert await ids(await connect(s, user)) == []
        assert await ids(await connect(s, admin)) == ["smoke_snooze"]
        print("snoozed for dev-user only")
        ws_admin = await connect(s, admin)
        msg_id = await ws_admin.send(
            {"type": "heads_up/action", "banner_id": "smoke_snooze", "key": "ack"}
        )
        assert (await ws_admin.recv(msg_id))["success"]
        assert await ids(await connect(s, admin)) == []
        print("dismiss button hid it for the admin")


async def snooze_verify() -> None:
    async with aiohttp.ClientSession() as s:
        admin, user = await token(s, "ADMIN"), await token(s, "USER")
        assert await ids(await connect(s, user)) == []
        assert await ids(await connect(s, admin)) == []
        await call(s, admin, "clear_banner", {"id": "smoke_snooze"})
        print("snooze and dismissal survived the restart")


async def hub_core() -> None:
    """notify with the banner channel and a skipped push; the message survives a restart (H1)."""
    async with aiohttp.ClientSession() as s:
        admin, user = await token(s, "ADMIN"), await token(s, "USER")
        data = {
            "id": "smoke_hub",
            "message": "Hub core",
            "timeout": 0,
            "channels": ["banner", "push"],
            "to": {"push": {"recipients": ["person.dev_admin"]}},
        }
        try:
            result = await call(s, admin, "notify", data)
        except AssertionError as err:  # the dev instance may have no person of that name
            print("notify refused:", err)
            data["channels"], data["to"] = ["banner"], {}
            result = await call(s, admin, "notify", data)
        print("notify:", result)
        assert result["channels"]["banner"]["sent"] == 1, result
        assert "smoke_hub" in [b["id"] for b in await subscribe(await connect(s, user))]
        ws_user = await connect(s, user)
        msg_id = await ws_user.send({"type": "heads_up/hub_trace"})
        assert (await ws_user.recv(msg_id))["error"]["code"] == "unauthorized"
        ws_admin = await connect(s, admin)
        msg_id = await ws_admin.send({"type": "heads_up/hub_trace", "message_id": "smoke_hub"})
        trace = (await ws_admin.recv(msg_id))["result"]["entries"]
        assert trace and trace[-1]["channel"] == "banner", trace
        print("trace:", trace)
        sent = await call(s, admin, "push", {"message": "once", "recipients": ["person.dev_admin"]})
        print("push shortcut:", sent)
        audience = await call(
            s,
            admin,
            "popup",
            {"message": "once", "audience": "binary_sensor.heads_up_audience_everyone"},
        )
        print("popup to Everyone:", audience)
        msg_id = await ws_admin.send(
            {"type": "heads_up/hub_preview_audience", "audience": "Everyone"}
        )
        preview = (await ws_admin.recv(msg_id))["result"]
        print("Everyone now:", preview)
        assert "members" in preview and "skipped" in preview, preview
        msg_id = await ws_user.send(
            {"type": "heads_up/hub_preview_audience", "audience": "Everyone"}
        )
        assert (await ws_user.recv(msg_id))["error"]["code"] == "unauthorized"


async def hub_core_verify() -> None:
    async with aiohttp.ClientSession() as s:
        admin, user = await token(s, "ADMIN"), await token(s, "USER")
        assert "smoke_hub" in [b["id"] for b in await subscribe(await connect(s, user))]
        ws_admin = await connect(s, admin)
        msg_id = await ws_admin.send({"type": "heads_up/hub_trace"})
        assert (await ws_admin.recv(msg_id))["success"]
        print("clear:", await call(s, admin, "clear_notifications", {"id": "smoke_hub"}))
        assert "smoke_hub" not in [b["id"] for b in await subscribe(await connect(s, user))]
        print("hub core survived the restart")


async def inbox_list(ws: WS, **data: Any) -> dict[str, Any]:
    msg_id = await ws.send({"type": "heads_up/inbox_list", **data})
    reply = await ws.recv(msg_id)
    assert reply["success"], reply
    return dict(reply["result"])


async def inbox() -> None:
    """A message to the inbox of everyone; each user sees only their own item (Phase 22)."""
    async with aiohttp.ClientSession() as s:
        admin, user = await token(s, "ADMIN"), await token(s, "USER")
        result = await call(
            s,
            admin,
            "notify",
            {
                "id": "smoke_inbox",
                "title": "Inbox smoke",
                "message": "Kept for each person",
                "channels": ["inbox"],
                "audience": "binary_sensor.heads_up_audience_everyone",
            },
        )
        print("notify:", result)
        assert result["channels"]["inbox"]["sent"] >= 1, result
        ws_admin, ws_user = await connect(s, admin), await connect(s, user)
        for ws in (ws_admin, ws_user):
            state = await inbox_list(ws)
            mine = [i for i in state["items"] if i["message_id"] == "smoke_inbox"]
            assert len(mine) == 1 and mine[0]["unread"], state
            assert len({i["person"] for i in state["items"]}) == 1, state  # only one person's
        admin_person = (await inbox_list(ws_admin))["items"][0]["person"]
        user_person = (await inbox_list(ws_user))["items"][0]["person"]
        assert admin_person != user_person
        msg_id = await ws_admin.send({"type": "heads_up/inbox_read", "message_id": "smoke_inbox"})
        assert (await ws_admin.recv(msg_id))["success"]
        # Other phases and earlier runs leave items of their own: only this item is checked.
        unread = (await inbox_list(ws_admin, unread_only=True))["items"]
        assert "smoke_inbox" not in [i["message_id"] for i in unread], unread
        assert (await inbox_list(ws_user))["unread"] >= 1  # the other person's item is unchanged
        print("each user sees and changes only their own items")


async def inbox_verify() -> None:
    async with aiohttp.ClientSession() as s:
        admin, user = await token(s, "ADMIN"), await token(s, "USER")
        ws_admin, ws_user = await connect(s, admin), await connect(s, user)
        for ws in (ws_admin, ws_user):
            items = (await inbox_list(ws))["items"]
            assert "smoke_inbox" in [i["message_id"] for i in items], items
        print("clear:", await call(s, admin, "clear_notifications", {"id": "smoke_inbox"}))
        await asyncio.sleep(0.5)
        for ws in (ws_admin, ws_user):
            item = next(
                i for i in (await inbox_list(ws))["items"] if i["message_id"] == "smoke_inbox"
            )
            assert item["resolved"] and item["resolved_reason"] == "cleared", item
            msg_id = await ws.send({"type": "heads_up/inbox_clear"})
            assert (await ws.recv(msg_id))["success"]
        print("the inbox survived the restart, ended with the message, and was cleaned up")


async def ws_call(ws: WS, **data: Any) -> dict[str, Any]:
    msg_id = await ws.send(data)
    return dict(await ws.recv(msg_id))


async def messages() -> None:
    """A message from the regular user to the administrator, with the switch on (Phase 23)."""
    async with aiohttp.ClientSession() as s:
        admin, user = await token(s, "ADMIN"), await token(s, "USER")
        ws_admin, ws_user = await connect(s, admin), await connect(s, user)
        off = await ws_call(ws_user, type="heads_up/send_message", to=["person.x"], text="hi")
        assert off["error"]["code"] in ("messages_off", "unknown_recipient"), off
        assert (await ws_call(ws_admin, type="heads_up/channels_set", inbox_messages=True))[
            "success"
        ]
        people = (await ws_call(ws_user, type="heads_up/inbox_recipients"))["result"]["recipients"]
        me = next(p["person"] for p in people if p["me"])
        other = next(p["person"] for p in people if not p["me"])
        reply = await ws_call(
            ws_user,
            type="heads_up/send_message",
            to=[other],
            text="Smoke message",
            channels=["inbox"],
        )
        assert reply["success"], reply
        print("send_message:", reply["result"])
        await asyncio.sleep(0.5)
        got = (await inbox_list(ws_admin))["items"]
        mine = [i for i in got if i["text"] == "Smoke message"]
        assert len(mine) == 1 and mine[0]["sender"] == me and mine[0]["unread"], got
        sent = (await inbox_list(ws_user, view="sent"))["items"]
        assert [i["text"] for i in sent] == ["Smoke message"] and sent[0]["unread"] is False, sent
        assert (await inbox_list(ws_admin, view="sent"))["items"] == []
        forged = await ws_call(
            ws_user, type="heads_up/send_message", to=[other], text="x", sender=other
        )
        assert forged["error"]["code"] == "invalid_format", forged
        print("sender from the connection, Sent copy for the sender only, no forged sender")


async def messages_verify() -> None:
    """After the restart: the message and the Sent copy are still there; then clean up."""
    async with aiohttp.ClientSession() as s:
        admin, user = await token(s, "ADMIN"), await token(s, "USER")
        ws_admin, ws_user = await connect(s, admin), await connect(s, user)
        # Other phases leave items of their own; only this phase's message is checked.
        texts = [i["text"] for i in (await inbox_list(ws_admin))["items"]]
        assert texts.count("Smoke message") == 1, texts
        sent = [i["text"] for i in (await inbox_list(ws_user, view="sent"))["items"]]
        assert sent == ["Smoke message"], sent
        # Only this phase's items go: the inbox phases keep theirs until inbox_verify.
        for ws, view in ((ws_admin, "inbox"), (ws_user, "sent")):
            for item in (await inbox_list(ws, view=view))["items"]:
                if item["text"] == "Smoke message":
                    reply = await ws_call(
                        ws, type="heads_up/inbox_delete", message_id=item["message_id"]
                    )
                    assert reply["success"], reply
        assert (await ws_call(ws_admin, type="heads_up/channels_set", inbox_messages=False))[
            "success"
        ]
        print("messages survived the restart and were cleaned up; the switch is off again")


SMOKE_POLICY = "Smoke reminder"
SMOKE_POLICY_ID = "switch.heads_up_policy_smoke_reminder"  # a call names a policy by its switch


SMOKE_POLICY_NAMES = ("Smoke reminder", "Smoke night", "Smoke digest", "Smoke alarms")


async def drop_smoke_policies(s: aiohttp.ClientSession, admin: str, names: tuple[str, ...]) -> None:
    """Delete leftover smoke policies by name. A policy of an earlier run that is still there (or
    was switched off) makes the next run's forms answer "duplicate" and the checker see nothing."""
    ws = await connect(s, admin)
    eid = await entry_id(s, admin)
    msg_id = await ws.send({"type": "heads_up/panel_config"})
    for policy in (await ws.recv(msg_id))["result"]["policies"]:
        if policy["name"] in names:
            msg_id = await ws.send(
                {
                    "type": "config_entries/subentries/delete",
                    "entry_id": eid,
                    "subentry_id": policy["subentry_id"],
                }
            )
            assert (await ws.recv(msg_id))["success"]


async def policies() -> None:
    """A reminder policy added through the real subentry flow, used by a message, acknowledged."""
    async with aiohttp.ClientSession() as s:
        admin, user = await token(s, "ADMIN"), await token(s, "USER")
        await drop_smoke_policies(s, admin, SMOKE_POLICY_NAMES)
        headers = {"Authorization": f"Bearer {admin}"}
        eid = await entry_id(s, admin)
        r = await s.post(
            f"{BASE}/api/config/config_entries/subentries/flow",
            json={"handler": [eid, "policy"], "show_advanced_options": False},
            headers=headers,
        )
        flow = await r.json()
        assert flow["type"] == "form", flow
        r = await s.post(
            f"{BASE}/api/config/config_entries/subentries/flow/{flow['flow_id']}",
            json={"name": SMOKE_POLICY, "type": "reminder", "every_minutes": 30, "max_count": 3},
            headers=headers,
        )
        result = await r.json()
        print("policy form:", result["type"], result.get("errors"))
        r = await s.post(
            f"{BASE}/api/config/config_entries/subentries/flow",
            json={"handler": [eid, "policy"], "show_advanced_options": False},
            headers=headers,
        )
        flow = await r.json()
        r = await s.post(
            f"{BASE}/api/config/config_entries/subentries/flow/{flow['flow_id']}",
            json={"name": "Smoke night", "type": "quiet_hours"},
            headers=headers,
        )
        print("quiet hours form:", (await r.json())["type"])
        r = await s.post(
            f"{BASE}/api/config/config_entries/subentries/flow",
            json={"handler": [eid, "policy"], "show_advanced_options": False},
            headers=headers,
        )
        flow = await r.json()
        r = await s.post(
            f"{BASE}/api/config/config_entries/subentries/flow/{flow['flow_id']}",
            # Disabled and limited to a tag nothing uses: it must not hide the other smoke banners.
            json={
                "name": "Smoke digest",
                "type": "summarize",
                "enabled": False,
                "tags": ["smoke_never"],
            },
            headers=headers,
        )
        print("summarize form:", (await r.json())["type"])
        await asyncio.sleep(1)
        data = {"id": "smoke_policy", "message": "Policy", "timeout": 0, "policy": SMOKE_POLICY_ID}
        print(
            "notify with policy:", await call(s, admin, "notify", {**data, "channels": ["banner"]})
        )
        ws_user, ws_admin = await connect(s, user), await connect(s, admin)
        msg_id = await ws_user.send({"type": "heads_up/acknowledge", "banner_id": "smoke_policy"})
        print("acknowledge:", await ws_user.recv(msg_id))
        msg_id = await ws_user.send({"type": "heads_up/acknowledge", "banner_id": "missing"})
        assert (await ws_user.recv(msg_id))["error"]["code"] == "not_found"
        msg_id = await ws_user.send({"type": "heads_up/hub_usage", "name": "Everyone"})
        assert (await ws_user.recv(msg_id))["error"]["code"] == "unauthorized"
        msg_id = await ws_admin.send({"type": "heads_up/hub_usage", "name": "Everyone"})
        assert (await ws_admin.recv(msg_id))["result"] == {"policies": []}
        msg_id = await ws_admin.send({"type": "heads_up/hub_trace", "message_id": "smoke_policy"})
        trace = (await ws_admin.recv(msg_id))["result"]["entries"]
        assert any(e["result"] == "acknowledged" for e in trace), trace


async def lanes() -> None:
    """2.0 policies (DESIGN §25): a Get through entry added through the real subentry flow lets
    a message past the quiet hours of the policies phase; the checker shows it, sending nothing."""
    from datetime import datetime
    from zoneinfo import ZoneInfo

    async with aiohttp.ClientSession() as s:
        admin = await token(s, "ADMIN")
        await drop_smoke_policies(s, admin, ("Smoke alarms",))
        headers = {"Authorization": f"Bearer {admin}"}
        eid = await entry_id(s, admin)
        r = await s.post(
            f"{BASE}/api/config/config_entries/subentries/flow",
            json={"handler": [eid, "policy"], "show_advanced_options": False},
            headers=headers,
        )
        flow = await r.json()
        r = await s.post(
            f"{BASE}/api/config/config_entries/subentries/flow/{flow['flow_id']}",
            json={"name": "Smoke alarms", "type": "get_through", "tags": ["smoke_alarm"]},
            headers=headers,
        )
        result = await r.json()
        print("get through form:", result["type"], result.get("errors"))
        await asyncio.sleep(1)
        r = await s.get(f"{BASE}/api/config", headers=headers)
        zone = ZoneInfo((await r.json())["time_zone"])
        night = datetime.now(zone).replace(hour=3, minute=0, second=0, microsecond=0).isoformat()
        ws = await connect(s, admin)

        async def ask(tag: str) -> dict[str, Any]:
            msg_id = await ws.send(
                {
                    "type": "heads_up/policy_check",
                    "severity": "info",
                    "tag": tag,
                    "channels": ["persistent"],
                    "at": night,
                }
            )
            reply = await ws.recv(msg_id)
            assert "result" in reply, reply
            (row,) = [r for r in reply["result"]["rows"] if r["channel"] == "persistent"]
            return dict(row)

        alarm, other = await ask("smoke_alarm"), await ask("smoke_other")
        print("checker, alarm at 03:00:", alarm)
        print("checker, other at 03:00:", other)
        assert alarm.get("note") != "quiet" and "Smoke alarms" in alarm.get("through", []), alarm
        # The dev instance may have more quiet hours than Smoke night; any of them may be named.
        assert other.get("note") == "quiet" and other.get("by"), other
        msg_id = await ws.send({"type": "heads_up/panel_config"})
        config = (await ws.recv(msg_id))["result"]
        assert "conversion_items" in config and "policy_mode" not in config, config.keys()


async def editors() -> None:
    """What the panel's editors do: create, reconfigure and delete a subentry through the REST
    flow API and the delete command, and read the result through heads_up/panel_config."""
    async with aiohttp.ClientSession() as s:
        admin, user = await token(s, "ADMIN"), await token(s, "USER")
        headers = {"Authorization": f"Bearer {admin}"}
        ws = await connect(s, admin)
        base = f"{BASE}/api/config/config_entries/subentries/flow"

        async def config() -> dict[str, Any]:
            msg_id = await ws.send({"type": "heads_up/panel_config"})
            return dict((await ws.recv(msg_id))["result"])

        async def flow(start: dict[str, Any], data: dict[str, Any]) -> dict[str, Any]:
            r = await s.post(base, json={"show_advanced_options": False, **start}, headers=headers)
            opened = await r.json()
            r = await s.post(f"{base}/{opened['flow_id']}", json=data, headers=headers)
            return dict(await r.json())

        state = await config()
        eid = state["entry_id"]
        for old in [a for a in state["audiences"] if a["name"] == "Smoke family"]:
            msg_id = await ws.send(
                {
                    "type": "config_entries/subentries/delete",
                    "entry_id": eid,
                    "subentry_id": old["subentry_id"],
                }
            )
            await ws.recv(msg_id)
        made = await flow(
            {"handler": [eid, "audience"]},
            {"name": "Smoke family", "kind": "persons", "persons": ["person.dev_admin"]},
        )
        print("create:", made["type"])
        assert made["type"] == "create_entry", made
        await asyncio.sleep(1)
        mine = next(a for a in (await config())["audiences"] if a["name"] == "Smoke family")
        assert mine["data"]["persons"] == ["person.dev_admin"] and mine["members"] == [
            "person.dev_admin"
        ], mine
        bad = await flow(
            {"handler": [eid, "audience"]},
            {"name": "Smoke family", "kind": "persons", "persons": ["person.dev_admin"]},
        )
        assert bad["type"] == "form" and bad["errors"] == {"name": "name_exists"}, bad
        print("duplicate refused:", bad["errors"])
        both = ["person.dev_admin", "person.dev_user"]
        changed = await flow(
            {"handler": [eid, "audience"], "subentry_id": mine["subentry_id"]},
            {"name": "Smoke family", "kind": "persons", "persons": both},
        )
        print("reconfigure:", changed["type"])
        assert changed["type"] == "abort" and changed["reason"] == "reconfigure_successful", changed
        await asyncio.sleep(1)
        mine = next(a for a in (await config())["audiences"] if a["name"] == "Smoke family")
        assert mine["data"]["persons"] == both, mine
        ws_user = await connect(s, user)
        msg_id = await ws_user.send({"type": "heads_up/panel_config"})
        assert (await ws_user.recv(msg_id))["error"]["code"] == "unauthorized"
        msg_id = await ws.send(
            {
                "type": "config_entries/subentries/delete",
                "entry_id": eid,
                "subentry_id": mine["subentry_id"],
            }
        )
        assert (await ws.recv(msg_id))["success"]
        await asyncio.sleep(1)
        assert "Smoke family" not in [a["name"] for a in (await config())["audiences"]]
        print("delete: ok")


async def policies_verify() -> None:
    async with aiohttp.ClientSession() as s:
        admin = await token(s, "ADMIN")
        # The policy survived the restart: a call naming it is still accepted.
        data = {"id": "smoke_policy", "message": "Policy", "timeout": 0, "policy": SMOKE_POLICY_ID}
        await call(s, admin, "notify", {**data, "channels": ["banner"]})
        print("clear:", await call(s, admin, "clear_notifications", {"id": "smoke_policy"}))
        await drop_smoke_policies(s, admin, SMOKE_POLICY_NAMES)
        print("policies survived the restart and the smoke policies were removed")


async def persistent_ids(ws: WS) -> list[str]:
    msg_id = await ws.send({"type": "persistent_notification/get"})
    return sorted(n["notification_id"] for n in (await ws.recv(msg_id))["result"])


async def hub_e2e() -> None:
    """A message on the banner and the bell, an identical update ignored, acknowledged, the
    panel's data commands answering, the limits stored (H10). Pushes need a real device (rule 2)."""
    async with aiohttp.ClientSession() as s:
        admin, user = await token(s, "ADMIN"), await token(s, "USER")
        ws = await connect(s, admin)
        data = {
            "id": "smoke_e2e",
            "message": "End to end",
            "severity": "warning",
            "timeout": 0,
            "channels": ["banner", "persistent"],
        }
        result = await call(s, admin, "notify", data)
        assert result["channels"]["persistent"]["sent"] == 1, result
        assert "hu_smoke_e2e" in await persistent_ids(ws)
        await call(s, admin, "notify", data)  # the same update again
        msg_id = await ws.send({"type": "heads_up/hub_trace", "message_id": "smoke_e2e"})
        trace = (await ws.recv(msg_id))["result"]["entries"]
        assert any(e["reason"] == "duplicate" for e in trace), trace
        ws_user = await connect(s, user)
        msg_id = await ws_user.send({"type": "heads_up/acknowledge", "banner_id": "smoke_e2e"})
        assert (await ws_user.recv(msg_id))["success"]
        for command, extra in (
            ("panel_overview", {}),
            ("panel_messages", {}),
            ("panel_trace", {"message_id": "smoke_e2e"}),
            ("settings_get", {}),
            ("welcome_get", {}),
        ):
            msg_id = await ws.send({"type": f"heads_up/{command}", **extra})
            reply = await ws.recv(msg_id)
            assert reply["success"], (command, reply)
        msg_id = await ws.send({"type": "heads_up/panel_config"})
        channels = (await ws.recv(msg_id))["result"]["channels"]
        assert channels["rate_per_device_per_minute"] == 5, channels
        msg_id = await ws.send({"type": "heads_up/channels_set", "rate_per_device_per_minute": 7})
        assert (await ws.recv(msg_id))["result"]["rate_per_device_per_minute"] == 7
        msg_id = await ws.send({"type": "heads_up/channels_set", "rate_per_device_per_minute": 5})
        assert (await ws.recv(msg_id))["success"]
        print("hub e2e ok:", len(trace), "trace entries")


async def hub_e2e_verify() -> None:
    """After the restart: the message and its bell notification are still there, then cleared."""
    async with aiohttp.ClientSession() as s:
        admin = await token(s, "ADMIN")
        ws = await connect(s, admin)
        assert "smoke_e2e" in [b["id"] for b in await subscribe(await connect(s, admin))]
        assert "hu_smoke_e2e" in await persistent_ids(ws)
        await call(s, admin, "clear_notifications", {"id": "smoke_e2e"})
        await asyncio.sleep(0.5)
        assert "hu_smoke_e2e" not in await persistent_ids(ws)
        print("hub e2e survived the restart")


async def stub() -> None:
    """The stub notify services and fake players record their calls with data (H0a)."""
    async with aiohttp.ClientSession() as s:
        admin = await token(s, "ADMIN")
        await call_service(s, admin, "hub_stub", "reset", {})
        assert await stub_calls(s, admin) == []
        await call_service(
            s,
            admin,
            "notify",
            "mobile_app_stub_phone",
            {
                "message": "hi",
                "data": {"tag": "hu-test-1", "actions": [{"action": "a", "title": "A"}]},
            },
        )
        await call_service(
            s,
            admin,
            "media_player",
            "play_media",
            {
                "entity_id": "media_player.hub_stub_kitchen",
                "media": {"media_content_id": "x", "media_content_type": "music"},
                "announce": True,
            },
        )
        calls = await stub_calls(s, admin)
        assert [(c["domain"], c["service"]) for c in calls] == [
            ("notify", "mobile_app_stub_phone"),
            ("media_player", "play_media"),
        ], calls
        assert calls[0]["data"]["data"]["tag"] == "hu-test-1", calls[0]
        assert calls[1]["data"]["announce"] is True, calls[1]
        print("stub recorded:", [(c["domain"], c["service"]) for c in calls])
        await call_service(s, admin, "hub_stub", "reset", {})
        assert await stub_calls(s, admin) == []


SMOKE_RULE = "Smoke window"


async def entry_id(s: aiohttp.ClientSession, tok: str) -> str:
    r = await s.get(
        f"{BASE}/api/config/config_entries/entry?domain=heads_up",
        headers={"Authorization": f"Bearer {tok}"},
    )
    return str((await r.json())[0]["entry_id"])


async def rules() -> None:
    """Watch rule added through the real subentry flow, then seen by admin and user."""
    async with aiohttp.ClientSession() as s:
        admin, user = await token(s, "ADMIN"), await token(s, "USER")
        headers = {"Authorization": f"Bearer {admin}"}
        await toggle(s, admin, False)
        eid = await entry_id(s, admin)
        r = await s.post(
            f"{BASE}/api/config/config_entries/subentries/flow",
            json={"handler": [eid, "rule"], "show_advanced_options": False},
            headers=headers,
        )
        flow = await r.json()
        print("flow step:", flow["type"], flow["step_id"])
        r = await s.post(
            f"{BASE}/api/config/config_entries/subentries/flow/{flow['flow_id']}",
            json={
                "name": SMOKE_RULE,
                "entity_id": "input_boolean.test_window",
                "message": "{name} is open",
                "severity": "critical",
            },
            headers=headers,
        )
        print("flow result:", (await r.json())["type"])
        print("off -> admin sees:", [b["id"] for b in await subscribe(await connect(s, admin))])
        await toggle(s, admin, True)
        a_ws = await connect(s, admin)
        banners = await subscribe(a_ws)
        print("on -> admin sees:", [(b["id"], b["message"], b["dismissible"]) for b in banners])
        print("on -> user sees:", [b["id"] for b in await subscribe(await connect(s, user))])
        print("sensor:", await sensor(s, admin))
        bid = next(b["id"] for b in banners if b["id"].startswith("rule_"))
        for command in ("dismiss", "admin_clear"):
            msg_id = await a_ws.send({"type": f"heads_up/{command}", "banner_id": bid})
            print(command, "->", (await a_ws.recv(msg_id)).get("error", {}).get("code"))


async def rules_verify() -> None:
    """After a restart the banner is back; deleting the rule removes it."""
    async with aiohttp.ClientSession() as s:
        admin = await token(s, "ADMIN")
        ws = await connect(s, admin)
        print("after restart admin sees:", [b["id"] for b in await subscribe(ws)])
        eid = await entry_id(s, admin)
        msg_id = await ws.send({"type": "config_entries/subentries/list", "entry_id": eid})
        for sub in (await ws.recv(msg_id))["result"]:
            if sub["title"] != SMOKE_RULE:
                continue  # leave rules the maintainer made on the dev instance alone
            msg_id = await ws.send(
                {
                    "type": "config_entries/subentries/delete",
                    "entry_id": eid,
                    "subentry_id": sub["subentry_id"],
                }
            )
            print("delete rule:", (await ws.recv(msg_id))["success"])
        await asyncio.sleep(0.5)
        print(
            "after delete admin sees:", [b["id"] for b in await subscribe(await connect(s, admin))]
        )
        await toggle(s, admin, False)


CHANNEL_IDS = ["custom_smoke_tv", "custom_smoke_chat"]


async def _channel_list(ws: WS) -> tuple[str, list[dict[str, Any]]]:
    msg_id = await ws.send({"type": "heads_up/panel_config"})
    config = (await ws.recv(msg_id))["result"]
    return config["entry_id"], config["custom_channels"]


async def channels() -> None:
    """Add a channel to a notify entity and one to a notify action through the flow the panel
    uses, send to both, and check what the stub got (D-301)."""
    async with aiohttp.ClientSession() as s:
        admin = await token(s, "ADMIN")
        headers = {"Authorization": f"Bearer {admin}"}
        ws = await connect(s, admin)
        base = f"{BASE}/api/config/config_entries/subentries/flow"
        eid, old = await _channel_list(ws)
        for channel in [c for c in old if c["channel_id"] in CHANNEL_IDS]:
            msg_id = await ws.send(
                {
                    "type": "config_entries/subentries/delete",
                    "entry_id": eid,
                    "subentry_id": channel["subentry_id"],
                }
            )
            await ws.recv(msg_id)
        forms = [
            {
                "name": "Smoke TV",
                "channel_id": "smoke_tv",
                "target_kind": "entity",
                "entity_id": "notify.hub_stub_screen",
            },
            {
                "name": "Smoke chat",
                "channel_id": "smoke_chat",
                "target_kind": "service",
                "service": "mobile_app_stub_phone",
                "service_target": ["123"],
                "service_data": {"silent": True},
                "title": "{severity}: {title}",
            },
        ]
        for form in forms:
            r = await s.post(
                base,
                json={"handler": [eid, "channel"], "show_advanced_options": False},
                headers=headers,
            )
            opened = await r.json()
            assert opened.get("type") == "form", opened
            r = await s.post(f"{base}/{opened['flow_id']}", json=form, headers=headers)
            made = await r.json()
            print("add channel:", made["type"], made.get("errors"))
            assert made["type"] == "create_entry", made
        await asyncio.sleep(1)
        msg_id = await ws.send({"type": "get_services"})
        form_options = (await ws.recv(msg_id))["result"]["heads_up"]["notify"]["fields"][
            "channels"
        ]["selector"]["select"]["options"]
        assert {"value": "custom_smoke_tv", "label": "Smoke TV"} in form_options, form_options
        await call_service(s, admin, "hub_stub", "reset", {})
        message = {
            "id": "smoke_channel",
            "title": "Front door",
            "message": "Door open",
            "severity": "warning",
            "channels": CHANNEL_IDS,
        }
        result = await call(s, admin, "notify", message)
        print("notify:", result["channels"])
        await asyncio.sleep(1)
        sent = {c["service"]: c["data"] for c in await stub_calls(s, admin)}
        print("stub got:", sent)
        assert sent["hub_stub_screen"] == {"message": "Door open", "title": "Front door"}, sent
        assert sent["mobile_app_stub_phone"] == {
            "message": "Door open",
            "title": "Warning: Front door",
            "target": ["123"],
            "data": {"silent": True},
        }, sent
        await call(s, admin, "notify", {**message, "message": "Still open"})
        await asyncio.sleep(1)
        assert len(await stub_calls(s, admin)) == 2, "an update must not send again"
        msg_id = await ws.send({"type": "heads_up/channel_test", "channel_id": CHANNEL_IDS[0]})
        tried = (await ws.recv(msg_id))["result"]
        print("channel test:", tried)
        assert tried["result"] == "sent", tried
        r = await s.post(
            f"{BASE}/api/services/heads_up/notify?return_response",
            json={**message, "channels": ["custom_smoke_tvv"]},
            headers=headers,
        )
        print("unknown channel:", r.status, (await r.text())[:200])
        assert r.status == 400


async def channels_person() -> None:
    """A channel with a target value per person: the profile through the flow the panel uses,
    one call for each recipient, then removed again (D-304)."""
    async with aiohttp.ClientSession() as s:
        admin = await token(s, "ADMIN")
        headers = {"Authorization": f"Bearer {admin}"}
        ws = await connect(s, admin)
        base = f"{BASE}/api/config/config_entries/subentries/flow"

        async def config() -> dict[str, Any]:
            msg_id = await ws.send({"type": "heads_up/panel_config"})
            return dict((await ws.recv(msg_id))["result"])

        async def flow(start: dict[str, Any], data: dict[str, Any]) -> dict[str, Any]:
            r = await s.post(base, json={"show_advanced_options": False, **start}, headers=headers)
            opened = await r.json()
            r = await s.post(f"{base}/{opened['flow_id']}", json=data, headers=headers)
            return dict(await r.json())

        async def delete(subentry_id: str) -> None:
            msg_id = await ws.send(
                {
                    "type": "config_entries/subentries/delete",
                    "entry_id": eid,
                    "subentry_id": subentry_id,
                }
            )
            assert (await ws.recv(msg_id))["success"]

        state = await config()
        eid = state["entry_id"]
        for old in [c for c in state["custom_channels"] if c["channel_id"] == "custom_smoke_each"]:
            await delete(old["subentry_id"])
        made = await flow(
            {"handler": [eid, "channel"]},
            {
                "name": "Smoke each",
                "target_mode": "person_value",
                "service": "mobile_app_stub_tablet",
                "message": "{person_id}: {message}",
            },
        )
        assert made["type"] == "create_entry", made
        await asyncio.sleep(1)
        profile = next(p for p in (await config())["profiles"] if p["person"] == "person.dev_admin")
        before = profile["subentry_id"]
        saved = {
            "channels": [*profile["channels"], "custom_smoke_each"],
            "custom_targets": {"custom_smoke_each": {"values": ["555"]}},
        }
        if profile["mail_address"]:
            saved["mail_address"] = profile["mail_address"]
        if before:
            changed = await flow(
                {"handler": [eid, "recipient_profile"], "subentry_id": before}, saved
            )
            assert changed.get("reason") == "reconfigure_successful", changed
        else:
            changed = await flow(
                {"handler": [eid, "recipient_profile"]}, {"person": "person.dev_admin", **saved}
            )
            assert changed["type"] == "create_entry", changed
        await asyncio.sleep(1)
        await call_service(s, admin, "hub_stub", "reset", {})
        result = await call(
            s,
            admin,
            "notify",
            {
                "id": "smoke_each",
                "message": "Dinner",
                "channels": ["custom_smoke_each"],
                "recipients": ["person.dev_admin", "person.dev_user"],
            },
        )
        print("per person:", result["channels"], result["reasons"])
        await asyncio.sleep(1)
        got = [c["data"] for c in await stub_calls(s, admin) if c["data"].get("target") == ["555"]]
        assert got and got[0]["message"] == "dev_admin: Dinner", got
        await call(s, admin, "clear_notifications", {"id": "smoke_each"})
        mine = next(p for p in (await config())["profiles"] if p["person"] == "person.dev_admin")
        if before:
            restore = {k: v for k, v in saved.items() if k != "custom_targets"}
            restore["channels"] = profile["channels"]
            await flow({"handler": [eid, "recipient_profile"], "subentry_id": before}, restore)
        else:
            await delete(mine["subentry_id"])
        channel = next(
            c for c in (await config())["custom_channels"] if c["channel_id"] == "custom_smoke_each"
        )
        await delete(channel["subentry_id"])
        print("a channel per person delivered and was removed")


async def screens() -> None:
    """A shared screen and a fixed answer through the flow the panel uses, then removed (D-316).
    Needs a dev person without a recipient profile of its own."""
    async with aiohttp.ClientSession() as s:
        admin = await token(s, "ADMIN")
        headers = {"Authorization": f"Bearer {admin}"}
        ws = await connect(s, admin)
        base = f"{BASE}/api/config/config_entries/subentries/flow"
        person = "person.dev_user"
        at_home = "binary_sensor.heads_up_audience_at_home"

        async def config() -> dict[str, Any]:
            msg_id = await ws.send({"type": "heads_up/panel_config"})
            return dict((await ws.recv(msg_id))["result"])

        async def flow(start: dict[str, Any], data: dict[str, Any]) -> dict[str, Any]:
            r = await s.post(base, json={"show_advanced_options": False, **start}, headers=headers)
            opened = await r.json()
            r = await s.post(f"{base}/{opened['flow_id']}", json=data, headers=headers)
            return dict(await r.json())

        state = await config()
        eid = state["entry_id"]
        profile = next(p for p in state["profiles"] if p["person"] == person)
        assert profile["subentry_id"] is None, f"{person} has a profile: remove it first"
        made = await flow(
            {"handler": [eid, "recipient_profile"]},
            {"person": person, "shared_screen": True, "channels": ["banner", "popup"]},
        )
        assert made["type"] == "create_entry", made
        await asyncio.sleep(1)
        state = await config()
        profile = next(p for p in state["profiles"] if p["person"] == person)
        assert profile["shared_screen"] is True, profile
        home = next(a for a in state["audiences"] if a["kind"] == "at_home")
        assert person in home["members"], home
        print("At home:", home["members"], "left out:", home["left_out"])
        result = await call(
            s,
            admin,
            "notify",
            {
                "id": "smoke_screen",
                "message": "Screen",
                "channels": ["push", "popup"],
                "audience": at_home,
            },
        )
        print("to At home:", result["channels"], result["reasons"])
        assert result["channels"]["popup"]["sent"] >= 1, result
        assert "channel_not_accepted" not in str(result["reasons"]), result
        await call(s, admin, "clear_notifications", {"id": "smoke_screen"})
        sid = profile["subentry_id"]
        changed = await flow(
            {"handler": [eid, "recipient_profile"], "subentry_id": sid},
            {"channels": ["banner", "popup"], "home_fixed": "never"},
        )
        assert changed.get("reason") == "reconfigure_successful", changed
        await asyncio.sleep(1)
        state = await config()
        profile = next(p for p in state["profiles"] if p["person"] == person)
        assert (profile["shared_screen"], profile["home_entity"]) == (False, "never"), profile
        away = next(a for a in state["audiences"] if a["kind"] == "not_home")
        assert person in away["members"], away
        msg_id = await ws.send(
            {"type": "config_entries/subentries/delete", "entry_id": eid, "subentry_id": sid}
        )
        assert (await ws.recv(msg_id))["success"]
        print("a shared screen and a fixed answer were stored, resolved and removed")


async def channels_verify() -> None:
    """After a restart the channels are there and the message is not sent again; clean up."""
    async with aiohttp.ClientSession() as s:
        admin = await token(s, "ADMIN")
        ws = await connect(s, admin)
        eid, listed = await _channel_list(ws)
        mine = [c for c in listed if c["channel_id"] in CHANNEL_IDS]
        assert [c["problem"] for c in mine] == [None, None], mine
        # Other phases use the same stub, so only what these two channels send counts.
        again = [
            c
            for c in await stub_calls(s, admin)
            if c["service"] == "hub_stub_screen" or c["data"].get("target") == ["123"]
        ]
        assert again == [], f"sent again after a restart: {again}"
        print("clear:", await call(s, admin, "clear_notifications", {"channels": CHANNEL_IDS}))
        for channel in mine:
            msg_id = await ws.send(
                {
                    "type": "config_entries/subentries/delete",
                    "entry_id": eid,
                    "subentry_id": channel["subentry_id"],
                }
            )
            assert (await ws.recv(msg_id))["success"]
        print("custom channels survived the restart and were removed")


asyncio.run(
    {
        "create": create,
        "verify": verify,
        "conditions": conditions,
        "for_template": for_template,
        "empty_operators": empty_operators,
        "rules": rules,
        "rules_verify": rules_verify,
        "snooze": snooze,
        "snooze_verify": snooze_verify,
        "stub": stub,
        "hub_core": hub_core,
        "hub_core_verify": hub_core_verify,
        "policies": policies,
        "policies_verify": policies_verify,
        "editors": editors,
        "lanes": lanes,
        "hub_e2e": hub_e2e,
        "hub_e2e_verify": hub_e2e_verify,
        "inbox": inbox,
        "inbox_verify": inbox_verify,
        "messages": messages,
        "messages_verify": messages_verify,
        "channels": channels,
        "channels_person": channels_person,
        "channels_verify": channels_verify,
        "screens": screens,
    }[sys.argv[1]]()
)
