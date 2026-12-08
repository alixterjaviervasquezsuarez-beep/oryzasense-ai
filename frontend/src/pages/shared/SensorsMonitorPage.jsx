import { Activity, AlertTriangle, Play, Radio, RefreshCw } from 'lucide-react';
import { useCallback, useEffect, useState } from 'react';
import TelemetryTrendChart from '../../components/charts/TelemetryTrendChart';
import { DataTable, StatusBadge } from '../../components/ui';
import { useTelemetry } from '../../contexts/TelemetryContext';
import { plotsApi, telemetryApi } from '../../core/api';

export default function SensorsMonitorPage() {
  const { sourceFilter, wsStatus, liveReadings, simulateTick } = useTelemetry();
  const [readings, setReadings] = useState([]);
  const [plots, setPlots] = useState([]);
  const [plotId, setPlotId] = useState('');
  const [sensorType, setSensorType] = useState('');
  const [loading, setLoading] = useState(true);
  const [simulating, setSimulating] = useState(false);

  const loadTelemetry = useCallback(async () => {
    setLoading(true);
    try {
      const params = { limit: 100 };
      if (sourceFilter !== 'ALL') params.source_type = sourceFilter;
      if (plotId) params.plot_id = Number(plotId);
      if (sensorType) params.sensor_type = sensorType;

      const [rRes, pRes] = await Promise.all([
        telemetryApi.readings(params),
        plotsApi.list({ limit: 100 }),
      ]);
      setReadings(rRes.data.items || []);
      setPlots(pRes.data.items || []);
    } finally {
      setLoading(false);
    }
  }, [sourceFilter, plotId, sensorType]);

  useEffect(() => {
    loadTelemetry();
  }, [loadTelemetry]);

  // Prepend live WebSocket readings when matching current filters
  const mergedReadings = (() => {
    const filteredLive = liveReadings.filter((lr) => {
      if (sourceFilter !== 'ALL' && lr.source_type !== sourceFilter) return false;
      if (plotId && lr.plot_id !== Number(plotId)) return false;
      if (sensorType && lr.sensor_type !== sensorType) return false;
      return true;
    });
    const seen = new Set();
    const out = [];
    for (const item of [...filteredLive, ...readings]) {
      if (!seen.has(item.id)) {
        seen.add(item.id);
        out.push(item);
      }
    }
    return out.slice(0, 100);
  })();

  const handleSimulate = async (anomalyMode) => {
    setSimulating(true);
    try {
      await simulateTick({ anomaly_mode: anomalyMode });
      await loadTelemetry();
    } finally {
      setSimulating(false);
    }
  };

  const columns = [
    {
      key: 'recorded_at',
      header: 'Hora',
      render: (r) => new Date(r.recorded_at).toLocaleString('es-PE'),
    },
    {
      key: 'plot_code',
      header: 'Parcela',
      render: (r) => (
        <span className="font-bold text-forest-800">
          {r.plot_code} · {r.plot_name}
        </span>
      ),
    },
    {
      key: 'device_uid',
      header: 'Dispositivo',
      render: (r) => <span className="font-mono text-xs font-bold">{r.device_uid}</span>,
    },
    { key: 'source_type', header: 'Fuente', render: (r) => <StatusBadge value={r.source_type} /> },
    { key: 'sensor_type', header: 'Sensor' },
    {
      key: 'value',
      header: 'Lectura',
      render: (r) => (
        <span className="font-extrabold text-slate-900">
          {r.value} {r.unit}
        </span>
      ),
    },
    { key: 'quality_flag', header: 'Estado', render: (r) => <StatusBadge value={r.quality_flag} /> },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-extrabold text-forest-950 flex items-center gap-2">
            <Activity className="w-6 h-6 text-forest-700" /> Monitor de Sensores en Tiempo Real
          </h2>
          <p className="text-sm text-slate-500">
            Flujo WebSocket + histórico MQTT de nodos Wokwi ESP32 y gateways Raspberry Pi.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            disabled={simulating}
            onClick={() => handleSimulate(false)}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-forest-700 hover:bg-forest-800 text-white text-xs font-bold shadow-sm disabled:opacity-60"
          >
            <Play className="w-3.5 h-3.5" /> Simular Telemetría Normal
          </button>
          <button
            type="button"
            disabled={simulating}
            onClick={() => handleSimulate(true)}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-amber-600 hover:bg-amber-700 text-white text-xs font-bold shadow-sm disabled:opacity-60"
          >
            <AlertTriangle className="w-3.5 h-3.5" /> Simular Anomalía Crítica
          </button>
          <button
            type="button"
            onClick={loadTelemetry}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl bg-white border border-slate-200 hover:bg-slate-50 text-xs font-semibold"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} /> Recargar
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="flex flex-wrap items-center gap-3 bg-white p-4 rounded-2xl border border-slate-200/80 shadow-card">
        <div className="flex items-center gap-2 text-xs font-bold text-forest-800">
          <Radio className="w-4 h-4 text-emerald-600 animate-pulse" />
          Stream: {wsStatus}
        </div>
        <select
          value={plotId}
          onChange={(e) => setPlotId(e.target.value)}
          className="px-3 py-2 rounded-xl border border-slate-200 text-xs font-semibold bg-slate-50"
        >
          <option value="">Todas las parcelas</option>
          {plots.map((p) => (
            <option key={p.id} value={p.id}>
              {p.code} — {p.name}
            </option>
          ))}
        </select>

        <select
          value={sensorType}
          onChange={(e) => setSensorType(e.target.value)}
          className="px-3 py-2 rounded-xl border border-slate-200 text-xs font-semibold bg-slate-50"
        >
          <option value="">Todos los sensores</option>
          <option value="TEMPERATURE">Temperatura (°C)</option>
          <option value="HUMIDITY">Humedad Relativa (%)</option>
          <option value="SOIL_MOISTURE">Humedad del Suelo (%)</option>
          <option value="WATER_LEVEL">Lámina de Agua (cm)</option>
          <option value="PH">pH del Agua/Suelo</option>
        </select>
      </div>

      <TelemetryTrendChart readings={mergedReadings} />

      <DataTable columns={columns} data={mergedReadings} loading={loading} />
    </div>
  );
}
