import { Button } from '../ui/Button';

const LABELS = {
  search: 'Поиск',
  is_completed: 'Статус',
  category_id: 'Категория',
  priority: 'Приоритет',
  due_after: 'Срок от',
  due_before: 'Срок до',
};

const PRIORITY_LABELS = { high: 'Высокий', medium: 'Средний', low: 'Низкий' };

function displayValue(key, value, categories) {
  if (key === 'category_id') {
    const category = categories.find((c) => String(c.id) === String(value));
    return category ? category.name : value;
  }
  if (key === 'is_completed') {
    return value === 'true' ? 'Выполненные' : value === 'false' ? 'Активные' : value;
  }
  if (key === 'priority') {
    return PRIORITY_LABELS[value] ?? value;
  }
  return String(value);
}

// Лента активных фильтров (слайд 11): крестик — удаление одного, «Очистить все» — подряд.
export function ActiveFilters({ filters, categories = [], onRemove, onClearAll }) {
  const active = Object.entries(filters).filter(([, value]) => value !== '' && value !== undefined);
  if (active.length === 0) return null;

  return (
    <div className="active-filters">
      {active.map(([key, value]) => (
        <span key={key} className="filter-chip">
          {LABELS[key]}: {displayValue(key, value, categories)}
          <button onClick={() => onRemove(key)} aria-label={`Убрать ${LABELS[key]}`}>×</button>
        </span>
      ))}
      <Button variant="secondary" onClick={onClearAll}>Очистить все</Button>
    </div>
  );
}