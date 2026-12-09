import { Button } from '../ui/Button';

const LABELS = {
  search: 'Поиск',
  is_completed: 'Статус',
  category_id: 'Категория',
  priority: 'Приоритет',
  due_after: 'Срок от',
  due_before: 'Срок до',
};

// Лента активных фильтров (слайд 11): крестик — удаление одного, «Очистить все» — подряд.
export function ActiveFilters({ filters, onRemove, onClearAll }) {
  const active = Object.entries(filters).filter(([, value]) => value !== '' && value !== undefined);
  if (active.length === 0) return null;

  return (
    <div className="active-filters">
      {active.map(([key, value]) => (
        <span key={key} className="filter-chip">
          {LABELS[key]}: {String(value)}
          <button onClick={() => onRemove(key)} aria-label={`Убрать ${LABELS[key]}`}>×</button>
        </span>
      ))}
      <Button variant="secondary" onClick={onClearAll}>Очистить все</Button>
    </div>
  );
}
