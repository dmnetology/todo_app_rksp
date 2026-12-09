// tasks.js — по контрактам работ №4–№6.
import { request } from './client';

export const tasksApi = {
  getAll: (params = {}) => request(`/tasks${toQuery(params)}`),
  getById: (id) => request(`/tasks/${id}`),
  create: (data) => request('/tasks', { method: 'POST', body: data }),
  update: (id, data) => request(`/tasks/${id}`, { method: 'PUT', body: data }),
  updateStatus: (id, is_completed) =>
    request(`/tasks/${id}/status`, { method: 'PATCH', body: { is_completed } }),
  delete: (id) => request(`/tasks/${id}`, { method: 'DELETE' }),
  getStats: () => request('/tasks/stats'),
};

export function toQuery(params) {
  const query = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') query.set(key, String(value));
  });
  const asString = query.toString();
  return asString ? `?${asString}` : '';
}
