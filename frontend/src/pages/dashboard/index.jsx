// pages/dashboard/index.jsx — 4 карточки + график + период + SSE-обновление.
import { useCallback, useEffect, useState } from 'react';
import { reportsApi } from '../../api/reports';
import { openEventChannel } from '../../utils/events';
import { KPICard } from './KPICard';
import { CompletionChart } from './CompletionChart';
import { ChartContainer } from '../../components/reports/ChartContainer';

const PERIODS = [
  { key: 'week', label: 'Неделя' },
  { key: 'month', label: 'Месяц' },
  { key: 'year', label: 'Год' },
];

export default function Dashboard() {
  const [period, setPeriod] = useState('month');
  const [kpi, setKpi] = useState(null);
  const [chartData, setChartData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [kpiData, chart] = await Promise.all([
        reportsApi.getKPI(period),
        reportsApi.getCompletionChart(period),
      ]);
      setKpi(kpiData);
      setChartData(chart);
    } catch (err) {
      setError(err.body?.detail ?? 'Нет соединения с сервером');
    } finally {
      setLoading(false);
    }
  }, [period]);

  useEffect(() => {
    load();
  }, [load]);

  // Автообновление по событиям поручений (канал работы №10).
  useEffect(() => {
    const close = openEventChannel((type) => {
      if (type === 'assignment.status_changed' || type === 'assignment.created') {
        load(); // KPI и график актуальны без ручной перезагрузки
      }
    });
    return close;
  }, [load]);

  return (
    <div>
      <h1>Дашборд</h1>
      <div className="period-selector">
        {PERIODS.map((p) => (
          <button
            key={p.key}
            onClick={() => setPeriod(p.key)}
            disabled={p.key === period}
          >
            {p.label}
          </button>
        ))}
      </div>
      {kpi && (
        <div className="kpi-grid">
          <KPICard title="Создано задач" value={kpi.created_tasks.toLocaleString('ru-RU')} />
          <KPICard title="Выполнено задач" value={kpi.completed_tasks.toLocaleString('ru-RU')} />
          <KPICard
            title="Доля выполнения"
            value={`${Math.round(kpi.completion_rate * 100)}%`}
          />
          <KPICard
            title="План / факт, мин"
            value={`${kpi.planned_minutes.toLocaleString('ru-RU')} / ${kpi.actual_minutes.toLocaleString('ru-RU')}`}
          />
        </div>
      )}
      <ChartContainer loading={loading} error={error} onRetry={load}>
        {chartData.length === 0 ? (
          <div className="empty-state">За период выполненных задач нет</div>
        ) : (
          <CompletionChart data={chartData} />
        )}
      </ChartContainer>
    </div>
  );
}
