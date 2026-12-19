import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect

app = FastAPI()

GRID = 20
MAX_PLAYERS = 3
SPAWNS = [(5, 10), (10, 10), (15, 10)]
COLORS = ["dodgerblue", "tomato", "limegreen"]

players = {}      # slot -> player data
connections = {}  # slot -> websocket


@app.get("/")
def home():
    return {"message": "Bottle Guard server is running"}


async def broadcast():
    message = json.dumps({
        "type": "state_snapshot",
        "players": list(players.values()),
    })
    for ws in list(connections.values()):
        try:
            await ws.send_text(message)
        except Exception:
            pass


def tile_taken(x, y, my_slot):
    return any(
        p["x"] == x and p["y"] == y
        for slot, p in players.items()
        if slot != my_slot
    )


@app.websocket("/ws")
async def websocket_game(websocket: WebSocket):
    await websocket.accept()

    slot = next((i for i in range(MAX_PLAYERS) if i not in players), None)
    if slot is None:
        await websocket.send_text(json.dumps({
            "type": "error",
            "message": "Room full (3 players max)",
        }))
        await websocket.close()
        return

    x, y = SPAWNS[slot]
    players[slot] = {"id": slot, "x": x, "y": y, "color": COLORS[slot]}
    connections[slot] = websocket

    await websocket.send_text(json.dumps({"type": "welcome", "id": slot}))
    await broadcast()

    try:
        while True:
            raw = await websocket.receive_text()
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                continue

            if data.get("type") == "input_move":
                dx = data.get("dx", 0)
                dy = data.get("dy", 0)
                if dx in (-1, 0, 1) and dy in (-1, 0, 1):
                    me = players[slot]
                    new_x = max(0, min(GRID - 1, me["x"] + dx))
                    new_y = max(0, min(GRID - 1, me["y"] + dy))
                    if not tile_taken(new_x, new_y, slot):
                        me["x"] = new_x
                        me["y"] = new_y
                        await broadcast()
    except WebSocketDisconnect:
        pass
    finally:
        players.pop(slot, None)
        connections.pop(slot, None)
        await broadcast()