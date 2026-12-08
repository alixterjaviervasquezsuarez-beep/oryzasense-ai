import { BookOpen, Bug, Plus, Search, ShieldAlert, Trash2 } from 'lucide-react';
import { useCallback, useEffect, useState } from 'react';
import { Modal, StatusBadge } from '../../components/ui';
import { catalogApi } from '../../core/api';

export default function CatalogPage() {
  const [tab, setTab] = useState('diseases');
  const [diseases, setDiseases] = useState([]);
  const [pests, setPests] = useState([]);
  const [search, setSearch] = useState('');
  const [modalOpen, setModalOpen] = useState(false);

  const [diseaseForm, setDiseaseForm] = useState({
    code: '',
    common_name: '',
    scientific_name: '',
    pathogen_type: 'FUNGUS',
    severity_level: 'HIGH',
    symptoms: '',
    favorable_conditions: '',
    recommended_treatment: '',
    prevention_measures: '',
  });

  const [pestForm, setPestForm] = useState({
    code: '',
    common_name: '',
    scientific_name: '',
    pest_type: 'INSECT',
    damage_stage: 'Macollamiento',
    severity_level: 'HIGH',
    symptoms: '',
    biological_control: '',
    chemical_control: '',
    monitoring_threshold: '',
  });

  const loadCatalog = useCallback(async () => {
    const params = search ? { search } : {};
    const [dRes, pRes] = await Promise.all([
      catalogApi.diseases(params),
      catalogApi.pests(params),
    ]);
    setDiseases(dRes.data.items || []);
    setPests(pRes.data.items || []);
  }, [search]);

  useEffect(() => {
    loadCatalog();
  }, [loadCatalog]);

  const handleSave = async (e) => {
    e.preventDefault();
    if (tab === 'diseases') {
      await catalogApi.createDisease(diseaseForm);
    } else {
      await catalogApi.createPest(pestForm);
    }
    setModalOpen(false);
    await loadCatalog();
  };

  const handleDelete = async (id) => {
    if (!window.confirm('¿Eliminar este registro del catálogo fitosanitario?')) return;
    if (tab === 'diseases') {
      await catalogApi.deleteDisease(id);
    } else {
      await catalogApi.deletePest(id);
    }
    await loadCatalog();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-extrabold text-forest-950 flex items-center gap-2">
            <BookOpen className="w-6 h-6 text-forest-700" /> Catálogo Fitosanitario del Arroz
          </h2>
          <p className="text-sm text-slate-500">
            Base de conocimiento de enfermedades y plagas vinculada al motor de diagnóstico IA.
          </p>
        </div>
        <button
          type="button"
          onClick={() => setModalOpen(true)}
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-forest-700 hover:bg-forest-800 text-white text-sm font-bold"
        >
          <Plus className="w-4 h-4" /> {tab === 'diseases' ? 'Nueva Enfermedad' : 'Nueva Plaga'}
        </button>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex gap-2 bg-white p-1.5 rounded-xl border border-slate-200">
          <button
            type="button"
            onClick={() => setTab('diseases')}
            className={`inline-flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-bold transition-colors ${
              tab === 'diseases' ? 'bg-forest-700 text-white' : 'text-slate-600 hover:bg-slate-100'
            }`}
          >
            <ShieldAlert className="w-4 h-4" /> Enfermedades ({diseases.length})
          </button>
          <button
            type="button"
            onClick={() => setTab('pests')}
            className={`inline-flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-bold transition-colors ${
              tab === 'pests' ? 'bg-forest-700 text-white' : 'text-slate-600 hover:bg-slate-100'
            }`}
          >
            <Bug className="w-4 h-4" /> Plagas ({pests.length})
          </button>
        </div>

        <div className="relative w-72">
          <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Filtrar por nombre o código..."
            className="w-full pl-10 pr-4 py-2 rounded-xl bg-white border border-slate-200 text-sm outline-none focus:ring-2 focus:ring-forest-600"
          />
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {(tab === 'diseases' ? diseases : pests).map((item) => (
          <div
            key={item.id}
            className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-card space-y-3"
          >
            <div className="flex items-start justify-between gap-2">
              <div>
                <span className="text-xs font-mono font-bold text-forest-700 bg-forest-50 px-2 py-0.5 rounded">
                  {item.code}
                </span>
                <h3 className="text-base font-extrabold text-slate-900 mt-1">{item.common_name}</h3>
                <p className="text-xs italic text-slate-500">{item.scientific_name}</p>
              </div>
              <div className="flex items-center gap-2">
                <StatusBadge value={item.severity_level} />
                <button
                  type="button"
                  onClick={() => handleDelete(item.id)}
                  className="p-1.5 rounded-lg text-red-600 hover:bg-red-50"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            </div>

            <div className="text-xs text-slate-700 space-y-1.5 pt-2 border-t border-slate-100">
              <p>
                <strong className="text-forest-900">Síntomas:</strong> {item.symptoms}
              </p>
              {tab === 'diseases' ? (
                <>
                  <p>
                    <strong className="text-forest-900">Condiciones favorables:</strong>{' '}
                    {item.favorable_conditions}
                  </p>
                  <p>
                    <strong className="text-forest-900">Tratamiento recomendado:</strong>{' '}
                    {item.recommended_treatment}
                  </p>
                </>
              ) : (
                <>
                  <p>
                    <strong className="text-forest-900">Control biológico:</strong>{' '}
                    {item.biological_control}
                  </p>
                  <p>
                    <strong className="text-forest-900">Umbral de monitoreo:</strong>{' '}
                    {item.monitoring_threshold}
                  </p>
                </>
              )}
            </div>
          </div>
        ))}
      </div>

      <Modal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        title={tab === 'diseases' ? 'Registrar Enfermedad' : 'Registrar Plaga'}
      >
        <form onSubmit={handleSave} className="space-y-3">
          {tab === 'diseases' ? (
            <>
              <div className="grid grid-cols-2 gap-3">
                <input
                  required
                  placeholder="Código (ej. MAG-06)"
                  value={diseaseForm.code}
                  onChange={(e) => setDiseaseForm({ ...diseaseForm, code: e.target.value })}
                  className="px-3 py-2 rounded-xl border border-slate-300 text-sm"
                />
                <select
                  value={diseaseForm.severity_level}
                  onChange={(e) => setDiseaseForm({ ...diseaseForm, severity_level: e.target.value })}
                  className="px-3 py-2 rounded-xl border border-slate-300 text-sm"
                >
                  <option value="LOW">Baja</option>
                  <option value="MODERATE">Moderada</option>
                  <option value="HIGH">Alta</option>
                  <option value="CRITICAL">Crítica</option>
                </select>
              </div>
              <input
                required
                placeholder="Nombre común"
                value={diseaseForm.common_name}
                onChange={(e) => setDiseaseForm({ ...diseaseForm, common_name: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
              <input
                required
                placeholder="Nombre científico"
                value={diseaseForm.scientific_name}
                onChange={(e) => setDiseaseForm({ ...diseaseForm, scientific_name: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
              <textarea
                required
                placeholder="Síntomas principales..."
                value={diseaseForm.symptoms}
                onChange={(e) => setDiseaseForm({ ...diseaseForm, symptoms: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
              <textarea
                required
                placeholder="Tratamiento recomendado..."
                value={diseaseForm.recommended_treatment}
                onChange={(e) =>
                  setDiseaseForm({ ...diseaseForm, recommended_treatment: e.target.value })
                }
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
              <input
                required
                placeholder="Condiciones favorables"
                value={diseaseForm.favorable_conditions}
                onChange={(e) =>
                  setDiseaseForm({ ...diseaseForm, favorable_conditions: e.target.value })
                }
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
              <input
                required
                placeholder="Medidas de prevención"
                value={diseaseForm.prevention_measures}
                onChange={(e) =>
                  setDiseaseForm({ ...diseaseForm, prevention_measures: e.target.value })
                }
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
            </>
          ) : (
            <>
              <div className="grid grid-cols-2 gap-3">
                <input
                  required
                  placeholder="Código (ej. SPO-05)"
                  value={pestForm.code}
                  onChange={(e) => setPestForm({ ...pestForm, code: e.target.value })}
                  className="px-3 py-2 rounded-xl border border-slate-300 text-sm"
                />
                <select
                  value={pestForm.severity_level}
                  onChange={(e) => setPestForm({ ...pestForm, severity_level: e.target.value })}
                  className="px-3 py-2 rounded-xl border border-slate-300 text-sm"
                >
                  <option value="LOW">Baja</option>
                  <option value="MODERATE">Moderada</option>
                  <option value="HIGH">Alta</option>
                  <option value="CRITICAL">Crítica</option>
                </select>
              </div>
              <input
                required
                placeholder="Nombre común"
                value={pestForm.common_name}
                onChange={(e) => setPestForm({ ...pestForm, common_name: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
              <input
                required
                placeholder="Nombre científico"
                value={pestForm.scientific_name}
                onChange={(e) => setPestForm({ ...pestForm, scientific_name: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
              <textarea
                required
                placeholder="Síntomas de daño..."
                value={pestForm.symptoms}
                onChange={(e) => setPestForm({ ...pestForm, symptoms: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
              <input
                required
                placeholder="Control biológico"
                value={pestForm.biological_control}
                onChange={(e) => setPestForm({ ...pestForm, biological_control: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
              <input
                required
                placeholder="Control químico"
                value={pestForm.chemical_control}
                onChange={(e) => setPestForm({ ...pestForm, chemical_control: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
              <input
                required
                placeholder="Umbral de monitoreo"
                value={pestForm.monitoring_threshold}
                onChange={(e) => setPestForm({ ...pestForm, monitoring_threshold: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
            </>
          )}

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
              Guardar en Catálogo
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
