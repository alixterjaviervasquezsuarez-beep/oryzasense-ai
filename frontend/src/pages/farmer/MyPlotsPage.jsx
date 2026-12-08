import { MapPin, Plus } from 'lucide-react';
import { useCallback, useEffect, useState } from 'react';
import PlotsMap from '../../components/maps/PlotsMap';
import { DataTable, Modal, StatusBadge } from '../../components/ui';
import { plotsApi } from '../../core/api';

export default function MyPlotsPage() {
  const [plots, setPlots] = useState([]);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [form, setForm] = useState({
    code: '',
    name: '',
    area_hectares: 5.5,
    latitude: -6.646,
    longitude: -79.793,
    soil_type: 'Franco Arcilloso',
    irrigation_type: 'Inundación controlada (Poza)',
  });

  const loadPlots = useCallback(async () => {
    setLoading(true);
    try {
      const { data } = await plotsApi.list();
      setPlots(data.items || []);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadPlots();
  }, [loadPlots]);

  const handleCreate = async (e) => {
    e.preventDefault();
    await plotsApi.create({
      ...form,
      area_hectares: Number(form.area_hectares),
      latitude: Number(form.latitude),
      longitude: Number(form.longitude),
    });
    setModalOpen(false);
    setForm({ ...form, code: '', name: '' });
    await loadPlots();
  };

  const pins = plots.map((p, i) => ({
    ...p,
    pin_number: i + 1,
    variety: p.active_variety,
    online_devices: p.devices_count,
    active_alerts: p.alerts_count,
  }));

  const columns = [
    { key: 'code', header: 'Código', render: (r) => <span className="font-mono font-bold text-forest-800">{r.code}</span> },
    { key: 'name', header: 'Nombre de Parcela' },
    { key: 'area_hectares', header: 'Área', render: (r) => `${r.area_hectares} ha` },
    { key: 'active_variety', header: 'Variedad Activa', render: (r) => r.active_variety || 'Sin cultivo' },
    { key: 'soil_type', header: 'Suelo' },
    { key: 'status', header: 'Estado', render: (r) => <StatusBadge value={r.status} /> },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-extrabold text-forest-950 flex items-center gap-2">
            <MapPin className="w-6 h-6 text-forest-700" /> Mis Parcelas
          </h2>
          <p className="text-sm text-slate-500">Ubicación geográfica, área y estado fitosanitario de tus lotes.</p>
        </div>
        <button
          type="button"
          onClick={() => setModalOpen(true)}
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-forest-700 hover:bg-forest-800 text-white text-sm font-bold"
        >
          <Plus className="w-4 h-4" /> Registrar Parcela
        </button>
      </div>

      <PlotsMap pins={pins} height="h-[340px]" />

      <DataTable columns={columns} data={plots} loading={loading} />

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title="Añadir Mi Parcela">
        <form onSubmit={handleCreate} className="space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <input
              required
              placeholder="Código (ej. P-08)"
              value={form.code}
              onChange={(e) => setForm({ ...form, code: e.target.value })}
              className="px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
            />
            <input
              required
              type="number"
              step="0.1"
              placeholder="Área (ha)"
              value={form.area_hectares}
              onChange={(e) => setForm({ ...form, area_hectares: e.target.value })}
              className="px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
            />
          </div>
          <input
            required
            placeholder="Nombre de la parcela"
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
            className="w-full px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
          />
          <div className="grid grid-cols-2 gap-3">
            <input
              required
              type="number"
              step="0.0001"
              value={form.latitude}
              onChange={(e) => setForm({ ...form, latitude: e.target.value })}
              className="px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
            />
            <input
              required
              type="number"
              step="0.0001"
              value={form.longitude}
              onChange={(e) => setForm({ ...form, longitude: e.target.value })}
              className="px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
            />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setModalOpen(false)} className="px-4 py-2 rounded-xl border border-slate-300 text-sm">
              Cancelar
            </button>
            <button type="submit" className="px-5 py-2 rounded-xl bg-forest-700 text-white text-sm font-bold">
              Guardar
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
