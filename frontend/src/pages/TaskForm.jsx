import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { tasksApi } from '../api/tasks';
import { categoriesApi } from '../api/categories';
import { Input } from '../components/ui/Input';
import { Button } from '../components/ui/Button';
import { useNotification } from '../components/notification/NotificationContext';
import { describeApiError } from '../utils/apiErrorHandler';

export default function TaskForm() {
  const { id } = useParams();
  const isEdit = !!id;
  const navigate = useNavigate();
  const showNotification = useNotification();
  const [form, setForm] = useState({
    title: '',
    description: '',
    priority: 'medium',
    category_id: '',
    due_date: '',
    estimated_minutes: '',
  });
  const [categories, setCategories] = useState([]);
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    categoriesApi.getAll().then(setCategories).catch(() => setCategories([]));
    if (isEdit) {
      tasksApi.getById(id).then((task) =>
        setForm({
          title: task.title,
          description: task.description ?? '',
          priority: task.priority,
          category_id: task.category_id ?? '',
          due_date: task.due_date ?? '',
          estimated_minutes: task.estimated_minutes ?? '',
        })
      ).catch((e) => setErrors({ general: describeApiError(e) }));
    }
  }, [id, isEdit]);

  // Клиентская валидация — дублирует правила сервера (работа №4).
  function validate() {
    const next = {};
    if (form.title.trim().length < 2) next.title = 'Название — минимум 2 символа';
    if (form.estimated_minutes && Number(form.estimated_minutes) <= 0) {
      next.estimated_minutes = 'Длительность должна быть положительной'; // CHECK > 0 — схема работы №2
    }
    return next;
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
      const payload = {
        ...form,
        category_id: form.category_id || null,
        due_date: form.due_date || null,
        estimated_minutes: form.estimated_minutes ? Number(form.estimated_minutes) : null,
      };
      const saved = isEdit
        ? await tasksApi.update(id, payload)
        : await tasksApi.create(payload);
      showNotification(isEdit ? 'Задача обновлена' : 'Задача создана', 'success');
      navigate(`/tasks/${saved.id}`);
    } catch (err) {
      setErrors({ general: describeApiError(err) });
    } finally {
      setLoading(false);
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      <h1>{isEdit ? 'Редактирование задачи' : 'Новая задача'}</h1>
      {errors.general && <div className="error-message">{errors.general}</div>}
      <Input label="Название" value={form.title} error={errors.title}
        onChange={(value) => setForm({ ...form, title: value })} required />
      <Input label="Описание" value={form.description}
        onChange={(value) => setForm({ ...form, description: value })} />
      <label>
        Приоритет
        <select value={form.priority} onChange={(e) => setForm({ ...form, priority: e.target.value })}>
          <option value="low">Низкий</option>
          <option value="medium">Средний</option>
          <option value="high">Высокий</option>
        </select>
      </label>
      <label>
        Категория
        <select value={form.category_id} onChange={(e) => setForm({ ...form, category_id: e.target.value })}>
          <option value="">Без категории</option>
          {categories.map((category) => (
            <option key={category.id} value={category.id}>{category.name}</option>
          ))}
        </select>
      </label>
      <Input label="Срок" type="date" value={form.due_date}
        onChange={(value) => setForm({ ...form, due_date: value })} />
      <Input label="Плановая длительность (мин)" type="number" value={form.estimated_minutes}
        onChange={(value) => setForm({ ...form, estimated_minutes: value })} error={errors.estimated_minutes} />
      <Button type="submit" disabled={loading}>{loading ? 'Сохранение...' : 'Сохранить'}</Button>
    </form>
  );
}