import styles from './Button.module.css';

export function Button({ children, variant = 'primary', type = 'button', onClick, disabled }) {
  return (
    <button
      type={type}
      className={`${styles.button} ${styles[variant]}`}
      onClick={onClick}
      disabled={disabled}
    >
      {children}
    </button>
  );
}
