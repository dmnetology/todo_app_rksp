// utils/authStorage.js — тот же ключ auth_tokens, что читает
// api-клиент работы №8 (Bearer и токен-обновление уже готовы).
export const authStorage = {
  getPair: () => JSON.parse(localStorage.getItem('auth_tokens') ?? 'null'),
  setPair: (pair) => localStorage.setItem('auth_tokens', JSON.stringify(pair)),
  removePair: () => localStorage.removeItem('auth_tokens'),
  isAuthenticated: () => authStorage.getPair() !== null,
};
