import { Cpu, Play, Wifi } from 'lucide-react';
import { useCallback, useEffect, useState } from 'react';
import { StatusBadge } from '../../components/ui';
import { useTelemetry } from '../../contexts/TelemetryContext';
import { devicesApi } from '../../core/api';

export default function MyDevicesPage() {
  const { sourceFilter, simulateTick } = useTelemetry();
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [feedback, setFeedback] = useState('');

  const loadDevices = useCallback(async () => {
    setLoading(true);
    try {
      const params = sourceFilter !== 'ALL' ? { source_type: sourceFilter } : {};
      const { data } = await devicesApi.list(params);
      setDevices(data.items || []);
    } finally {
      setLoading(false);
    }
  }, [sourceFilter]);

  useEffect(() => {
    loadDevices();
  }, [loadDevices]);

  const handleTestPing = async (device) => {
    const res = await simulateTick({ device_id: device.id, source_type: device.source_type });
    setFeedback(`Lectura recibida de ${res.device_uid}: ${res.readings.TEMPERATURE}°C · ${res.readings.HUMIDITY}% HR`);
    await loadDevices();
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-extrabold text-forest-950 flex items-center gap-2">
          <Cpu className="w-6 h-6 text-forest-700" /> Mis Dispositivos IoT
        </h2>
        <p className="text-sm text-slate-500">
          Estado de sensores instalados en tus parcelas (Wokwi ESP32 y Raspberry Pi).
        </p>
      </div>

      {feedback && (
        <div className="p-3.5 rounded-xl bg-forest-50 border border-forest-200 text-xs font-semibold text-forest-900 flex items-center gap-2">
          <Wifi className="w-4 h-4 text-forest-700" /> {feedback}
        </div>
      )}

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 animate-pulse">
          {[1, 2].map((i) => (
            <div key={i} className="h-48 bg-white rounded-2xl border border-slate-200" />
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          {devices.map((dev) => (
            <div
              key={dev.id}
              className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-card space-y-4"
            >
              <div className="flex items-start justify-between gap-3">
                <div>
                  <div className="flex items-center gap-2">
                    <span className="font-mono font-bold text-sm text-forest-900">{dev.device_uid}</span>
                    <StatusBadge value={dev.source_type} />
                  </div>
                  <h3 className="text-base font-bold text-slate-900 mt-1">{dev.name}</h3>
                  <p className="text-xs text-slate-500">
                    Parcela: <strong>{dev.plot_code}</strong> · {dev.plot_name}
                  </p>
                </div>
                <div className="flex flex-col items-end gap-2">
                  <StatusBadge value={dev.status} />
                  <button
                    type="button"
                    onClick={() => handleTestPing(dev)}
                    className="inline-flex items-center gap-1 px-3 py-1.5 rounded-xl bg-forest-50 hover:bg-forest-100 text-forest-800 text-xs font-bold"
                  >
                    <Play className="w-3.5 h-3.5" /> Simular Lectura
                  </button>
                </div>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-3 gap-2.5 pt-2 border-t border-slate-100">
                {(dev.sensors || []).map((sensor) => (
                  <div key={sensor.id} className="p-2.5 rounded-xl bg-slate-50 border border-slate-100">
                    <p className="text-[10px] font-bold uppercase text-slate-500">{sensor.sensor_type}</p>
                    <p className="text-sm font-extrabold text-forest-950 mt-0.5">
                      {sensor.latest_value !== null && sensor.latest_value !== undefined
                        ? `${sensor.latest_value} ${sensor.unit}`
                        : '--'}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
