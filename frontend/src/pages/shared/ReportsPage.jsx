import { Download, FileSpreadsheet, FileText, Plus, Trash2 } from 'lucide-react';
import { useCallback, useEffect, useState } from 'react';
import { DataTable, StatusBadge } from '../../components/ui';
import { useTelemetry } from '../../contexts/TelemetryContext';
import { plotsApi, reportsApi } from '../../core/api';

export default function ReportsPage() {
  const { sourceFilter } = useTelemetry();
  const [reports, setReports] = useState([]);
  const [plots, setPlots] = useState([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);

  const [form, setForm] = useState({
    title: 'Reporte Fitosanitario y Telemetría Mensual',
    report_type: 'INSPECTIONS_SUMMARY',
    file_format: 'PDF',
    plot_id: '',
  });

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [repRes, plotRes] = await Promise.all([
        reportsApi.list(),
        plotsApi.list({ limit: 100 }),
      ]);
      setReports(repRes.data.items || []);
      setPlots(plotRes.data.items || []);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleGenerate = async (e) => {
    e.preventDefault();
    setGenerating(true);
    try {
      await reportsApi.generate({
        title: form.title,
        report_type: form.report_type,
        file_format: form.file_format,
        plot_id: form.plot_id ? Number(form.plot_id) : null,
        source_type: sourceFilter !== 'ALL' ? sourceFilter : null,
      });
      await loadData();
    } finally {
      setGenerating(false);
    }
  };

  const handleDownload = async (report) => {
    const response = await reportsApi.downloadBlob(report.id);
    const ext = report.file_format.toLowerCase();
    const blobUrl = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = blobUrl;
    link.setAttribute('download', `${report.title.replace(/\s+/g, '_').toLowerCase()}.${ext}`);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(blobUrl);
  };

  const handleDelete = async (id) => {
    await reportsApi.remove(id);
    await loadData();
  };

  const columns = [
    {
      key: 'title',
      header: 'Título del Reporte',
      render: (r) => (
        <div>
          <p className="font-bold text-slate-900">{r.title}</p>
          <p className="text-xs text-slate-500">Por {r.generated_by_name}</p>
        </div>
      ),
    },
    { key: 'report_type', header: 'Tipo' },
    {
      key: 'file_format',
      header: 'Formato',
      render: (r) => (
        <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-forest-50 text-forest-800 text-xs font-bold">
          {r.file_format === 'PDF' ? <FileText className="w-3.5 h-3.5" /> : <FileSpreadsheet className="w-3.5 h-3.5" />}
          {r.file_format}
        </span>
      ),
    },
    { key: 'status', header: 'Estado', render: (r) => <StatusBadge value={r.status} /> },
    {
      key: 'created_at',
      header: 'Generado',
      render: (r) => new Date(r.created_at).toLocaleString('es-PE'),
    },
    {
      key: 'actions',
      header: 'Descarga',
      render: (r) => (
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => handleDownload(r)}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-forest-700 hover:bg-forest-800 text-white text-xs font-bold"
          >
            <Download className="w-3.5 h-3.5" /> Descargar
          </button>
          <button
            type="button"
            onClick={() => handleDelete(r.id)}
            className="p-1.5 rounded-lg text-red-600 hover:bg-red-50"
          >
            <Trash2 className="w-4 h-4" />
          </button>
        </div>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-extrabold text-forest-950 flex items-center gap-2">
          <FileSpreadsheet className="w-6 h-6 text-forest-700" /> Generación de Reportes (PDF & XLSX)
        </h2>
        <p className="text-sm text-slate-500">
          Exporta informes ejecutivos de inspecciones IA, auditoría IoT y rendimiento por parcela.
        </p>
      </div>

      <form
        onSubmit={handleGenerate}
        className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-card grid grid-cols-1 md:grid-cols-5 gap-3 items-end"
      >
        <div className="md:col-span-2">
          <label className="block text-xs font-bold text-slate-600 mb-1">Título del Reporte</label>
          <input
            required
            value={form.title}
            onChange={(e) => setForm({ ...form, title: e.target.value })}
            className="w-full px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
          />
        </div>
        <div>
          <label className="block text-xs font-bold text-slate-600 mb-1">Contenido</label>
          <select
            value={form.report_type}
            onChange={(e) => setForm({ ...form, report_type: e.target.value })}
            className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
          >
            <option value="INSPECTIONS_SUMMARY">Inspecciones IA</option>
            <option value="TELEMETRY_AUDIT">Telemetría IoT</option>
            <option value="PLOT_PERFORMANCE">Rendimiento Parcelas</option>
            <option value="PHYTOSANITARY_STATUS">Estado Fitosanitario</option>
          </select>
        </div>
        <div>
          <label className="block text-xs font-bold text-slate-600 mb-1">Parcela / Formato</label>
          <div className="flex gap-2">
            <select
              value={form.plot_id}
              onChange={(e) => setForm({ ...form, plot_id: e.target.value })}
              className="w-full px-2.5 py-2 rounded-xl border border-slate-300 text-xs"
            >
              <option value="">Todas</option>
              {plots.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.code}
                </option>
              ))}
            </select>
            <select
              value={form.file_format}
              onChange={(e) => setForm({ ...form, file_format: e.target.value })}
              className="px-2.5 py-2 rounded-xl border border-slate-300 text-xs font-bold"
            >
              <option value="PDF">PDF</option>
              <option value="XLSX">XLSX</option>
            </select>
          </div>
        </div>
        <button
          type="submit"
          disabled={generating}
          className="inline-flex items-center justify-center gap-2 py-2.5 px-4 rounded-xl bg-forest-700 hover:bg-forest-800 text-white text-sm font-bold shadow-sm disabled:opacity-60"
        >
          <Plus className="w-4 h-4" /> {generating ? 'Generando...' : 'Generar'}
        </button>
      </form>

      <DataTable columns={columns} data={reports} loading={loading} />
    </div>
  );
}
