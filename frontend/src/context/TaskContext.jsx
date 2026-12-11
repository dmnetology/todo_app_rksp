import { createContext, useContext, useState, useCallback } from 'react';
import { tasksApi } from '../api/tasks';

const TaskContext = createContext(null);

export function TaskProvider({ children }) {
  const [tasks, setTasks] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);

  // Разбор конверта работы №5: список — из data.items,
  // метаданные — для пагинации страницы.
  const loadTasks = useCallback(async (params = {}) => {
    setLoading(true);
    try {
      const data = await tasksApi.getAll(params);
      setTasks(data.items);
      setTotal(data.total);
      return data; // метаданные (page, total_pages) — странице списка
    } finally {
      setLoading(false);
    }
  }, []);

  const clear = useCallback(() => {
    setTasks([]);
    setTotal(0);
  }, []);

  return (
    <TaskContext.Provider value={{ tasks, total, loading, loadTasks, clear }}>
      {children}
    </TaskContext.Provider>
  );
}

export function useTaskList() {
  const context = useContext(TaskContext);
  if (!context) throw new Error('useTaskList вне TaskProvider');
  return context;
}