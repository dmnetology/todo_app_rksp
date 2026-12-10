// Categories.jsx — CRUD категорий (контракт работы №4).
import { useEffect, useState } from 'react';
import { categoriesApi } from '../api/categories';
import { Table } from '../components/ui/Table';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { useNotification } from '../components/notification/NotificationContext';
import { describeApiError } from '../utils/apiErrorHandler';

export default function Categories() {
  const [categories, setCategories] = useState([]);
  const [name, setName] = useState('');
  const showNotification = useNotification();

  function reload() {
    categoriesApi.getAll().then(setCategories).catch((e) => showNotification(describeApiError(e), 'error'));
  }
  useEffect(reload, []);

  async function handleCreate(e) {
    e.preventDefault();
    try {
      await categoriesApi.create({ name });
      setName('');
      showNotification('Категория создана', 'success');
    } catch (err) {
      showNotification(describeApiError(err), 'error'); // 409 {detail, error_code} работы №5
    } finally {
      reload();
    }
  }

  async function handleDelete(row) {
    if (!window.confirm(`Удалить категорию «${row.name}»?`)) return;
    try {
      await categoriesApi.delete(row.id);
      showNotification('Категория удалена', 'success');
    } catch (err) {
      showNotification(describeApiError(err), 'error');
    } finally {
      reload();
    }
  }

  return (
    <div>
      <h1>Категории</h1>
      <form onSubmit={handleCreate} className="category-form">
        <Input label="Название" value={name} onChange={setName} required />
        <Button type="submit">Добавить</Button>
      </form>
      <Table
        columns={[
          { key: 'name', header: 'Название' },
          {
            key: 'actions',
            header: 'Действия',
            render: (row) => (
              <Button variant="danger" onClick={() => handleDelete(row)}>Удалить</Button>
            ),
          },
        ]}
        data={categories}
      />
    </div>
  );
}