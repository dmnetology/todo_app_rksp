// Register.jsx — страница регистрации (закрывает отсутствие регистрации).
import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Input } from '../components/ui/Input';
import { Button } from '../components/ui/Button';

export default function Register() {
  const navigate = useNavigate();
  const { register } = useAuth();
  const [form, setForm] = useState({ firstName: '', lastName: '', login: '', password: '', password2: '' });
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);

  function validate() {
    const found = {};
    if (form.password.length < 8) found.password = 'Пароль — минимум 8 символов';
    if (form.password !== form.password2) found.password2 = 'Пароли не совпадают';
    return found;
  }

  async function handleSubmit(e) {
    e.preventDefault();
    const found = validate();
    if (Object.keys(found).length > 0) {
      setErrors(found);
      return;
    }
    setLoading(true);
    try {
      await register({
        login: form.login,
        first_name: form.firstName,
        last_name: form.lastName,
        password: form.password,
      });
      navigate('/tasks', { replace: true });
    } catch (err) {
      setErrors({ general: err.body?.detail ?? 'Ошибка регистрации' }); // 409 дубликат логина
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-page">
      <h1>Регистрация</h1>
      {errors.general && <div className="error-message">{errors.general}</div>}
      <form onSubmit={handleSubmit}>
        <Input label="Имя" value={form.firstName} onChange={(value) => setForm({ ...form, firstName: value })} required />
        <Input label="Фамилия" value={form.lastName} onChange={(value) => setForm({ ...form, lastName: value })} required />
        <Input label="Логин (электронная почта)" type="email" value={form.login}
          onChange={(value) => setForm({ ...form, login: value })} required />
        <Input label="Пароль" type="password" value={form.password}
          onChange={(value) => setForm({ ...form, password: value })} error={errors.password} required />
        <Input label="Повтор пароля" type="password" value={form.password2}
          onChange={(value) => setForm({ ...form, password2: value })} error={errors.password2} required />
        <Button type="submit" disabled={loading}>{loading ? 'Регистрация...' : 'Создать учётную запись'}</Button>
      </form>
      <p>Уже есть учётная запись? <Link to="/login">Войти</Link></p>
    </div>
  );
}
