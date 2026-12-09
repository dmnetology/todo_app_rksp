import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
} from 'recharts';

// Ряд {date, completed} из completion-chart работы №11.
export function CompletionChart({ data }) {
  return (
    <div style={{ width: '100%', height: 360 }}>
      <ResponsiveContainer>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis
            dataKey="date"
            tickFormatter={(date) => new Date(date).toLocaleDateString('ru-RU', { day: '2-digit', month: 'short' })}
          />
          <YAxis allowDecimals={false} />
          <Tooltip
            formatter={(value) => [`${value} задач(и)`, 'Выполнено']}
            labelFormatter={(label) => new Date(label).toLocaleDateString('ru-RU')}
          />
          <Legend />
          <Line type="monotone" dataKey="completed" name="Выполнено" stroke="#2e86c1" strokeWidth={2} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
