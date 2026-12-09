import styles from './Input.module.css';

export function Input({ label, type = 'text', value, onChange, error, required, placeholder }) {
  return (
    <div className={styles.wrapper}>
      <label className={styles.label}>
        {label}
        <input
          type={type}
          value={value}
          onChange={(e) => onChange(e.target.value)}
          required={required}
          placeholder={placeholder}
          className={`${styles.input} ${error ? styles.inputError : ''}`}
        />
      </label>
      {error && <span className={styles.errorMessage}>{error}</span>}
    </div>
  );
}
