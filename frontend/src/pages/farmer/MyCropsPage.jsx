import { Plus, Sprout } from 'lucide-react';
import { useCallback, useEffect, useState } from 'react';
import { DataTable, Modal, StatusBadge } from '../../components/ui';
import { cropsApi, plotsApi } from '../../core/api';

const STAGES = [
  'GERMINATION',
  'VEGETATIVE',
  'TILLERING',
  'PANICLE_INITIATION',
  'FLOWERING',
  'MATURATION',
  'HARVESTED',
];

export default function MyCropsPage() {
  const [crops, setCrops] = useState([]);
  const [plots, setPlots] = useState([]);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [form, setForm] = useState({
    plot_id: '',
    variety: 'INIA 509 - La Esperanza',
    phenological_stage: 'VEGETATIVE',
    sowing_date: new Date().toISOString().slice(0, 10),
    estimated_yield_tons: 9.0,
  });

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [cRes, pRes] = await Promise.all([cropsApi.list(), plotsApi.list()]);
      setCrops(cRes.data.items || []);
      setPlots(pRes.data.items || []);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleCreate = async (e) => {
    e.preventDefault();
    await cropsApi.create({
      ...form,
      plot_id: Number(form.plot_id),
      estimated_yield_tons: Number(form.estimated_yield_tons),
    });
    setModalOpen(false);
    await loadData();
  };

  const handleStageAdvance = async (crop, newStage) => {
    await cropsApi.update(crop.id, {
      phenological_stage: newStage,
      status: newStage === 'HARVESTED' ? 'HARVESTED' : crop.status,
    });
    await loadData();
  };

  const columns = [
    { key: 'plot_code', header: 'Parcela', render: (r) => <span className="font-bold text-forest-800">{r.plot_code} · {r.plot_name}</span> },
    { key: 'variety', header: 'Variedad de Arroz', render: (r) => <span className="font-semibold text-slate-900">{r.variety}</span> },
    {
      key: 'phenological_stage',
      header: 'Etapa Fenológica',
      render: (r) => (
        <select
          value={r.phenological_stage}
          onChange={(e) => handleStageAdvance(r, e.target.value)}
          className="px-2.5 py-1 rounded-lg border border-slate-200 bg-slate-50 text-xs font-semibold"
        >
          {STAGES.map((st) => (
            <option key={st} value={st}>
              {st}
            </option>
          ))}
        </select>
      ),
    },
    { key: 'sowing_date', header: 'Siembra' },
    { key: 'estimated_yield_tons', header: 'Rend. Est.', render: (r) => `${r.estimated_yield_tons} t/ha` },
    {
      key: 'health_score',
      header: 'Salud',
      render: (r) => (
        <span className={`font-bold ${r.health_score >= 85 ? 'text-emerald-700' : 'text-amber-700'}`}>
          {r.health_score}%
        </span>
      ),
    },
    { key: 'status', header: 'Estado', render: (r) => <StatusBadge value={r.status} /> },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-extrabold text-forest-950 flex items-center gap-2">
            <Sprout className="w-6 h-6 text-forest-700" /> Mis Cultivos de Arroz
          </h2>
          <p className="text-sm text-slate-500">Seguimiento fenológico, variedades sembradas y rendimiento estimado.</p>
        </div>
        <button
          type="button"
          onClick={() => setModalOpen(true)}
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-forest-700 hover:bg-forest-800 text-white text-sm font-bold"
        >
          <Plus className="w-4 h-4" /> Registrar Campaña
        </button>
      </div>

      <DataTable columns={columns} data={crops} loading={loading} />

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title="Registrar Campaña de Arroz">
        <form onSubmit={handleCreate} className="space-y-3">
          <select
            required
            value={form.plot_id}
            onChange={(e) => setForm({ ...form, plot_id: e.target.value })}
            className="w-full px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
          >
            <option value="">Seleccionar parcela...</option>
            {plots.map((p) => (
              <option key={p.id} value={p.id}>
                {p.code} — {p.name}
              </option>
            ))}
          </select>
          <input
            required
            placeholder="Variedad (ej. INIA 509 - La Esperanza)"
            value={form.variety}
            onChange={(e) => setForm({ ...form, variety: e.target.value })}
            className="w-full px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
          />
          <div className="grid grid-cols-2 gap-3">
            <select
              value={form.phenological_stage}
              onChange={(e) => setForm({ ...form, phenological_stage: e.target.value })}
              className="px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
            >
              {STAGES.map((st) => (
                <option key={st} value={st}>
                  {st}
                </option>
              ))}
            </select>
            <input
              type="date"
              required
              value={form.sowing_date}
              onChange={(e) => setForm({ ...form, sowing_date: e.target.value })}
              className="px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
            />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setModalOpen(false)} className="px-4 py-2 rounded-xl border border-slate-300 text-sm">
              Cancelar
            </button>
            <button type="submit" className="px-5 py-2 rounded-xl bg-forest-700 text-white text-sm font-bold">
              Guardar Cultivo
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
