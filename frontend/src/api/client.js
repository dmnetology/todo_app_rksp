export const API_BASE_URL = 'http://localhost:8009';

function readTokens() {
  try {
    return JSON.parse(localStorage.getItem('auth_tokens'));
  } catch {
    return null;
  }
}

export function authHeader(headers = {}) {
  const tokens = readTokens();
  return tokens?.access_token
    ? { ...headers, Authorization: `Bearer ${tokens.access_token}` }
    : headers;
}

// Разбор тела ошибки в формате: {detail, error_code}.
export async function parseError(response) {
  try {
    const body = await response.json();
    return body;
  } catch {
    return { detail: response.statusText, error_code: null };
  }
}

// Обновление токен-пары при 401. Один параллельный
// 401 инициирует refresh; остальные ждут результат. При неудаче — сброс.
let refreshing = null;

async function refreshTokens() {
  const tokens = readTokens();
  if (!tokens?.refresh_token) return false;
  refreshing ??= (async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/auth/refresh`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh_token: tokens.refresh_token }),
      });
      if (!response.ok) return false;
      const updated = await response.json();
      if (!updated?.access_token || !updated?.refresh_token) return false;
      localStorage.setItem('auth_tokens', JSON.stringify(updated));
      return true;
    } catch {
      return false;
    } finally {
      refreshing = null;
    }
  })();
  return refreshing;
}

const AUTH_NO_REFRESH = ['/auth/login', '/auth/register', '/auth/refresh'];

export async function request(path, { method = 'GET', body, headers, signal } = {}) {
const requestHeaders = {
  ...(body !== undefined ? { 'Content-Type': 'application/json' } : {}),
  ...headers,
};

const options = {
  method,
  headers: authHeader(requestHeaders),
  signal,
};

if (body !== undefined) {
  options.body = JSON.stringify(body);
}

  let response = await fetch(`${API_BASE_URL}${path}`, options);
  // 401: токен истёк — обновляем пару и повторяем запрос один раз.
  if (response.status === 401 && !AUTH_NO_REFRESH.includes(path)) {
    if (await refreshTokens()) {
      response = await fetch(`${API_BASE_URL}${path}`, {
  ...options,
  headers: authHeader(requestHeaders),
});
    } else {
      // Пару обновить не удалось: сбрасываем; страница входа — работа №13.
      localStorage.removeItem('auth_tokens');
    }
  }
  if (!response.ok) {
    const error = new Error('API Error');
    error.status = response.status;
    error.body = await parseError(response);
    throw error;
  }
  if (response.status === 204) return null;
  return response.json();
}