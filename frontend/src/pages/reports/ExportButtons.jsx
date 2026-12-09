// ExportButtons.jsx — Blob-скачивание (слайд 11, 15).
import { reportsApi } from '../../api/reports';

// Blob: createObjectURL → link.download → click → revokeObjectURL;
// у blob-адреса не работает window.location.href (слайд 15).
function downloadBlob(blob, filename) {
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  window.URL.revokeObjectURL(url);
}

export function ExportButtons({ dateFrom, dateTo, handleError }) {
  async function exportCSV() {
    try {
      downloadBlob(await reportsApi.exportCSV(dateFrom, dateTo), 'category_performance.csv');
    } catch (err) {
      handleError(err.body?.detail ?? 'Ошибка экспорта в CSV');
    }
  }
  async function exportExcel() {
    try {
      downloadBlob(await reportsApi.exportExcel(dateFrom, dateTo), 'category_performance.xlsx');
    } catch (err) {
      handleError(err.body?.detail ?? 'Ошибка экспорта в Excel');
    }
  }
  async function downloadPDF() {
    try {
      downloadBlob(
        await reportsApi.downloadTasksSummaryPDF(dateFrom, dateTo),
        `tasks_summary_${dateFrom}_${dateTo}.pdf`
      );
    } catch (err) {
      handleError(err.body?.detail ?? 'Ошибка генерации PDF');
    }
  }

  return (
    <div className="export-buttons">
      <button className="btn-secondary" onClick={exportCSV}>Экспорт в CSV</button>
      <button className="btn-secondary" onClick={exportExcel}>Экспорт в Excel</button>
      <button className="btn-primary" onClick={downloadPDF}>Скачать справку (PDF)</button>
    </div>
  );
}
