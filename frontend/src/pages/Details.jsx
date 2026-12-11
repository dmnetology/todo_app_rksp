import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { tasksApi } from '../api/tasks';
import { Button } from '../components/ui/Button';
import { useNotification } from '../components/notification/NotificationContext';
import { describeApiError } from '../utils/apiErrorHandler';

const PRIORITY_LABELS = { high: 'Высокий', medium: 'Средний', low: 'Низкий' };

function formatDate(value) {
  if (!value) return '—';
  return new Date(value).toLocaleDateString('ru-RU');
}

export default function Details() {
  const { id } = useParams();
  const [task, setTask] = useState(null);
  const [error, setError] = useState(null);
  const showNotification = useNotification();

  useEffect(() => {
    tasksApi.getById(id).then(setTask).catch((e) => setError(describeApiError(e)));
  }, [id]);

  async function handleToggleStatus() {
    try {
      await tasksApi.updateStatus(task.id, !task.is_completed);
      setTask(await tasksApi.getById(task.id));
      showNotification('Статус обновлён', 'success');
    } catch (e) {
      showNotification(describeApiError(e), 'error');
    }
  }

  if (error) return <div className="error-message">{error}</div>;
  if (!task) return <div className="spinner">Загрузка...</div>;

  return (
    <div>
      <h1>{task.title}</h1>
      <dl>
        <dt>Приоритет</dt><dd>{PRIORITY_LABELS[task.priority] ?? task.priority}</dd>
        <dt>Категория</dt><dd>{task.category?.name ?? '—'}</dd>
        <dt>Статус</dt><dd>{task.is_completed ? 'Выполнена' : 'Активна'}</dd>
        <dt>Срок</dt><dd>{formatDate(task.due_date)}</dd>
        <dt>План / факт, мин</dt><dd>{task.estimated_minutes ?? '—'} / {task.actual_minutes ?? '—'}</dd>
        <dt>Описание</dt><dd>{task.description ?? '—'}</dd>
      </dl>
      <Button onClick={handleToggleStatus}>
        {task.is_completed ? 'Вернуть в работу' : 'Отметить выполненной'}
      </Button>
      <Link to={`/tasks/${task.id}/edit`}><Button variant="secondary">Изменить</Button></Link>
    </div>
  );
}