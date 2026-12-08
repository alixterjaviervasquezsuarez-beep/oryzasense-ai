from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.services.ws_manager import ws_manager

router = APIRouter(tags=["WebSocket Telemetría"])


@router.websocket("/ws/telemetry")
async def telemetry_websocket(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        await websocket.send_json(
            {"event": "connected", "data": {"status": "online", "service": "OryzaSense Telemetry"}}
        )
        while True:
            # Keep connection alive; optionally respond to client ping
            msg = await websocket.receive_text()
            if msg == "ping":
                await websocket.send_json({"event": "pong", "data": {"ok": True}})
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception:
        ws_manager.disconnect(websocket)
