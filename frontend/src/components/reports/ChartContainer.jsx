import styles from './ChartContainer.module.css';

export function ChartContainer({ loading, error, children, onRetry }) {
  if (loading) {
    return (
      <div className={styles.state}>
        <div className={styles.spinner} />
        <p>Загрузка данных...</p>
      </div>
    );
  }
  if (error) {
    return (
      <div className={styles.state}>
        <p className={styles.error}>{error}</p>
        {onRetry && <button className={styles.retry} onClick={onRetry}>Повторить</button>}
      </div>
    );
  }
  return children;
}
