import { NavLink, useNavigate } from 'react-router-dom';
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
  const navClass = ({ isActive }) => `${styles.navLink}${isActive ? ` ${styles.active}` : ''}`;
  return (
    <div className={styles.layout}>
      <header className={styles.header}>
        <nav className={styles.nav}>
          <NavLink to="/" className={navClass}>Главная</NavLink>
          <NavLink to="/tasks" className={navClass}>Задачи</NavLink>
          <NavLink to="/categories" className={navClass}>Категории</NavLink>
          <NavLink to="/dashboard" className={navClass}>Дашборд</NavLink>
          <NavLink to="/reports/analytics" className={navClass}>Отчёты</NavLink>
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