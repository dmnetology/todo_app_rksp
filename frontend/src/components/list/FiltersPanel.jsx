import { Input } from '../ui/Input';
import { Button } from '../ui/Button';

// Состав фильтров — таблица 1.2: текст (debounce в А.2), select-ы, диапазон срока.
export function FiltersPanel({ filters, categories, onChange, onReset }) {
  function setField(key, value) {
    onChange({ [key]: value });
  }
  return (
    <div className="filters-panel">
      <Input
        label="Поиск (название и описание)"
        value={filters.search}
        onChange={(value) => setField('search', value)}
        placeholder="Не менее 2 символов"
      />
      <label>
        Статус
        <select value={filters.is_completed} onChange={(e) => setField('is_completed', e.target.value)}>
          <option value="">Все</option>
          <option value="false">Активные</option>
          <option value="true">Выполненные</option>
        </select>
      </label>
      <label>
        Категория
        <select value={filters.category_id} onChange={(e) => setField('category_id', e.target.value)}>
          <option value="">Все</option>
          {categories.map((category) => (
            <option key={category.id} value={category.id}>{category.name}</option>
          ))}
        </select>
      </label>
      <label>
        Приоритет
        <select value={filters.priority} onChange={(e) => setField('priority', e.target.value)}>
          <option value="">Все</option>
          <option value="high">Высокий</option>
          <option value="medium">Средний</option>
          <option value="low">Низкий</option>
        </select>
      </label>
      <label>
        Срок от
        <input type="date" value={filters.due_after} onChange={(e) => setField('due_after', e.target.value)} />
      </label>
      <label>
        Срок до
        <input type="date" value={filters.due_before} onChange={(e) => setField('due_before', e.target.value)} />
      </label>
      <Button variant="secondary" onClick={onReset}>Сбросить фильтры</Button>
    </div>
  );
}
