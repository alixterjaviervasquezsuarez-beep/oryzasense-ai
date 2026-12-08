import { Cpu, Play, Plus, Trash2, Wifi } from 'lucide-react';
import { useCallback, useEffect, useState } from 'react';
import { DataTable, Modal, StatusBadge } from '../../components/ui';
import { useTelemetry } from '../../contexts/TelemetryContext';
import { devicesApi, plotsApi } from '../../core/api';

const INIT_DEVICE = {
  plot_id: '',
  device_uid: '',
  name: '',
  source_type: 'WOKWI',
  firmware_version: 'v2.1.0-wokwi',
};

export default function DevicesPage() {
  const { sourceFilter, simulateTick } = useTelemetry();
  const [devices, setDevices] = useState([]);
  const [plots, setPlots] = useState([]);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [form, setForm] = useState(INIT_DEVICE);
  const [simResult, setSimResult] = useState('');

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const params = sourceFilter !== 'ALL' ? { source_type: sourceFilter } : {};
      const [devRes, plotRes] = await Promise.all([
        devicesApi.list(params),
        plotsApi.list({ limit: 100 }),
      ]);
      setDevices(devRes.data.items || []);
      setPlots(plotRes.data.items || []);
    } finally {
      setLoading(false);
    }
  }, [sourceFilter]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleCreate = async (e) => {
    e.preventDefault();
    await devicesApi.create({ ...form, plot_id: Number(form.plot_id) });
    setModalOpen(false);
    setForm(INIT_DEVICE);
    await loadData();
  };

  const handleSimulate = async (device, anomaly = false) => {
    const res = await simulateTick({
      device_id: device.id,
      source_type: device.source_type,
      anomaly_mode: anomaly,
    });
    setSimResult(
      `Telemetría enviada desde ${res.device_uid} (${res.source_type}): Temp ${res.readings.TEMPERATURE}°C · Hum ${res.readings.HUMIDITY}%`
    );
    await loadData();
  };

  const handleDelete = async (row) => {
    if (!window.confirm(`¿Eliminar dispositivo ${row.device_uid}?`)) return;
    await devicesApi.remove(row.id);
    await loadData();
  };

  const columns = [
    {
      key: 'device_uid',
      header: 'Nodo / UID',
      render: (r) => (
        <div>
          <p className="font-mono font-bold text-forest-900">{r.device_uid}</p>
          <p className="text-xs text-slate-500">{r.name}</p>
        </div>
      ),
    },
    {
      key: 'plot_code',
      header: 'Parcela',
      render: (r) => (
        <span>
          <strong className="text-forest-800">{r.plot_code}</strong> · {r.plot_name}
        </span>
      ),
    },
    { key: 'source_type', header: 'Fuente', render: (r) => <StatusBadge value={r.source_type} /> },
    { key: 'status', header: 'Estado', render: (r) => <StatusBadge value={r.status} /> },
    {
      key: 'battery_level',
      header: 'Batería / Señal',
      render: (r) => (
        <span className="text-xs font-medium text-slate-700">
          {r.battery_level}% · {r.signal_strength} dBm
        </span>
      ),
    },
    {
      key: 'mqtt_topic',
      header: 'Tópico MQTT',
      render: (r) => <code className="text-xs bg-slate-100 px-2 py-1 rounded">{r.mqtt_topic}</code>,
    },
    {
      key: 'actions',
      header: 'Acciones',
      render: (r) => (
        <div className="flex items-center gap-1.5">
          <button
            type="button"
            onClick={() => handleSimulate(r, false)}
            className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-forest-50 hover:bg-forest-100 text-forest-800 text-xs font-bold"
            title="Simular lectura normal MQTT/REST"
          >
            <Play className="w-3.5 h-3.5" /> Ping
          </button>
          <button
            type="button"
            onClick={() => handleDelete(r)}
            className="p-1.5 rounded-lg text-red-600 hover:bg-red-50"
          >
            <Trash2 className="w-4 h-4" />
          </button>
        </div>
      ),
    },
  ];

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-extrabold text-forest-950 flex items-center gap-2">
            <Cpu className="w-6 h-6 text-forest-700" /> Dispositivos IoT (Wokwi & Raspberry Pi)
          </h2>
          <p className="text-sm text-slate-500">
            Control de gateways Raspberry Pi, nodos ESP32 en campo y simuladores Wokwi conectados vía Mosquitto.
          </p>
        </div>
        <button
          type="button"
          onClick={() => setModalOpen(true)}
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-forest-700 hover:bg-forest-800 text-white text-sm font-bold"
        >
          <Plus className="w-4 h-4" /> Registrar Dispositivo
        </button>
      </div>

      {simResult && (
        <div className="p-3.5 rounded-xl bg-forest-50 border border-forest-200 text-xs font-semibold text-forest-900 flex items-center gap-2">
          <Wifi className="w-4 h-4 text-forest-600" /> {simResult}
        </div>
      )}

      <DataTable columns={columns} data={devices} loading={loading} />

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title="Registrar Nuevo Dispositivo IoT">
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
          <div className="grid grid-cols-2 gap-3">
            <input
              required
              placeholder="UID (ej. ESP32-WOKWI-03)"
              value={form.device_uid}
              onChange={(e) => setForm({ ...form, device_uid: e.target.value })}
              className="px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
            />
            <select
              value={form.source_type}
              onChange={(e) => setForm({ ...form, source_type: e.target.value })}
              className="px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
            >
              <option value="WOKWI">Wokwi ESP32</option>
              <option value="RASPBERRY_PI">Raspberry Pi</option>
              <option value="ESP32">ESP32 Campo</option>
            </select>
          </div>
          <input
            required
            placeholder="Nombre descriptivo del nodo"
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
            className="w-full px-3.5 py-2 rounded-xl border border-slate-300 text-sm"
          />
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
              Guardar Nodo
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
