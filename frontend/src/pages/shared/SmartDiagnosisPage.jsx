import { ImagePlus, ScanSearch, Sparkles, Upload } from 'lucide-react';
import { useCallback, useEffect, useState } from 'react';
import DiagnosisComparator from '../../components/diagnosis/DiagnosisComparator';
import { DataTable, StatusBadge } from '../../components/ui';
import { cropsApi, diagnosisApi, plotsApi, resolveAssetUrl } from '../../core/api';

export default function SmartDiagnosisPage() {
  const [plots, setPlots] = useState([]);
  const [crops, setCrops] = useState([]);
  const [samples, setSamples] = useState([]);
  const [inspections, setInspections] = useState([]);
  const [selectedInspection, setSelectedInspection] = useState(null);

  const [plotId, setPlotId] = useState('');
  const [cropId, setCropId] = useState('');
  const [captureSource, setCaptureSource] = useState('UPLOAD');
  const [notes, setNotes] = useState('');
  const [file, setFile] = useState(null);
  const [selectedSampleKey, setSelectedSampleKey] = useState('');
  const [running, setRunning] = useState(false);
  const [error, setError] = useState('');

  const loadAll = useCallback(async () => {
    const [pRes, cRes, sRes, iRes] = await Promise.all([
      plotsApi.list({ limit: 100 }),
      cropsApi.list({ limit: 100 }),
      diagnosisApi.demoSamples(),
      diagnosisApi.inspections({ limit: 30 }),
    ]);
    const plotList = pRes.data.items || [];
    setPlots(plotList);
    setCrops(cRes.data.items || []);
    setSamples(sRes.data || []);
    const inspList = iRes.data.items || [];
    setInspections(inspList);
    if (plotList.length && !plotId) setPlotId(String(plotList[0].id));
    if (inspList.length && !selectedInspection) setSelectedInspection(inspList[0]);
  }, [plotId, selectedInspection]);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const filteredCrops = crops.filter((c) => !plotId || c.plot_id === Number(plotId));

  const handleAnalyze = async (e) => {
    e.preventDefault();
    setError('');
    if (!file && !selectedSampleKey) {
      setError('Sube una imagen foliar o elige una de las muestras demostrativas.');
      return;
    }
    setRunning(true);
    try {
      const formData = new FormData();
      formData.append('plot_id', plotId);
      if (cropId) formData.append('crop_id', cropId);
      formData.append('capture_source', selectedSampleKey ? 'DEMO' : captureSource);
      if (notes) formData.append('notes', notes);
      if (file) {
        formData.append('file', file);
      } else if (selectedSampleKey) {
        formData.append('demo_sample_key', selectedSampleKey);
      }

      const { data } = await diagnosisApi.inspect(formData);
      setSelectedInspection(data);
      setFile(null);
      setNotes('');
      const iRes = await diagnosisApi.inspections({ limit: 30 });
      setInspections(iRes.data.items || []);
    } catch (err) {
      setError(err.friendlyMessage || 'Error ejecutando el diagnóstico IA');
    } finally {
      setRunning(false);
    }
  };

  const columns = [
    {
      key: 'inspection_code',
      header: 'Código',
      render: (r) => <span className="font-mono font-bold text-forest-800">{r.inspection_code}</span>,
    },
    { key: 'plot_code', header: 'Parcela', render: (r) => `${r.plot_code} · ${r.plot_name}` },
    {
      key: 'diagnosis',
      header: 'Resultado IA',
      render: (r) => (
        <span className="font-semibold text-slate-900">
          {r.diagnoses?.[0]?.detected_label || 'Sin resultado'}
        </span>
      ),
    },
    {
      key: 'confidence',
      header: 'Confianza',
      render: (r) =>
        r.diagnoses?.[0] ? `${Math.round(r.diagnoses[0].confidence * 100)}%` : '--',
    },
    {
      key: 'severity',
      header: 'Severidad',
      render: (r) =>
        r.diagnoses?.[0] ? <StatusBadge value={r.diagnoses[0].severity} /> : '--',
    },
    {
      key: 'inspected_at',
      header: 'Fecha',
      render: (r) => new Date(r.inspected_at).toLocaleString('es-PE'),
    },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-extrabold text-forest-950 flex items-center gap-2">
          <ScanSearch className="w-6 h-6 text-forest-700" /> Diagnóstico Fitosanitario Inteligente (IA)
        </h2>
        <p className="text-sm text-slate-500">
          Motor desacoplado (Modo Demo activo + hook YOLOv8/CNN) para detección de patologías en hojas de arroz.
        </p>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-6">
        {/* Upload / Demo Form */}
        <form
          onSubmit={handleAnalyze}
          className="xl:col-span-5 bg-white rounded-2xl border border-slate-200/80 p-5 shadow-card space-y-4 h-fit"
        >
          <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-forest-600" /> Nueva Inspección Foliar
          </h3>

          {error && (
            <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-xs font-semibold text-red-700">
              {error}
            </div>
          )}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-bold text-slate-600 mb-1">Parcela</label>
              <select
                required
                value={plotId}
                onChange={(e) => {
                  setPlotId(e.target.value);
                  setCropId('');
                }}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              >
                {plots.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.code} — {p.name}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-bold text-slate-600 mb-1">Cultivo (opcional)</label>
              <select
                value={cropId}
                onChange={(e) => setCropId(e.target.value)}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              >
                <option value="">Automático / General</option>
                {filteredCrops.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.variety} ({c.phenological_stage})
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* File upload dropzone */}
          <label className="flex flex-col items-center justify-center p-5 rounded-2xl border-2 border-dashed border-forest-300 bg-forest-50/40 hover:bg-forest-50 cursor-pointer transition-colors text-center">
            <Upload className="w-7 h-7 text-forest-700 mb-2" />
            <span className="text-sm font-bold text-forest-900">
              {file ? file.name : 'Subir fotografía foliar (PNG / JPG)'}
            </span>
            <span className="text-xs text-slate-500 mt-0.5">
              O selecciona una muestra demostrativa abajo
            </span>
            <input
              type="file"
              accept="image/png,image/jpeg,image/webp"
              className="hidden"
              onChange={(e) => {
                const f = e.target.files?.[0] || null;
                setFile(f);
                if (f) setSelectedSampleKey('');
              }}
            />
          </label>

          {/* Built-in Demo Samples */}
          <div className="space-y-2">
            <p className="text-xs font-bold uppercase tracking-wider text-slate-500 flex items-center gap-1.5">
              <ImagePlus className="w-3.5 h-3.5" /> Muestras Foliares de Demostración
            </p>
            <div className="grid grid-cols-1 gap-2 max-h-56 overflow-y-auto pr-1">
              {samples.map((s) => {
                const active = selectedSampleKey === s.key && !file;
                return (
                  <button
                    key={s.key}
                    type="button"
                    onClick={() => {
                      setSelectedSampleKey(s.key);
                      setFile(null);
                    }}
                    className={`flex items-center gap-3 p-2.5 rounded-xl border text-left transition-all ${
                      active
                        ? 'border-forest-600 bg-forest-50 ring-2 ring-forest-200'
                        : 'border-slate-200 hover:bg-slate-50'
                    }`}
                  >
                    <img
                      src={resolveAssetUrl(s.image_url)}
                      alt={s.name}
                      className="w-14 h-10 rounded-lg object-cover bg-forest-950 shrink-0"
                    />
                    <div className="min-w-0">
                      <p className="text-xs font-bold text-slate-900 truncate">{s.name}</p>
                      <p className="text-[11px] text-slate-500 truncate">{s.description}</p>
                    </div>
                  </button>
                );
              })}
            </div>
          </div>

          <input
            type="text"
            placeholder="Notas de campo (opcional)..."
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            className="w-full px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
          />

          <button
            type="submit"
            disabled={running}
            className="w-full py-3 rounded-xl bg-forest-700 hover:bg-forest-800 text-white font-bold text-sm shadow-sm disabled:opacity-60"
          >
            {running ? 'Procesando imagen con IA...' : 'Ejecutar Diagnóstico IA'}
          </button>
        </form>

        {/* Visual Comparator */}
        <div className="xl:col-span-7">
          <DiagnosisComparator inspection={selectedInspection} />
        </div>
      </div>

      {/* History Table */}
      <div className="space-y-3">
        <h3 className="text-lg font-bold text-forest-950">Historial de Inspecciones</h3>
        <DataTable
          columns={columns}
          data={inspections}
          onRowClick={(row) => setSelectedInspection(row)}
        />
      </div>
    </div>
  );
}
