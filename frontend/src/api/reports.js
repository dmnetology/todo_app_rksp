// JSON и blob-запросы поверх клиента работы №8.
import { API_BASE_URL, authHeader, request } from './client';

export const reportsApi = {
  getKPI: (period) => request(`/reports/dashboard/kpi?period=${period}`),
  getCompletionChart: (period) => request(`/reports/dashboard/completion-chart?period=${period}`),
  getTopCategories: (limit = 5) => request(`/reports/dashboard/top-categories?limit=${limit}`),
  getCategoryPerformance: (dateFrom, dateTo) =>
    request(
      `/reports/analytics/category-performance?date_from=${dateFrom}&date_to=${dateTo}`
    ),

  // Файлы приходят Blob'ом: response.blob() вместо JSON-разбора (слайд 15).
  async exportCSV(dateFrom, dateTo) {
    const response = await fetch(
      `${API_BASE_URL}/reports/analytics/category-performance/csv?date_from=${dateFrom}&date_to=${dateTo}`,
      { headers: authHeader() }
    );
    if (!response.ok) throw await toApiError(response);
    return response.blob();
  },
  async exportExcel(dateFrom, dateTo) {
    const response = await fetch(
      `${API_BASE_URL}/reports/analytics/category-performance/excel?date_from=${dateFrom}&date_to=${dateTo}`,
      { headers: authHeader() }
    );
    if (!response.ok) throw await toApiError(response);
    return response.blob();
  },
  async downloadTasksSummaryPDF(dateFrom, dateTo) {
    const response = await fetch(
      `${API_BASE_URL}/reports/documents/tasks-summary/pdf?date_from=${dateFrom}&date_to=${dateTo}`,
      { headers: authHeader() }
    );
    if (!response.ok) throw await toApiError(response);
    return response.blob();
  },
};

async function toApiError(response) {
  const error = new Error('API Error');
  error.status = response.status;
  try {
    error.body = await response.json();
  } catch {
    error.body = { detail: response.statusText };
  }
  return error;
}
