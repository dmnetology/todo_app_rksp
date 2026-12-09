import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { tasksApi } from '../api/tasks';
import { Button } from '../components/ui/Button';

export default function Details() {
  const { id } = useParams();
  const [task, setTask] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    tasksApi.getById(id).then(setTask).catch((e) => setError(e.body?.detail));
  }, [id]);

  async function handleToggleStatus() {
    await tasksApi.updateStatus(task.id, !task.is_completed);
    setTask(await tasksApi.getById(task.id));
  }

  if (error) return <div className="error-message">{error}</div>;
  if (!task) return <div className="spinner">Загрузка...</div>;

  return (
    <div>
      <h1>{task.title}</h1>
      <dl>
        <dt>Приоритет</dt><dd>{task.priority}</dd>
        <dt>Категория</dt><dd>{task.category?.name ?? '—'}</dd>
        <dt>Статус</dt><dd>{task.is_completed ? 'Выполнена' : 'Активна'}</dd>
        <dt>Срок</dt><dd>{task.due_date ?? '—'}</dd>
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
