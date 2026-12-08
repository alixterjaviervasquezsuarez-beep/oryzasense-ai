import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import {
  Download,
  PlusCircle,
  Users,
  LayoutGrid,
  Triangle,
  Cpu,
  ClipboardList,
  Bug,
  AlertTriangle,
  Wifi,
  Plane,
  MapPin,
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { useAuth } from "../../contexts/AuthContext";
import { SourceBadge } from "../../components/ui/SourceBadge";

const INITIAL_DATA = {
  telemetry_hero: {
    source_badge: "Simulado · Wokwi",
    temperature_c: 28.4,
    air_humidity_pct: 78,
    soil_moisture_pct: 64,
    light_lux: "42k lx",
    active_nodes: 11,
    last_sync: "Hace 2 min",
    featured_uav: {
      code: "UAV-RPI5-01 · OryzaEye",
      battery_pct: 84,
      status_text: "Vuelo sobre Lote Valle Verde · Enlace estable.",
    },
  },
  kpis: {
    total_farmers: 24,
    farmers_delta: "+3 registrados este mes",
    active_plots: 38,
    plots_sub: "4 sectores arroceros",
    monitored_hectares: 142.8,
    crop_scientific: "Cultivo Oryza sativa",
    iot_devices: 16,
    devices_sub: "11 en línea · 5 desc.",
    inspections_total: 312,
    inspections_sub: "24 en los últimos 7 días",
    diseases_detected: 19,
    diseases_sub: "Inferencia IA (Demo)",
    pending_alerts: 7,
    alerts_sub: "2 prioridad alta",
    fleet_connectivity_pct: 68.8,
    fleet_sub: "Wokwi + Raspberry Pi",
  },
  plots_map: [
    {
      id: 1,
      code: "01",
      name: "Parcela Valle Verde",
      area_ha: 24.5,
      alerts_count: 3,
      farmer: "Carlos Mendoza",
      variety: "IR-43",
      stage: "Macollamiento",
      lat: -6.7714,
      lng: -79.8409,
      x_pct: 18,
      y_pct: 25,
      severity: "high",
    },
    {
      id: 2,
      code: "02",
      name: "San Isidro",
      area_ha: 38.0,
      alerts_count: 0,
      farmer: "Elena Quispe",
      variety: "Tinajones",
      stage: "Floración",
      lat: -6.7652,
      lng: -79.831,
      x_pct: 83,
      y_pct: 25,
      severity: "ok",
    },
    {
      id: 3,
      code: "03",
      name: "Santa Rosa",
      area_ha: 42.3,
      alerts_count: 1,
      farmer: "Jorge Huamán",
      variety: "Mallares",
      stage: "Macollamiento",
      lat: -6.7789,
      lng: -79.8365,
      x_pct: 45,
      y_pct: 52,
      severity: "medium",
    },
    {
      id: 4,
      code: "04",
      name: "El Carmen",
      area_ha: 38.0,
      alerts_count: 2,
      farmer: "Rosa Salazar",
      variety: "IR-43",
      stage: "Maduración",
      lat: -6.7815,
      lng: -79.8275,
      x_pct: 82,
      y_pct: 54,
      severity: "warning",
    },
  ],
  monthly_inspections: [
    { month: "Ene", inspecciones: 22, detecciones: 2 },
    { month: "Feb", inspecciones: 28, detecciones: 3 },
    { month: "Mar", inspecciones: 35, detecciones: 2 },
    { month: "Abr", inspecciones: 31, detecciones: 4 },
    { month: "May", inspecciones: 42, detecciones: 3 },
    { month: "Jun", inspecciones: 48, detecciones: 5 },
    { month: "Jul", inspecciones: 54, detecciones: 4 },
    { month: "Ago", inspecciones: 52, detecciones: 6 },
  ],
  detected_pathologies: [
    { name: "Pyricularia oryzae (Quemado)", cases: 8, color: "#DC2626", pct: 85 },
    { name: "Bipolaris oryzae (Mancha marrón)", cases: 5, color: "#D97706", pct: 55 },
    { name: "Rhizoctonia solani (Tizón vaina)", cases: 4, color: "#2563EB", pct: 42 },
    { name: "Spodoptera frugiperda (Cogollero)", cases: 2, color: "#16A34A", pct: 24 },
  ],
  recent_activity: [
    {
      id: 101,
      category: "IA_DIAGNOSIS",
      event: "Detección Pyricularia (91% conf.)",
      plot: "Valle Verde · Lote 01",
      device: "UAV-RPI5-01",
      origin_type: "AI_DEMO",
      time: "19:02",
    },
    {
      id: 102,
      category: "IOT_TELEMETRY",
      event: "Lectura humedad suelo 64% · Temp 28.4°C",
      plot: "San Isidro Norte · Lote 02",
      device: "WOKWI-ESP32-04",
      origin_type: "WOKWI",
      time: "18:58",
    },
    {
      id: 103,
      category: "IOT_TELEMETRY",
      event: "Sincronización telemetría Raspberry Pi",
      plot: "Santa Rosa Sur · Lote 03",
      device: "UGV-RPI4-02",
      origin_type: "RASPBERRY_PI",
      time: "18:45",
    },
    {
      id: 104,
      category: "IA_DIAGNOSIS",
      event: "Inspección foliar saludable (96% conf.)",
      plot: "El Carmen · Lote 04",
      device: "WOKWI-CAM-07",
      origin_type: "WOKWI",
      time: "18:31",
    },
  ],
};

export function DashboardAdmin() {
  const { iotSourceFilter } = useAuth();
  const navigate = useNavigate();

  const [data, setData] = useState(INITIAL_DATA);
  const [selectedPlot, setSelectedPlot] = useState(INITIAL_DATA.plots_map[0]);
  const [activityTab, setActivityTab] = useState("ALL"); // ALL | IA_DIAGNOSIS | IOT_TELEMETRY

  // Intenta sincronizar con backend FastAPI si está levantado; mantiene fallback limpio
  useEffect(() => {
    const apiUrl = import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";
    fetch(`${apiUrl}/dashboard/admin/overview?source=${iotSourceFilter}`)
      .then((r) => (r.ok ? r.json() : null))
      .then((json) => {
        if (json) {
          setData(json);
          setSelectedPlot(json.plots_map[0]);
        }
      })
      .catch(() => { });
  }, [iotSourceFilter]);

  const handleExportSummary = () => {
    const rows = [
      ["Evento", "Parcela", "Dispositivo", "Origen", "Hora"],
      ...data.recent_activity.map((a) => [a.event, a.plot, a.device, a.origin_type, a.time]),
    ];
    const csv = rows.map((r) => r.join(",")).join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "resumen_campana_arrocera_2026.csv";
    link.click();
  };

  const filteredActivities = data.recent_activity.filter((item) => {
    const matchesTab = activityTab === "ALL" || item.category === activityTab;
    const matchesGlobalSource =
      iotSourceFilter === "ALL" || item.origin_type === iotSourceFilter;
    return matchesTab && matchesGlobalSource;
  });

  const pinColor = {
    high: "bg-red-600 text-white ring-red-200",
    ok: "bg-forest-900 text-white ring-emerald-200",
    medium: "bg-emerald-600 text-white ring-emerald-200",
    warning: "bg-amber-600 text-white ring-amber-200",
  };

  const kpiCards = [
    {
      label: "Agricultores",
      value: data.kpis.total_farmers,
      sub: data.kpis.farmers_delta,
      icon: Users,
      iconColor: "text-forest-700",
    },
    {
      label: "Parcelas activas",
      value: data.kpis.active_plots,
      sub: data.kpis.plots_sub,
      icon: LayoutGrid,
      iconColor: "text-emerald-700",
    },
    {
      label: "Hectáreas monitoreadas",
      value: `${data.kpis.monitored_hectares} ha`,
      sub: data.kpis.crop_scientific,
      icon: Triangle,
      iconColor: "text-forest-700",
    },
    {
      label: "Dispositivos IoT",
      value: data.kpis.iot_devices,
      sub: data.kpis.devices_sub,
      icon: Cpu,
      iconColor: "text-slate-600",
    },
    {
      label: "Inspecciones realizadas",
      value: data.kpis.inspections_total,
      sub: data.kpis.inspections_sub,
      icon: ClipboardList,
      iconColor: "text-emerald-700",
    },
    {
      label: "Enfermedades detectadas",
      value: data.kpis.diseases_detected,
      sub: data.kpis.diseases_sub,
      icon: Bug,
      iconColor: "text-amber-600",
    },
    {
      label: "Alertas pendientes",
      value: data.kpis.pending_alerts,
      sub: data.kpis.alerts_sub,
      valueColor: "text-red-600",
      icon: AlertTriangle,
      iconColor: "text-red-600",
    },
    {
      label: "Conectividad flota",
      value: `${data.kpis.fleet_connectivity_pct}%`,
      sub: data.kpis.fleet_sub,
      icon: Wifi,
      iconColor: "text-emerald-600",
    },
  ];

  return (
    <div className="space-y-6">
      {/* Encabezado Principal */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div className="text-[11px] font-bold tracking-wider uppercase text-forest-700">
            PANEL GENERAL · CAMPAÑA ARROCERA 2026
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold text-slate-900 mt-0.5">
            Monitoreo Integral de Cultivos de Arroz
          </h1>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={handleExportSummary}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-full bg-white border border-borderSoft text-sm font-semibold text-slate-700 hover:bg-slate-50 transition"
          >
            <Download className="w-4 h-4" />
            Exportar
          </button>
          <button
            onClick={() => navigate("/admin/diagnosis")}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-full bg-forest-700 hover:bg-forest-800 text-white text-sm font-semibold shadow-sm transition"
          >
            <PlusCircle className="w-4 h-4" />
            Nueva inspección
          </button>
        </div>
      </div>

      {/* Fila 1: Hero Clima/Telemetría + Mapa Geográfico de Parcelas */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Tarjeta Verde Bosque: Clima y Telemetría */}
        <div className="lg:col-span-5 rounded-3xl bg-forest-900 text-white p-6 flex flex-col justify-between shadow-sm">
          <div>
            <div className="flex items-start justify-between gap-2">
              <span className="inline-flex items-center px-3 py-1 rounded-full bg-amber-100 text-amber-900 text-xs font-semibold">
                {iotSourceFilter === "RASPBERRY_PI"
                  ? "Hardware Real · RPi"
                  : data.telemetry_hero.source_badge}
              </span>
              <div className="text-4xl sm:text-5xl font-bold tracking-tight">
                {data.telemetry_hero.temperature_c}°C
              </div>
            </div>

            <div className="mt-4">
              <h2 className="text-lg font-bold">Clima y Telemetría</h2>
              <p className="text-xs text-emerald-200/80 mt-0.5">
                Promedio de {data.telemetry_hero.active_nodes} nodos activos ·{" "}
                {data.telemetry_hero.last_sync}
              </p>
            </div>

            <div className="grid grid-cols-3 gap-3 mt-6 pt-5 border-t border-white/10">
              <div>
                <div className="text-[11px] text-emerald-200/75">Humedad amb.</div>
                <div className="text-lg font-bold mt-0.5">
                  {data.telemetry_hero.air_humidity_pct}%
                </div>
              </div>
              <div>
                <div className="text-[11px] text-emerald-200/75">Humedad suelo</div>
                <div className="text-lg font-bold mt-0.5">
                  {data.telemetry_hero.soil_moisture_pct}%
                </div>
              </div>
              <div>
                <div className="text-[11px] text-emerald-200/75">Luminosidad</div>
                <div className="text-lg font-bold mt-0.5">{data.telemetry_hero.light_lux}</div>
              </div>
            </div>
          </div>

          {/* Tarjeta inferior UAV activo */}
          <div className="mt-6 rounded-2xl bg-white text-slate-900 p-3.5 flex items-center gap-3.5">
            <div className="w-16 h-12 rounded-xl bg-gradient-to-br from-emerald-700 to-lime-600 flex items-center justify-center text-white shrink-0">
              <Plane className="w-6 h-6" />
            </div>
            <div className="min-w-0 flex-1">
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs font-bold text-slate-900 truncate">
                  {data.telemetry_hero.featured_uav.code}
                </span>
                <span className="text-[11px] font-bold text-emerald-700 shrink-0">
                  {data.telemetry_hero.featured_uav.battery_pct}% BAT
                </span>
              </div>
              <p className="text-[11px] text-slate-500 mt-0.5 truncate">
                {data.telemetry_hero.featured_uav.status_text}
              </p>
            </div>
          </div>
        </div>

        {/* Mapa Geográfico de Parcelas */}
        <div className="lg:col-span-7 rounded-3xl bg-white border border-borderSoft p-6 flex flex-col justify-between">
          <div className="flex flex-wrap items-start justify-between gap-2 mb-4">
            <div>
              <h2 className="text-lg font-bold text-slate-900">Mapa Geográfico de Parcelas</h2>
              <p className="text-xs text-slate-500">
                Selecciona un pin numerado para revisar el estado de la parcela
              </p>
            </div>
            <span className="px-3 py-1 rounded-full bg-canvas border border-borderSoft text-xs font-mono text-slate-600 flex items-center gap-1.5">
              <MapPin className="w-3.5 h-3.5 text-forest-700" />
              {selectedPlot.lat.toFixed(4)}, {selectedPlot.lng.toFixed(4)}
            </span>
          </div>

          {/* Lienzo de parcelas georreferenciadas */}
          <div className="relative h-48 sm:h-56 rounded-2xl overflow-hidden border border-borderSoft bg-gradient-to-br from-[#5B7A3E] via-[#7A9A4E] to-[#4A6B35]">
            {/* Cuadrícula agrícola sutil */}
            <div
              className="absolute inset-0 opacity-25"
              style={{
                backgroundImage:
                  "linear-gradient(to right, #ffffff 1px, transparent 1px), linear-gradient(to bottom, #ffffff 1px, transparent 1px)",
                backgroundSize: "48px 36px",
              }}
            />

            {data.plots_map.map((plot) => {
              const isSelected = selectedPlot.id === plot.id;
              return (
                <button
                  key={plot.id}
                  type="button"
                  onClick={() => setSelectedPlot(plot)}
                  style={{ left: `${plot.x_pct}%`, top: `${plot.y_pct}%` }}
                  className={`-translate-x-1/2 -translate-y-1/2 absolute px-3 py-1.5 rounded-full text-xs font-bold shadow-md transition-transform ${pinColor[plot.severity]
                    } ${isSelected ? "scale-110 ring-4" : "hover:scale-105"}`}
                >
                  {plot.code} {plot.name.replace("Parcela ", "")}
                </button>
              );
            })}
          </div>

          {/* Ficha de Parcela Seleccionada */}
          <div className="mt-4 pt-3 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
            <div>
              <div className="flex items-center gap-2 flex-wrap">
                <span className="text-sm font-bold text-slate-900">
                  {selectedPlot.code} · {selectedPlot.name} ({selectedPlot.area_ha} ha)
                </span>
                {selectedPlot.alerts_count > 0 ? (
                  <span className="px-2.5 py-0.5 rounded-full bg-red-100 text-red-700 text-[11px] font-semibold">
                    {selectedPlot.alerts_count} alertas
                  </span>
                ) : (
                  <span className="px-2.5 py-0.5 rounded-full bg-emerald-100 text-emerald-700 text-[11px] font-semibold">
                    Sin alertas
                  </span>
                )}
              </div>
              <p className="text-xs text-slate-500 mt-1">
                Agricultor: <strong className="font-medium text-slate-700">{selectedPlot.farmer}</strong> ·
                Variedad: {selectedPlot.variety} · Etapa: {selectedPlot.stage}
              </p>
            </div>

            <button
              onClick={() => navigate("/admin/diagnosis")}
              className="px-4 py-2 rounded-full bg-forest-900 hover:bg-forest-800 text-white text-xs font-semibold shrink-0 transition"
            >
              Ver diagnósticos
            </button>
          </div>
        </div>
      </div>

      {/* Fila 2: Grid 4x2 de KPIs */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {kpiCards.map((kpi) => {
          const Icon = kpi.icon;
          return (
            <div
              key={kpi.label}
              className="bg-white rounded-2xl border border-borderSoft p-5 hover:border-forest-600/40 transition"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-medium text-slate-500">{kpi.label}</span>
                <Icon className={`w-4 h-4 ${kpi.iconColor}`} />
              </div>
              <div className={`text-2xl font-bold mt-2 ${kpi.valueColor || "text-slate-900"}`}>
                {kpi.value}
              </div>
              <div className="text-[11px] text-slate-400 mt-1">{kpi.sub}</div>
            </div>
          );
        })}
      </div>

      {/* Fila 3: Gráficos Analíticos */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Gráfico de Barras Mensual */}
        <div className="lg:col-span-7 bg-white rounded-3xl border border-borderSoft p-6">
          <div className="flex flex-wrap items-center justify-between gap-2 mb-4">
            <div>
              <h3 className="text-base font-bold text-slate-900">
                Inspecciones y Diagnósticos por Mes
              </h3>
              <p className="text-xs text-slate-500">
                Evolución mensual de vuelos UAV y detecciones de patologías
              </p>
            </div>
            <div className="flex items-center gap-4 text-xs text-slate-600">
              <span className="flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full bg-forest-900" />
                Inspecciones
              </span>
              <span className="flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full bg-emerald-500" />
                Detecciones IA
              </span>
            </div>
          </div>

          <div className="h-56 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.monthly_inspections} barGap={4}>
                <XAxis
                  dataKey="month"
                  axisLine={false}
                  tickLine={false}
                  tick={{ fill: "#64748B", fontSize: 12 }}
                />
                <Tooltip
                  cursor={{ fill: "#F5F7F5" }}
                  contentStyle={{
                    borderRadius: "12px",
                    border: "1px solid #E3EAE5",
                    fontSize: "12px",
                  }}
                />
                <Bar dataKey="inspecciones" name="Inspecciones" fill="#123522" radius={[6, 6, 0, 0]} />
                <Bar dataKey="detecciones" name="Detecciones IA" fill="#2E935D" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Patologías Detectadas */}
        <div className="lg:col-span-5 bg-white rounded-3xl border border-borderSoft p-6 flex flex-col justify-between">
          <div>
            <h3 className="text-base font-bold text-slate-900">Patologías Detectadas</h3>
            <p className="text-xs text-slate-500">
              Distribución acumulada (resultados de demostración IA)
            </p>

            <div className="mt-5 space-y-4">
              {data.detected_pathologies.map((item) => (
                <div key={item.name}>
                  <div className="flex items-center justify-between text-xs mb-1.5">
                    <span className="font-medium text-slate-800">{item.name}</span>
                    <span className="font-bold" style={{ color: item.color }}>
                      {item.cases} casos
                    </span>
                  </div>
                  <div className="w-full h-2 rounded-full bg-canvas overflow-hidden">
                    <div
                      className="h-full rounded-full transition-all duration-500"
                      style={{ width: `${item.pct}%`, backgroundColor: item.color }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>

          <p className="text-[11px] text-slate-400 mt-5 pt-3 border-t border-borderSoft">
            Nota: Los resultados orientativos no sustituyen la evaluación de un especialista agrícola.
          </p>
        </div>
      </div>

      {/* Fila 4: Actividad Reciente del Sistema */}
      <div className="bg-white rounded-3xl border border-borderSoft p-6">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 mb-5">
          <div>
            <h3 className="text-base font-bold text-slate-900">Actividad Reciente del Sistema</h3>
            <p className="text-xs text-slate-500">
              Últimos eventos de telemetría Wokwi, prototipos Raspberry Pi y diagnósticos IA
            </p>
          </div>

          <div className="flex items-center gap-1.5 bg-canvas p-1 rounded-full border border-borderSoft self-start">
            {[
              { key: "ALL", label: "Todo" },
              { key: "IA_DIAGNOSIS", label: "Diagnóstico IA" },
              { key: "IOT_TELEMETRY", label: "Telemetría IoT" },
            ].map((tab) => (
              <button
                key={tab.key}
                onClick={() => setActivityTab(tab.key)}
                className={`px-3.5 py-1.5 rounded-full text-xs font-semibold transition ${activityTab === tab.key
                  ? "bg-white text-slate-900 shadow-sm"
                  : "text-slate-500 hover:text-slate-800"
                  }`}
              >
                {tab.label}
              </button>
            ))}
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-canvas text-[11px] font-semibold uppercase tracking-wider text-slate-500 border-b border-borderSoft">
                <th className="py-3 px-4 rounded-tl-xl">Evento</th>
                <th className="py-3 px-4">Parcela</th>
                <th className="py-3 px-4">Dispositivo</th>
                <th className="py-3 px-4">Origen</th>
                <th className="py-3 px-4 rounded-tr-xl text-right">Hora</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-borderSoft text-xs">
              {filteredActivities.map((row) => (
                <tr key={row.id} className="hover:bg-canvas/60 transition">
                  <td className="py-3.5 px-4 font-medium text-slate-800">{row.event}</td>
                  <td className="py-3.5 px-4 text-slate-600">{row.plot}</td>
                  <td className="py-3.5 px-4 font-mono text-slate-700">{row.device}</td>
                  <td className="py-3.5 px-4">
                    <SourceBadge source={row.origin_type} />
                  </td>
                  <td className="py-3.5 px-4 text-right font-mono text-slate-500">{row.time}</td>
                </tr>
              ))}
              {filteredActivities.length === 0 && (
                <tr>
                  <td colSpan={5} className="py-8 text-center text-slate-400">
                    No hay eventos que coincidan con el filtro seleccionado.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}