import { AlertTriangle, Cpu, MapPin, ScanSearch, Sprout } from 'lucide-react';
import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import InspectionsChart from '../../components/charts/InspectionsChart';
import PathologiesChart from '../../components/charts/PathologiesChart';
import PlotsMap from '../../components/maps/PlotsMap';
import { KpiCard, StatusBadge } from '../../components/ui';
import { useAuth } from '../../contexts/AuthContext';
import { useTelemetry } from '../../contexts/TelemetryContext';
import { dashboardApi } from '../../core/api';

export default function DashboardFarmer() {
  const { user } = useAuth();
  const { sourceFilter, liveAlerts } = useTelemetry();
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const params = sourceFilter !== 'ALL' ? { source_type: sourceFilter } : {};
      const { data } = await dashboardApi.farmer(params);
      setSummary(data);
    } finally {
      setLoading(false);
    }
  }, [sourceFilter]);

  useEffect(() => {
    loadData();
  }, [loadData, liveAlerts.length]);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-extrabold text-forest-950">
            Bienvenido, {user?.full_name}
          </h2>
          <p className="text-sm text-slate-500">
            Resumen operativo de {user?.farmer_profile?.farm_name} ({user?.farmer_profile?.region})
          </p>
        </div>
        <Link
          to="/farmer/diagnosis"
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-forest-700 hover:bg-forest-800 text-white text-sm font-bold shadow-sm"
        >
          <ScanSearch className="w-4 h-4" /> Analizar Hoja con IA
        </Link>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <KpiCard
          title="Mis Parcelas"
          value={summary?.total_plots ?? 0}
          subtitle={`${summary?.total_hectares ?? 0} ha totales`}
          icon={MapPin}
          tone="forest"
        />
        <KpiCard
          title="Cultivos Activos"
          value={summary?.active_crops ?? 0}
          subtitle={`Salud promedio: ${summary?.avg_health_score ?? 0}%`}
          icon={Sprout}
          tone="emerald"
        />
        <KpiCard
          title="Nodos IoT"
          value={`${summary?.online_devices ?? 0} / ${summary?.total_devices ?? 0}`}
          subtitle="Conectados vía MQTT"
          icon={Cpu}
          tone="sky"
        />
        <KpiCard
          title="Alertas Pendientes"
          value={summary?.unresolved_alerts ?? 0}
          subtitle={`${summary?.critical_alerts ?? 0} críticas`}
          icon={AlertTriangle}
          tone="danger"
        />
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="xl:col-span-2">
          <PlotsMap pins={summary?.map_pins || []} height="h-[360px]" />
        </div>

        <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-card flex flex-col">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-base font-bold text-slate-900">Mis Alertas Activas</h3>
            <Link to="/farmer/alerts" className="text-xs font-bold text-forest-700 hover:underline">
              Gestionar
            </Link>
          </div>
          <div className="space-y-3 overflow-y-auto max-h-[320px]">
            {(summary?.recent_alerts || []).map((alert) => (
              <div key={alert.id} className="p-3.5 rounded-xl bg-slate-50 border border-slate-100 space-y-1.5">
                <div className="flex items-center justify-between">
                  <StatusBadge value={alert.severity} />
                  <span className="text-[11px] font-bold text-forest-700">{alert.plot_code}</span>
                </div>
                <p className="text-xs font-bold text-slate-900">{alert.title}</p>
                <p className="text-[11px] text-slate-500">{alert.message}</p>
              </div>
            ))}
            {!loading && (!summary?.recent_alerts || summary.recent_alerts.length === 0) && (
              <p className="text-xs text-slate-400 text-center py-12">
                Tus parcelas se encuentran sin alertas pendientes.
              </p>
            )}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <InspectionsChart data={summary?.inspections_series || []} />
        <PathologiesChart data={summary?.pathology_distribution || []} />
      </div>
    </div>
  );
}
