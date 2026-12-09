import { Link } from 'react-router-dom';

export default function Home() {
  return (
    <div>
      <h1>Система управления задачами</h1>
      <p>Планируйте личные дела и следите за сроками.</p>
      <Link to="/tasks">Перейти к списку задач</Link>
    </div>
  );
}
