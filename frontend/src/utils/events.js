// utils/events.js — подписка на SSE-канал работы №10: fetch-поток
// с заголовком авторизации (EventSource не умеет кастомные заголовки).
import { API_BASE_URL, authHeader } from '../api/client';

export function openEventChannel(onMessage) {
  const controller = new AbortController();
  (async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/events/notifications`, {
        headers: authHeader(),
        signal: controller.signal,
      });
      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const frames = buffer.split('\n\n');
        buffer = frames.pop();
        for (const frame of frames) {
          const type = frame.match(/^event: (.+)$/m)?.[1];
          const data = JSON.parse(frame.match(/^data: (.+)$/m)?.[1] ?? '{}');
          onMessage(type, data);
        }
      }
    } catch {
      // Отключение канала не ломает страницу: обновление по кнопке «Повторить».
    }
  })();
  return () => controller.abort();
}
