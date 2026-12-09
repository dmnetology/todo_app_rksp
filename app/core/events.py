# Простая шина событий в памяти приложения.
import asyncio

_subscriptions: dict[int, list[asyncio.Queue]] = {}


def subscribe(user_id: int) -> asyncio.Queue:
    queue: asyncio.Queue = asyncio.Queue()
    _subscriptions.setdefault(user_id, []).append(queue)
    return queue


def unsubscribe(user_id: int, queue: asyncio.Queue) -> None:
    queues = _subscriptions.get(user_id, [])
    if queue in queues:
        queues.remove(queue)


def publish(user_id: int, event_type: str, payload: dict) -> None:
    for queue in _subscriptions.get(user_id, []):
        queue.put_nowait({"type": event_type, "payload": payload})


def notify_assignment_event(user_id: int, event: str, payload: dict) -> None:
    """Публикация события поручения — вызывается после commit (листинг А.2)."""
    publish(user_id, event, payload)
