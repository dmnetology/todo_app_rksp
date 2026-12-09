import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import styles from './Layout.module.css';
import { useAuth } from '../../context/AuthContext';

function AuthActions() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  return user ? (
    <button
      onClick={() => {
        logout();
        navigate('/login');
      }}
    >
      Выйти
    </button>
  ) : (
    <NavLink to="/login">Войти</NavLink>
  );
}

export function Layout({ children }) {
  return (
    <div className={styles.layout}>
      <header className={styles.header}>
        <nav className={styles.nav}>
          <NavLink to="/" className={styles.navLink}>Главная</NavLink>
          <NavLink to="/tasks" className={styles.navLink}>Задачи</NavLink>
          <NavLink to="/categories" className={styles.navLink}>Категории</NavLink>
          <NavLink to="/dashboard" className={styles.navLink}>Дашборд</NavLink>
          <NavLink to="/reports/analytics" className={styles.navLink}>Отчёты</NavLink>
          <AuthActions />
        </nav>
      </header>
      <main className={styles.mainContent}>{children}</main>
      <footer className={styles.footer}>
        <p>© Task Tracker</p>
      </footer>
    </div>
  );
}
