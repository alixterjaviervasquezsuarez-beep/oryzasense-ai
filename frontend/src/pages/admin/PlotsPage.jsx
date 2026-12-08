import { MapPin, Plus, Trash2 } from 'lucide-react';
import { useCallback, useEffect, useState } from 'react';
import PlotsMap from '../../components/maps/PlotsMap';
import { DataTable, Modal, StatusBadge } from '../../components/ui';
import { farmersApi, plotsApi } from '../../core/api';

const INIT_PLOT = {
  farmer_id: '',
  code: '',
  name: '',
  area_hectares: 8.0,
  latitude: -6.645,
  longitude: -79.79,
  soil_type: 'Franco Arcilloso',
  irrigation_type: 'Inundación controlada (Poza)',
  status: 'OPTIMAL',
};

export default function PlotsPage() {
  const [plots, setPlots] = useState([]);
  const [farmers, setFarmers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [form, setForm] = useState(INIT_PLOT);
  const [error, setError] = useState('');

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [plotsRes, farmersRes] = await Promise.all([
        plotsApi.list(),
        farmersApi.list({ limit: 100 }),
      ]);
      setPlots(plotsRes.data.items || []);
      setFarmers(farmersRes.data.items || []);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleCreate = async (e) => {
    e.preventDefault();
    setError('');
    try {
      await plotsApi.create({
        ...form,
        farmer_id: Number(form.farmer_id),
        area_hectares: Number(form.area_hectares),
        latitude: Number(form.latitude),
        longitude: Number(form.longitude),
      });
      setModalOpen(false);
      setForm(INIT_PLOT);
      await loadData();
    } catch (err) {
      setError(err.friendlyMessage || 'Error al crear parcela');
    }
  };

  const handleDelete = async (row) => {
    if (!window.confirm(`¿Eliminar parcela ${row.code} - ${row.name}?`)) return;
    await plotsApi.remove(row.id);
    await loadData();
  };

  const mapPins = plots.map((p, idx) => ({
    ...p,
    pin_number: idx + 1,
    variety: p.active_variety,
    online_devices: p.devices_count,
    active_alerts: p.alerts_count,
  }));

  const columns = [
    {
      key: 'code',
      header: 'Código',
      render: (r) => <span className="font-mono font-bold text-forest-800">{r.code}</span>,
    },
    {
      key: 'name',
      header: 'Parcela',
      render: (r) => (
        <div>
          <p className="font-bold text-slate-900">{r.name}</p>
          <p className="text-xs text-slate-500">{r.farmer_name} · {r.farm_name}</p>
        </div>
      ),
    },
    { key: 'area_hectares', header: 'Área', render: (r) => `${r.area_hectares} ha` },
    { key: 'active_variety', header: 'Variedad Activa', render: (r) => r.active_variety || 'Sin cultivo' },
    { key: 'irrigation_type', header: 'Riego' },
    { key: 'status', header: 'Estado', render: (r) => <StatusBadge value={r.status} /> },
    {
      key: 'actions',
      header: 'Acciones',
      render: (r) => (
        <button
          type="button"
          onClick={() => handleDelete(r)}
          className="p-2 rounded-lg text-red-600 hover:bg-red-50"
        >
          <Trash2 className="w-4 h-4" />
        </button>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-extrabold text-forest-950 flex items-center gap-2">
            <MapPin className="w-6 h-6 text-forest-700" /> Parcelas Arroceras
          </h2>
          <p className="text-sm text-slate-500">
            Georreferenciación de pozas, hectáreas y monitoreo de estado sanitario.
          </p>
        </div>
        <button
          type="button"
          onClick={() => setModalOpen(true)}
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-forest-700 hover:bg-forest-800 text-white text-sm font-bold"
        >
          <Plus className="w-4 h-4" /> Nueva Parcela
        </button>
      </div>

      <PlotsMap pins={mapPins} height="h-[340px]" />

      <DataTable columns={columns} data={plots} loading={loading} />

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title="Registrar Nueva Parcela">
        <form onSubmit={handleCreate} className="space-y-3">
          {error && <div className="p-3 rounded-xl bg-red-50 text-xs text-red-700">{error}</div>}
          <select
            required
            value={form.farmer_id}
            onChange={(e) => setForm({ ...form, farmer_id: e.target.value })}
            className="w-full px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
          >
            <option value="">Seleccionar agricultor propietario...</option>
            {farmers.map((f) => (
              <option key={f.id} value={f.id}>
                {f.full_name} — {f.farm_name}
              </option>
            ))}
          </select>
          <div className="grid grid-cols-2 gap-3">
            <input
              required
              placeholder="Código (ej. P-07)"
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
            placeholder="Nombre descriptivo de la parcela"
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
            className="w-full px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
          />
          <div className="grid grid-cols-2 gap-3">
            <input
              required
              type="number"
              step="0.0001"
              placeholder="Latitud"
              value={form.latitude}
              onChange={(e) => setForm({ ...form, latitude: e.target.value })}
              className="px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
            />
            <input
              required
              type="number"
              step="0.0001"
              placeholder="Longitud"
              value={form.longitude}
              onChange={(e) => setForm({ ...form, longitude: e.target.value })}
              className="px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
            />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setModalOpen(false)}
              className="px-4 py-2 rounded-xl border border-slate-300 text-sm font-semibold"
            >
              Cancelar
            </button>
            <button
              type="submit"
              className="px-5 py-2 rounded-xl bg-forest-700 text-white text-sm font-bold"
            >
              Guardar Parcela
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
