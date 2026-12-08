import { Bell, Check, CheckCircle2 } from 'lucide-react';
import { useCallback, useEffect, useState } from 'react';
import { DataTable, StatusBadge } from '../../components/ui';
import { useTelemetry } from '../../contexts/TelemetryContext';
import { alertsApi } from '../../core/api';

export default function AlertsPage() {
  const { sourceFilter, refreshAlerts } = useTelemetry();
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [severityFilter, setSeverityFilter] = useState('');
  const [statusFilter, setStatusFilter] = useState('UNRESOLVED');

  const loadAlerts = useCallback(async () => {
    setLoading(true);
    try {
      const params = { limit: 100 };
      if (sourceFilter !== 'ALL') params.source_type = sourceFilter;
      if (severityFilter) params.severity = severityFilter;
      if (statusFilter === 'UNRESOLVED') params.is_resolved = false;
      if (statusFilter === 'RESOLVED') params.is_resolved = true;

      const { data } = await alertsApi.list(params);
      setAlerts(data.items || []);
    } finally {
      setLoading(false);
    }
  }, [sourceFilter, severityFilter, statusFilter]);

  useEffect(() => {
    loadAlerts();
  }, [loadAlerts]);

  const handleMarkRead = async (id) => {
    await alertsApi.markRead(id);
    await Promise.all([loadAlerts(), refreshAlerts()]);
  };

  const handleResolve = async (id) => {
    await alertsApi.resolve(id);
    await Promise.all([loadAlerts(), refreshAlerts()]);
  };

  const columns = [
    {
      key: 'created_at',
      header: 'Fecha',
      render: (r) => (
        <span className="text-xs text-slate-600">{new Date(r.created_at).toLocaleString('es-PE')}</span>
      ),
    },
    { key: 'severity', header: 'Severidad', render: (r) => <StatusBadge value={r.severity} /> },
    { key: 'source_type', header: 'Origen', render: (r) => <StatusBadge value={r.source_type} /> },
    {
      key: 'title',
      header: 'Detalle de Alerta',
      render: (r) => (
        <div className="max-w-md">
          <p className={`text-sm ${r.is_read ? 'font-semibold text-slate-800' : 'font-extrabold text-forest-950'}`}>
            {r.title}
          </p>
          <p className="text-xs text-slate-500 mt-0.5">{r.message}</p>
        </div>
      ),
    },
    { key: 'plot_code', header: 'Parcela', render: (r) => r.plot_code || '-' },
    {
      key: 'actions',
      header: 'Gestión',
      render: (r) => (
        <div className="flex items-center gap-1.5">
          {!r.is_read && (
            <button
              type="button"
              onClick={() => handleMarkRead(r.id)}
              className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-slate-100 hover:bg-slate-200 text-xs font-semibold text-slate-700"
            >
              <Check className="w-3.5 h-3.5" /> Leída
            </button>
          )}
          {!r.is_resolved ? (
            <button
              type="button"
              onClick={() => handleResolve(r.id)}
              className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-forest-700 hover:bg-forest-800 text-xs font-bold text-white"
            >
              <CheckCircle2 className="w-3.5 h-3.5" /> Resolver
            </button>
          ) : (
            <span className="text-xs font-bold text-emerald-700">Resuelta</span>
          )}
        </div>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-extrabold text-forest-950 flex items-center gap-2">
          <Bell className="w-6 h-6 text-forest-700" /> Centro de Alertas Fitosanitarias e IoT
        </h2>
        <p className="text-sm text-slate-500">
          Notificaciones automáticas por umbrales de sensores y detecciones patológicas IA.
        </p>
      </div>

      <div className="flex flex-wrap gap-3 bg-white p-4 rounded-2xl border border-slate-200/80 shadow-card">
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="px-3 py-2 rounded-xl border border-slate-200 text-xs font-semibold bg-slate-50"
        >
          <option value="UNRESOLVED">Solo Pendientes</option>
          <option value="RESOLVED">Resueltas</option>
          <option value="ALL">Todas</option>
        </select>

        <select
          value={severityFilter}
          onChange={(e) => setSeverityFilter(e.target.value)}
          className="px-3 py-2 rounded-xl border border-slate-200 text-xs font-semibold bg-slate-50"
        >
          <option value="">Todas las severidades</option>
          <option value="CRITICAL">Crítica</option>
          <option value="HIGH">Alta</option>
          <option value="WARNING">Advertencia</option>
          <option value="INFO">Informativa</option>
        </select>
      </div>

      <DataTable columns={columns} data={alerts} loading={loading} />
    </div>
  );
}
