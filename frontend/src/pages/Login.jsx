// Login.jsx — вход с возвратом на исходный маршрут (from).
import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Input } from '../components/ui/Input';
import { Button } from '../components/ui/Button';

export default function Login() {
  const navigate = useNavigate();
  const location = useLocation();
  const { login } = useAuth();
  const [form, setForm] = useState({ login: '', password: '' });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const from = location.state?.from?.pathname ?? '/tasks';

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await login(form.login, form.password);
      navigate(from, { replace: true });
    } catch (err) {
      setError(err.body?.detail ?? 'Ошибка входа'); // 401 — «Incorrect login or password»
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-page">
      <h1>Вход в систему</h1>
      {error && <div className="error-message">{error}</div>}
      <form onSubmit={handleSubmit}>
        <Input label="Логин (электронная почта)" type="email" value={form.login}
          onChange={(value) => setForm({ ...form, login: value })} required />
        <Input label="Пароль" type="password" value={form.password}
          onChange={(value) => setForm({ ...form, password: value })} required />
        <Button type="submit" disabled={loading}>{loading ? 'Вход...' : 'Войти'}</Button>
      </form>
      <p>Нет учётной записи? <Link to="/register">Зарегистрироваться</Link></p>
    </div>
  );
}
