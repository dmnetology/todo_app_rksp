// Сортировка через UI таблицы (слайд 10): активное поле — направление.
export function SortableHeader({ field, title, currentSort, onSort }) {
  const isActive = currentSort.by === field;
  const icon = isActive ? (currentSort.order === 'asc' ? '↑' : '↓') : '⇅';
  return (
    <span
      onClick={() => onSort(field)}
      style={{ cursor: 'pointer', userSelect: 'none' }}
      role="button"
    >
      {title} <span className="sort-icon">{icon}</span>
    </span>
  );
}
