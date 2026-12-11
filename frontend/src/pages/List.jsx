// List.jsx — состояние и эффект; разметка собирает А.3–А.5.
import { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { useTaskList } from '../context/TaskContext';
import { categoriesApi } from '../api/categories';
import { useDebounce } from '../hooks/useDebounce';
import { FiltersPanel } from '../components/list/FiltersPanel';
import { ActiveFilters } from '../components/list/ActiveFilters';
import { SortableHeader } from '../components/list/SortableHeader';
import { Table } from '../components/ui/Table';
import { Button } from '../components/ui/Button';

const EMPTY_FILTERS = {
  search: '',
  is_completed: '',
  category_id: '',
  priority: '',
  due_after: '',
  due_before: '',
};

const PRIORITY_LABELS = { high: 'Высокий', medium: 'Средний', low: 'Низкий' };

function formatDate(value) {
  if (!value) return '—';
  return new Date(value).toLocaleDateString('ru-RU');
}

export default function List() {
  const { tasks, loading, loadTasks } = useTaskList();
  const [searchParams, setSearchParams] = useSearchParams();
  const [sort, setSort] = useState({ by: 'created_at', order: 'asc' });
  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [error, setError] = useState(null);
  const [categories, setCategories] = useState([]);

  // Инициализация фильтров из URL (shareable state — ссылка с фильтрами).
  const [filters, setFilters] = useState(() => {
    const initial = { ...EMPTY_FILTERS };
    Object.keys(EMPTY_FILTERS).forEach((key) => {
      const value = searchParams.get(key);
      if (value !== null) initial[key] = value;
    });
    return initial;
  });
  const debouncedSearch = useDebounce(filters.search, 500); // слайд 5

  // URL отражает состояние фильтров (доля ссылки — shareable state).
  useEffect(() => {
    const params = new URLSearchParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (value !== '' && value !== undefined) params.set(key, String(value));
    });
    Object.entries(sort).forEach(([key, value]) => {
      if (!(key === 'by' && value === 'created_at') && !(key === 'order' && value === 'asc')) {
        params.set(key === 'by' ? 'sort_by' : 'sort_order', String(value));
      }
    });
    setSearchParams(params, { replace: true });
  }, [filters, sort, setSearchParams]);

  // Эффект загрузки: фильтры, debounce-поиск, пагинация и сортировка.
  useEffect(() => {
    categoriesApi.getAll().then(setCategories).catch(() => setCategories([]));
  }, []);

  useEffect(() => {
    setError(null);
    loadTasks({
      page,
      per_page: 10,
      sort_by: sort.by,
      sort_order: sort.order,
      // Подстрока короче 2 символов не отправляется (min_length=2 работы №6).
      search: debouncedSearch.trim().length >= 2 ? debouncedSearch.trim() : undefined,
      is_completed: filters.is_completed === '' ? undefined : filters.is_completed,
      category_id: filters.category_id || undefined,
      priority: filters.priority || undefined,
      due_after: filters.due_after ? filters.due_after + 'T00:00:00' : undefined,
      due_before: filters.due_before ? filters.due_before + 'T23:59:59' : undefined,
    })
      .then((data) => {
        setTotal(data.total);
        setTotalPages(data.total_pages);
      })
      .catch((e) => setError(e.body?.detail ?? 'Нет соединения с сервером'));
  }, [page, sort, debouncedSearch, filters.is_completed, filters.category_id, filters.priority, filters.due_after, filters.due_before]);

  // Изменение фильтров или сортировки — сброс пагинации (слайд 6).
  function setFiltersWithReset(next) {
    setFilters(prev => ({ ...prev, ...next })); // без прямой мутации
    setPage(1);
  }
  function handleSort(field) {
    setSort(prev =>
      prev.by === field
        ? { by: field, order: prev.order === 'asc' ? 'desc' : 'asc' }
        : { by: field, order: 'asc' }
    );
    setPage(1);
  }
  function resetAll() {
    setFilters(EMPTY_FILTERS);
    setSort({ by: 'created_at', order: 'asc' });
    setPage(1);
  }

  const columns = [
    {
      key: 'priority',
      header: <SortableHeader field="priority" title="Приоритет" currentSort={sort} onSort={handleSort} />,
      render: (row) => PRIORITY_LABELS[row.priority] ?? row.priority,
    },
    { key: 'category', header: 'Категория', render: (row) => (row.category ? row.category.name : '—') },
    {
      key: 'title',
      header: <SortableHeader field="title" title="Название" currentSort={sort} onSort={handleSort} />,
    },
    {
      key: 'due_date',
      header: <SortableHeader field="due_date" title="Срок" currentSort={sort} onSort={handleSort} />,
      render: (row) => formatDate(row.due_date),
    },
    { key: 'is_completed', header: 'Статус', render: (row) => (row.is_completed ? 'Выполнена' : 'Активна') },
  ];

  return (
    <div>
      <h1>Задачи</h1>
      <Link to="/tasks/new"><Button>Добавить задачу</Button></Link>
      {error && <div className="error-message">{error}</div>}
      <FiltersPanel filters={filters} categories={categories} onChange={setFiltersWithReset} onReset={resetAll} />
      <ActiveFilters filters={filters} categories={categories} onRemove={(key) => setFiltersWithReset({ [key]: EMPTY_FILTERS[key] })} onClearAll={resetAll} />
      {loading ? (
        <div className="spinner">Загрузка...</div>
      ) : total === 0 ? (
        <div className="empty-state">
          <p>Задачи не найдены</p>
          <p>Измените параметры фильтра или сбросьте их.</p>
          <Button onClick={resetAll}>Сбросить фильтры</Button>
        </div>
      ) : (
        <>
          <Table columns={columns} data={tasks} />
          <div className="pagination">
            <Button onClick={() => setPage((p) => Math.max(1, p - 1))} disabled={page === 1}>Назад</Button>
            <span>Страница {page} из {totalPages} (всего {total})</span>
            <Button onClick={() => setPage((p) => p + 1)} disabled={page === totalPages}>Вперед</Button>
          </div>
        </>
      )}
    </div>
  );
}