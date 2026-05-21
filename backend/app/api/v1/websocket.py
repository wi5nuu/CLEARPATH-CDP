"""CLEARPATH CDP — WebSocket Router."""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.security import JWTManager
from app.services.notification_service import notification_service

router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, token: str):
    """
    WebSocket endpoint for real-time notifications (OCR progress, CEISA updates).
    Client must pass JWT token in query string: ?token=ey...
    """
    user_id = None
    try:
        payload = JWTManager.decode_token(token)
        user_id = payload.get("sub")
        if not user_id:
            await websocket.close(code=1008)
            return
            
        await notification_service.connect(user_id, websocket)
        
        # Keep connection alive
        while True:
            data = await websocket.receive_text()
            # Handle ping/pong if necessary, or just ignore client messages
            if data == "ping":
                await websocket.send_text("pong")
                
    except WebSocketDisconnect:
        if user_id:
            notification_service.disconnect(user_id, websocket)
    except Exception:
        await websocket.close(code=1008)
