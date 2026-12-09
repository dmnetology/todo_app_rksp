import { useEffect, useState } from 'react';

// Задержка значения: пока пользователь вводит, состояние не меняется;
// смена происходит после паузы 500 мс (слайд 5).
export function useDebounce(value, delay = 500) {
  const [debouncedValue, setDebouncedValue] = useState(value);

  useEffect(() => {
    const timer = setTimeout(() => setDebouncedValue(value), delay);
    return () => clearTimeout(timer);
  }, [value, delay]);

  return debouncedValue;
}
