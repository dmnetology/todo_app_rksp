import styles from './KPICard.module.css';

export function KPICard({ title, value }) {
  return (
    <div className={styles.card}>
      <span className={styles.title}>{title}</span>
      <div className={styles.value}>{value}</div>
    </div>
  );
}
