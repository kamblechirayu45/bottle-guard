from fastapi import FastAPI, WebSocket, WebSocketDisconnect

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Bottle Guard server is running"}

@app.websocket("/ws")
async def websocket_echo(websocket: WebSocket):
    await websocket.accept()
    print("Client connected")
    try:
        while True:
            message = await websocket.receive_text()
            await websocket.send_text(f"Server echo: {message}")
    except WebSocketDisconnect:
        print("Client disconnected")