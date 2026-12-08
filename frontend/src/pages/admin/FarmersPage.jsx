import { Plus, Search, Trash2, Users } from 'lucide-react';
import { useCallback, useEffect, useState } from 'react';
import { DataTable, Modal, StatusBadge } from '../../components/ui';
import { farmersApi } from '../../core/api';

const INITIAL_FORM = {
  full_name: '',
  email: '',
  password: '',
  phone: '',
  document_id: '',
  farm_name: '',
  region: 'Lambayeque',
  province: '',
  district: '',
  experience_years: 5,
};

export default function FarmersPage() {
  const [farmers, setFarmers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [modalOpen, setModalOpen] = useState(false);
  const [form, setForm] = useState(INITIAL_FORM);
  const [error, setError] = useState('');
  const [saving, setSaving] = useState(false);

  const loadFarmers = useCallback(async () => {
    setLoading(true);
    try {
      const { data } = await farmersApi.list(search ? { search } : {});
      setFarmers(data.items || []);
    } finally {
      setLoading(false);
    }
  }, [search]);

  useEffect(() => {
    loadFarmers();
  }, [loadFarmers]);

  const handleCreate = async (e) => {
    e.preventDefault();
    setError('');
    setSaving(true);
    try {
      await farmersApi.create({
        user: {
          full_name: form.full_name,
          email: form.email,
          password: form.password,
          phone: form.phone,
        },
        document_id: form.document_id,
        farm_name: form.farm_name,
        region: form.region,
        province: form.province,
        district: form.district,
        experience_years: Number(form.experience_years),
      });
      setModalOpen(false);
      setForm(INITIAL_FORM);
      await loadFarmers();
    } catch (err) {
      setError(err.friendlyMessage || 'Error al registrar agricultor');
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (row) => {
    if (!window.confirm(`¿Eliminar al agricultor ${row.full_name} y sus parcelas?`)) return;
    await farmersApi.remove(row.id);
    await loadFarmers();
  };

  const columns = [
    {
      key: 'full_name',
      header: 'Productor',
      render: (r) => (
        <div>
          <p className="font-bold text-slate-900">{r.full_name}</p>
          <p className="text-xs text-slate-500">{r.email}</p>
        </div>
      ),
    },
    { key: 'farm_name', header: 'Fundo / Cooperativa' },
    {
      key: 'region',
      header: 'Ubicación',
      render: (r) => `${r.region}${r.district ? ` · ${r.district}` : ''}`,
    },
    { key: 'document_id', header: 'DNI / RUC' },
    {
      key: 'plots_count',
      header: 'Parcelas / Área',
      render: (r) => (
        <span className="font-semibold text-forest-800">
          {r.plots_count} parcelas ({r.total_hectares} ha)
        </span>
      ),
    },
    {
      key: 'is_active',
      header: 'Estado',
      render: (r) => <StatusBadge value={r.is_active ? 'ACTIVE' : 'OFFLINE'} />,
    },
    {
      key: 'actions',
      header: 'Acciones',
      render: (r) => (
        <button
          type="button"
          onClick={() => handleDelete(r)}
          className="p-2 rounded-lg text-red-600 hover:bg-red-50 transition-colors"
          title="Eliminar agricultor"
        >
          <Trash2 className="w-4 h-4" />
        </button>
      ),
    },
  ];

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-extrabold text-forest-950 flex items-center gap-2">
            <Users className="w-6 h-6 text-forest-700" /> Gestión de Agricultores
          </h2>
          <p className="text-sm text-slate-500">
            Administra productores arroceros, sus fundos y asignación de cuentas.
          </p>
        </div>
        <button
          type="button"
          onClick={() => setModalOpen(true)}
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-forest-700 hover:bg-forest-800 text-white text-sm font-bold shadow-sm"
        >
          <Plus className="w-4 h-4" /> Nuevo Agricultor
        </button>
      </div>

      <div className="relative max-w-sm">
        <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
        <input
          type="text"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Buscar por nombre, fundo o región..."
          className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-white border border-slate-200 text-sm outline-none focus:ring-2 focus:ring-forest-600"
        />
      </div>

      <DataTable columns={columns} data={farmers} loading={loading} />

      <Modal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        title="Registrar Nuevo Agricultor"
        subtitle="Se creará la cuenta de acceso con rol FARMER y su perfil productivo."
      >
        <form onSubmit={handleCreate} className="space-y-4">
          {error && (
            <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-xs font-semibold text-red-700">
              {error}
            </div>
          )}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <input
              required
              placeholder="Nombre completo"
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              className="px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
            />
            <input
              required
              type="email"
              placeholder="Correo electrónico"
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              className="px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
            />
            <input
              required
              type="password"
              minLength={6}
              placeholder="Contraseña inicial"
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              className="px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
            />
            <input
              placeholder="Teléfono (+51...)"
              value={form.phone}
              onChange={(e) => setForm({ ...form, phone: e.target.value })}
              className="px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
            />
            <input
              required
              placeholder="DNI / RUC"
              value={form.document_id}
              onChange={(e) => setForm({ ...form, document_id: e.target.value })}
              className="px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
            />
            <input
              required
              placeholder="Nombre del Fundo / Cooperativa"
              value={form.farm_name}
              onChange={(e) => setForm({ ...form, farm_name: e.target.value })}
              className="px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
            />
            <input
              required
              placeholder="Región (ej. Lambayeque)"
              value={form.region}
              onChange={(e) => setForm({ ...form, region: e.target.value })}
              className="px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
            />
            <input
              placeholder="Distrito"
              value={form.district}
              onChange={(e) => setForm({ ...form, district: e.target.value })}
              className="px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
            />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setModalOpen(false)}
              className="px-4 py-2 rounded-xl border border-slate-300 text-sm font-semibold text-slate-700"
            >
              Cancelar
            </button>
            <button
              type="submit"
              disabled={saving}
              className="px-5 py-2 rounded-xl bg-forest-700 hover:bg-forest-800 text-white text-sm font-bold"
            >
              {saving ? 'Guardando...' : 'Crear Agricultor'}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
