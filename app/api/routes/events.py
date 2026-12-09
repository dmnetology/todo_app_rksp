# Канал потока событий (стек работы №1).
import asyncio
import json

from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse

from app.api.deps import get_current_user
from app.core.events import subscribe, unsubscribe
from app.models.user import User

router = APIRouter(tags=["events"])


@router.get("/events/notifications")
async def notifications_stream(
    request: Request,
    current_user: User = Depends(get_current_user),
):
    """SSE-канал событий текущего пользователя: уведомления приходят
    без запросов; ping каждые 15 секунд поддерживает соединение."""

    async def stream():
        queue = subscribe(current_user.id)
        try:
            connected = json.dumps({"user_id": current_user.id})
            yield f"event: connected\ndata: {connected}\n\n".encode()
            while True:
                if await request.is_disconnected():
                    return
                try:
                    message = await asyncio.wait_for(queue.get(), timeout=15)
                except asyncio.TimeoutError:
                    yield ": ping\n\n".encode()   # keep-alive
                    continue
                yield (
                    f"event: {message['type']}\n"
                    f"data: {json.dumps(message['payload'], ensure_ascii=False)}\n\n"
                ).encode()
        finally:
            unsubscribe(current_user.id, queue)

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache"},
    )
