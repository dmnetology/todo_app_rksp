import { createContext, useContext, useState } from 'react';

const NotificationContext = createContext(null);

export function NotificationProvider({ children }) {
  const [items, setItems] = useState([]);

  function showNotification(message, type) {
    const id = Date.now();
    setItems((prev) => [...prev, { id, message, type }]);
    setTimeout(() => {
      setItems((prev) => prev.filter((n) => n.id !== id));
    }, 3000); // автоскрытие через 3 секунды (слайд 12)
  }

  return (
    <NotificationContext.Provider value={{ showNotification }}>
      {children}
      <div className="notifications">
        {items.map((n) => (
          <div key={n.id} className={`notification ${n.type}`}>{n.message}</div>
        ))}
      </div>
    </NotificationContext.Provider>
  );
}

export function useNotification() {
  const context = useContext(NotificationContext);
  if (!context) throw new Error('useNotification вне NotificationProvider');
  return context.showNotification;
}
