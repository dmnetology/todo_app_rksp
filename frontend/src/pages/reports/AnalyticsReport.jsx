import { useCallback, useEffect, useState } from 'react';
import { reportsApi } from '../../api/reports';
import { useNotification } from '../../components/notification/NotificationContext';
import { describeApiError } from '../../utils/apiErrorHandler';
import { ReportFilters } from './ReportFilters';
import { ExportButtons } from './ExportButtons';
import { ChartContainer } from '../../components/reports/ChartContainer';
import { Table } from '../../components/ui/Table';

export default function AnalyticsReport() {
  const [dateFrom, setDateFrom] = useState(() => thirtyDaysAgo());
  const [dateTo, setDateTo] = useState(() => todayIso());
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const showNotification = useNotification();

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await reportsApi.getCategoryPerformance(dateFrom, dateTo);
      setRows(data);
      if (data.length === 0) showNotification('За период данных нет', 'info');
    } catch (err) {
      setError(err.body?.detail ?? 'Нет соединения с сервером');
    } finally {
      setLoading(false);
    }
  }, [dateFrom, dateTo]);

  useEffect(() => {
    load();
  }, [load]);

  const columns = [
    { key: 'name', header: 'Категория', render: (row) => row.name ?? 'Без категории' },
    { key: 'tasks', header: 'Задач' },
    { key: 'completed', header: 'Выполнено' },
    { key: 'actual_minutes', header: 'Факт, мин', render: (row) => row.actual_minutes.toLocaleString('ru-RU') },
    { key: 'avg_actual_minutes', header: 'Среднее, мин', render: (row) => (row.avg_actual_minutes == null ? '—' : row.avg_actual_minutes.toLocaleString('ru-RU')) },
    { key: 'completion_rate', header: 'Доля выполнения', render: (row) => `${Math.round(row.completion_rate * 100)}%` },
  ];

  return (
    <div>
      <h1>Продуктивность по категориям</h1>
      <ReportFilters dateFrom={dateFrom} dateTo={dateTo}
        onChangeFrom={setDateFrom} onChangeTo={setDateTo} />
      <ExportButtons dateFrom={dateFrom} dateTo={dateTo}
        handleError={(message) => showNotification(message, 'error')} />
      <ChartContainer loading={loading} error={error} onRetry={load}>
        <Table columns={columns} data={rows} />
      </ChartContainer>
    </div>
  );
}

function todayIso() {
  return new Date().toISOString().slice(0, 10);
}
function thirtyDaysAgo() {
  const date = new Date(Date.now() - 29 * 24 * 60 * 60 * 1000);
  return date.toISOString().slice(0, 10);
}
