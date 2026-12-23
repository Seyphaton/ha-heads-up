"""The two automations that use Heads Up, for the editor shots. Stay switched off outside the shots."""
import asyncio, aiohttp
from ha import HA
S = lambda e, to: [{"trigger": "state", "entity_id": e, "to": to}]
AUTOS = {
 "leak_heads_up": {"alias": "Water leak alert, new", "triggers": S("binary_sensor.basement_leak", "on"), "actions": [{"action": "heads_up.notify", "data": {
   "title": "Water leak", "message": "Sensor in the basement reports water.", "severity": "critical", "tag": "water", "image": "/local/basement_wet.jpg", "channels": ["banner", "push", "popup"],
   "audience": "binary_sensor.heads_up_audience_at_home", "condition": {"entity_id": "binary_sensor.basement_leak", "state": "on"}}}]},
 "door_heads_up": {"alias": "Back door open", "triggers": S("binary_sensor.back_door", "on"), "actions": [{"action": "heads_up.notify", "data": {
   "title": "Back door is open", "message": "Nobody is home.", "severity": "warning", "channels": ["push", "popup"], "audience": "binary_sensor.heads_up_audience_last_to_leave"}}]},
}
async def main():
    async with aiohttp.ClientSession() as s:
        ha = await HA.login(s, "mia")
        for i, a in AUTOS.items(): await ha.post(f"config/automation/config/{i}", a)
asyncio.run(main())
