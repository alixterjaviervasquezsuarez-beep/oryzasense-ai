import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';

export default function TelemetryTrendChart({ readings = [], title = 'Tendencia de Telemetría IoT' }) {
  // Pivot recent readings by timestamp bucket for multi-metric line view
  const bucketMap = new Map();
  const sorted = [...readings].sort(
    (a, b) => new Date(a.recorded_at) - new Date(b.recorded_at)
  );

  for (const r of sorted) {
    const dt = new Date(r.recorded_at);
    const label = dt.toLocaleTimeString('es-PE', { hour: '2-digit', minute: '2-digit' });
    if (!bucketMap.has(label)) {
      bucketMap.set(label, { time: label });
    }
    const row = bucketMap.get(label);
    row[r.sensor_type] = r.value;
  }

  const chartData = Array.from(bucketMap.values()).slice(-20);

  return (
    <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-card">
      <div className="mb-4">
        <h3 className="text-base font-bold text-slate-900">{title}</h3>
        <p className="text-xs text-slate-500">Temperatura (°C), Humedad Relativa (%) y Humedad de Suelo (%)</p>
      </div>
      <div className="h-64 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={chartData} margin={{ top: 8, right: 12, left: -16, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
            <XAxis dataKey="time" tick={{ fontSize: 11, fill: '#64748b' }} axisLine={false} tickLine={false} />
            <YAxis tick={{ fontSize: 11, fill: '#64748b' }} axisLine={false} tickLine={false} />
            <Tooltip />
            <Legend wrapperStyle={{ fontSize: '12px' }} />
            <Line type="monotone" dataKey="TEMPERATURE" name="Temp (°C)" stroke="#dc2626" strokeWidth={2.5} dot={false} />
            <Line type="monotone" dataKey="HUMIDITY" name="Humedad (%)" stroke="#0284c7" strokeWidth={2.5} dot={false} />
            <Line type="monotone" dataKey="SOIL_MOISTURE" name="Suelo (%)" stroke="#196749" strokeWidth={2.5} dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
