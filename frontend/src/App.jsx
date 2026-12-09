// App.jsx — маршруты системы (работы №7, №8, №12, №13):
// рабочие маршруты защищены; публичные: /, /login, /register, 404.
import React, { Suspense, lazy } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { Layout } from './components/layout/Layout';
import { NotificationProvider } from './components/notification/NotificationContext';
import { TaskProvider } from './context/TaskContext';
import { AuthProvider } from './context/AuthContext';
import { ProtectedRoute } from './components/ProtectedRoute';
import NotFound from './pages/NotFound';

const Home = lazy(() => import('./pages/Home'));
const List = lazy(() => import('./pages/List'));
const Details = lazy(() => import('./pages/Details'));
const TaskForm = lazy(() => import('./pages/TaskForm'));
const Categories = lazy(() => import('./pages/Categories'));
const Dashboard = lazy(() => import('./pages/dashboard'));
const AnalyticsReport = lazy(() => import('./pages/reports/AnalyticsReport'));
const Login = lazy(() => import('./pages/Login'));
const Register = lazy(() => import('./pages/Register'));

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <NotificationProvider>
          <TaskProvider>
            <Layout>
              <Suspense fallback={<div className="page-loading">Загрузка...</div>}>
                <Routes>
                  <Route path="/" element={<Home />} />
                  <Route path="/login" element={<Login />} />
                  <Route path="/register" element={<Register />} />
                  <Route path="/tasks" element={<ProtectedRoute><List /></ProtectedRoute>} />
                  <Route path="/tasks/new" element={<ProtectedRoute><TaskForm /></ProtectedRoute>} />
                  <Route path="/tasks/:id/edit" element={<ProtectedRoute><TaskForm /></ProtectedRoute>} />
                  <Route path="/tasks/:id" element={<ProtectedRoute><Details /></ProtectedRoute>} />
                  <Route path="/categories" element={<ProtectedRoute><Categories /></ProtectedRoute>} />
                  <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
                  <Route path="/reports/analytics" element={<ProtectedRoute><AnalyticsReport /></ProtectedRoute>} />
                  <Route path="*" element={<NotFound />} />
                </Routes>
              </Suspense>
            </Layout>
          </TaskProvider>
        </NotificationProvider>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
