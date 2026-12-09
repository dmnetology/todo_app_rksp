// components/ProtectedRoute.jsx — обёртка рабочих маршрутов.
import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export function ProtectedRoute({ children }) {
  const { ready, user } = useAuth();   // серверная проверка — основа; здесь — навигация
  const location = useLocation();
  if (!ready) {
    return <div className="page-loading">Загрузка...</div>;
  }
  if (!user) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }
  return children;
}
