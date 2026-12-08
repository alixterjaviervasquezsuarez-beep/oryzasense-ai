import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react';
import { alertsApi, telemetryApi } from '../core/api';
import { useAuth } from './AuthContext';

const TelemetryContext = createContext(null);

const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000/api/v1/ws/telemetry';

export function TelemetryProvider({ children }) {
  const { isAuthenticated } = useAuth();
  const [sourceFilter, setSourceFilter] = useState('ALL'); // ALL | WOKWI | RASPBERRY_PI
  const [wsStatus, setWsStatus] = useState('DISCONNECTED');
  const [liveReadings, setLiveReadings] = useState([]);
  const [liveAlerts, setLiveAlerts] = useState([]);
  const [unreadAlertsCount, setUnreadAlertsCount] = useState(0);
  const wsRef = useRef(null);
  const reconnectTimerRef = useRef(null);

  const fetchAlertsSummary = useCallback(async () => {
    if (!isAuthenticated) return;
    try {
      const params = sourceFilter !== 'ALL' ? { source_type: sourceFilter, limit: 25 } : { limit: 25 };
      const { data } = await alertsApi.list(params);
      setLiveAlerts(data.items || []);
      setUnreadAlertsCount((data.items || []).filter((a) => !a.is_read).length);
    } catch {
      // Ignore transient network errors
    }
  }, [isAuthenticated, sourceFilter]);

  useEffect(() => {
    fetchAlertsSummary();
  }, [fetchAlertsSummary]);

  useEffect(() => {
    if (!isAuthenticated) {
      setWsStatus('DISCONNECTED');
      if (wsRef.current) wsRef.current.close();
      return;
    }

    let cancelled = false;

    const connect = () => {
      if (cancelled) return;
      setWsStatus('CONNECTING');
      const ws = new WebSocket(WS_URL);
      wsRef.current = ws;

      ws.onopen = () => {
        if (!cancelled) setWsStatus('CONNECTED');
      };

      ws.onmessage = (event) => {
        try {
          const msg = JSON.parse(event.data);
          if (msg.event === 'telemetry_update' && msg.data?.readings) {
            setLiveReadings((prev) => [...msg.data.readings, ...prev].slice(0, 80));
          } else if (msg.event === 'alert_created' && msg.data) {
            setLiveAlerts((prev) => [{ ...msg.data, is_read: false, is_resolved: false }, ...prev].slice(0, 30));
            setUnreadAlertsCount((c) => c + 1);
          }
        } catch {
          // Ignore malformed frame
        }
      };

      ws.onclose = () => {
        if (cancelled) return;
        setWsStatus('DISCONNECTED');
        reconnectTimerRef.current = setTimeout(connect, 4000);
      };

      ws.onerror = () => {
        ws.close();
      };
    };

    connect();

    return () => {
      cancelled = true;
      if (reconnectTimerRef.current) clearTimeout(reconnectTimerRef.current);
      if (wsRef.current) wsRef.current.close();
    };
  }, [isAuthenticated]);

  const simulateTick = async (options = {}) => {
    const payload = {
      source_type: options.source_type || (sourceFilter === 'ALL' ? 'WOKWI' : sourceFilter),
      device_id: options.device_id || null,
      anomaly_mode: Boolean(options.anomaly_mode),
    };
    const { data } = await telemetryApi.simulate(payload);
    await fetchAlertsSummary();
    return data;
  };

  return (
    <TelemetryContext.Provider
      value={{
        sourceFilter,
        setSourceFilter,
        wsStatus,
        liveReadings,
        liveAlerts,
        unreadAlertsCount,
        refreshAlerts: fetchAlertsSummary,
        simulateTick,
      }}
    >
      {children}
    </TelemetryContext.Provider>
  );
}

export function useTelemetry() {
  const ctx = useContext(TelemetryContext);
  if (!ctx) throw new Error('useTelemetry debe usarse dentro de TelemetryProvider');
  return ctx;
}
