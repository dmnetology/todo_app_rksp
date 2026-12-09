// ReportFilters.jsx — период и пресеты (слайд 10).
export function ReportFilters({ dateFrom, dateTo, onChangeFrom, onChangeTo }) {
  function setPreset(days) {
    onChangeFrom(new Date(Date.now() - days * 24 * 60 * 60 * 1000).toISOString().slice(0, 10));
    onChangeTo(new Date().toISOString().slice(0, 10));
  }
  return (
    <div className="report-filters">
      <label>
        Период от
        <input type="date" value={dateFrom} onChange={(e) => onChangeFrom(e.target.value)} />
      </label>
      <label>
        Период до
        <input type="date" value={dateTo} onChange={(e) => onChangeTo(e.target.value)} />
      </label>
      <button onClick={() => setPreset(29)}>Последние 30 дней</button>
      <button onClick={() => {
        const year = new Date().getFullYear();
        onChangeFrom(`${year}-01-01`);
        onChangeTo(`${year}-12-31`);
      }}>Текущий год</button>
    </div>
  );
}
