"""CLEARPATH CDP — WebSocket Notification Service."""
import asyncio
import json
from collections import defaultdict
from typing import Any

import structlog
from fastapi import WebSocket

from app.core.config import settings
from app.schemas.notification import NotificationCreate

log = structlog.get_logger(__name__)

class NotificationService:
    """Manages WebSocket connections and broadcasts notifications across processes using Redis."""

    def __init__(self):
        # Maps user_id to list of active WebSockets
        self.active_connections: dict[str, list[WebSocket]] = defaultdict(list)
        self.redis = None
        self.pubsub = None
        self.listener_task: asyncio.Task | None = None

    async def startup(self):
        """Initialize Redis PubSub connection if using Redis."""
        if settings.REDIS_URL.startswith("redis"):
            import redis.asyncio as aioredis
            try:
                self.redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
                self.pubsub = self.redis.pubsub()
                await self.pubsub.subscribe("cdp_notifications")
                self.listener_task = asyncio.create_task(self._listen_to_redis())
                log.info("notification_service_started", redis=True)
            except Exception as e:
                log.error("notification_service_redis_error", error=str(e))
        else:
            log.info("notification_service_started", redis=False)

    async def shutdown(self):
        """Cleanup resources."""
        if self.listener_task:
            self.listener_task.cancel()
        if self.pubsub:
            await self.pubsub.unsubscribe("cdp_notifications")
            await self.pubsub.close()
        if self.redis:
            await self.redis.close()

    async def _listen_to_redis(self):
        """Background task to listen for messages from other processes."""
        if not self.pubsub:
            return
        try:
            async for message in self.pubsub.listen():
                if message["type"] == "message":
                    try:
                        data = json.loads(message["data"])
                        user_id = data.get("user_id")
                        payload = data.get("payload")
                        if user_id and payload:
                            await self._send_to_local_connections(payload, user_id)
                        elif payload and not user_id:
                            # broadcast
                            await self._broadcast_local(payload)
                    except json.JSONDecodeError:
                        pass
        except asyncio.CancelledError:
            pass
        except Exception as e:
            log.error("notification_listener_error", error=str(e))

    async def connect(self, user_id: str, websocket: WebSocket) -> None:
        """Accept connection and store it locally."""
        await websocket.accept()
        self.active_connections[user_id].append(websocket)

    def disconnect(self, user_id: str, websocket: WebSocket) -> None:
        """Remove disconnected socket."""
        if user_id in self.active_connections:
            if websocket in self.active_connections[user_id]:
                self.active_connections[user_id].remove(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]

    async def _send_to_local_connections(self, message: dict, user_id: str) -> None:
        """Send message only to locally connected sockets for this user."""
        if user_id in self.active_connections:
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_text(json.dumps(message))
                except Exception:
                    pass

    async def _broadcast_local(self, message: dict) -> None:
        for connections in self.active_connections.values():
            for connection in connections:
                try:
                    await connection.send_text(json.dumps(message))
                except Exception:
                    pass

    async def send_personal_message(self, message: dict, user_id: str) -> None:
        """Publish message so all processes (FastAPI instances) can forward it."""
        if self.redis:
            await self.redis.publish(
                "cdp_notifications", 
                json.dumps({"user_id": user_id, "payload": message})
            )
        else:
            await self._send_to_local_connections(message, user_id)

    async def broadcast(self, message: dict) -> None:
        """Publish message to all connected clients across all processes."""
        if self.redis:
            await self.redis.publish(
                "cdp_notifications", 
                json.dumps({"payload": message})
            )
        else:
            await self._broadcast_local(message)

    async def send_notification(self, user_id: str, notification: NotificationCreate, notif_id: str) -> None:
        """Send standardized notification event."""
        event = {
            "type": "NOTIFICATION",
            "payload": {
                "id": notif_id,
                "type": notification.type,
                "title": notification.title,
                "message": notification.message,
            }
        }
        await self.send_personal_message(event, user_id)

    async def send_ocr_progress(self, user_id: str, document_id: str, progress: int, stage: str) -> None:
        """Send OCR progress update."""
        event = {
            "type": "OCR_PROGRESS",
            "payload": {
                "document_id": document_id,
                "progress": progress,
                "stage": stage,
            }
        }
        await self.send_personal_message(event, user_id)


# Singleton instance
notification_service = NotificationService()
