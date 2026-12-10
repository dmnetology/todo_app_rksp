import { createContext, useContext, useEffect, useState } from 'react';
import { authApi } from '../api/auth';
import { authStorage } from '../utils/authStorage';
import { useTaskList } from './TaskContext';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [ready, setReady] = useState(false);
  const { clear } = useTaskList();

  // При монтировании: если пара сохранена — профиль по /auth/me.
  useEffect(() => {
    if (authStorage.isAuthenticated()) {
      authApi.me()
        .then(setUser)
        .catch(() => authStorage.removePair())
        .finally(() => setReady(true));
    } else {
      setReady(true);
    }
  }, []);

  async function login(loginValue, password) {
    const response = await authApi.login({ login: loginValue, password });
    authStorage.setPair({
      access_token: response.access_token,
      refresh_token: response.refresh_token,
    });
    setUser(response.user);
  }

  async function register(data) {
    await authApi.register(data);
    await login(data.login, data.password); // регистрация → вход (слайд 16)
  }

  function logout() {
    authStorage.removePair();
    setUser(null);
    clear();
  }

  // Роль — для навигации; серверные проверки ролей — основа (задание 1.4).
  const isAdmin = user?.role?.kind === 'admin';

  return (
    <AuthContext.Provider value={{ user, ready, login, register, logout, isAdmin }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth вне AuthProvider');
  return context;
}