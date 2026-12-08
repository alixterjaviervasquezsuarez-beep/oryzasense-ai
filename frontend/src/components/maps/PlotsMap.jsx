import L from 'leaflet';
import { useEffect, useState } from 'react';
import { MapContainer, Marker, Polygon, Popup, TileLayer, useMap } from 'react-leaflet';
import StatusBadge from '../ui/StatusBadge';

const STATUS_PIN_COLORS = {
  OPTIMAL: '#196749',
  WARNING: '#d99b26',
  CRITICAL: '#dc2626',
};

function createNumberedPin(number, status) {
  const bg = STATUS_PIN_COLORS[status] || '#196749';
  return L.divIcon({
    className: 'oryza-pin-wrapper',
    html: `<div class="oryza-pin" style="background-color:${bg};"><span>${number}</span></div>`,
    iconSize: [34, 34],
    iconAnchor: [17, 34],
    popupAnchor: [0, -34],
  });
}

function FitMapBounds({ pins }) {
  const map = useMap();
  useEffect(() => {
    if (!pins || pins.length === 0) return;
    if (pins.length === 1) {
      map.setView([pins[0].latitude, pins[0].longitude], 14);
      return;
    }
    const bounds = L.latLngBounds(pins.map((p) => [p.latitude, p.longitude]));
    map.fitBounds(bounds, { padding: [36, 36], maxZoom: 14 });
  }, [map, pins]);
  return null;
}

export default function PlotsMap({ pins = [], height = 'h-[360px]', onSelectPlot }) {
  const [tileMode, setTileMode] = useState('streets');
  const defaultCenter = [-6.7, -79.8];

  return (
    <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-card">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
        <div>
          <h3 className="text-base font-bold text-slate-900">Mapa Geoespacial de Parcelas</h3>
          <p className="text-xs text-slate-500">
            Pines numerados por parcela según estado fitosanitario y telemetría IoT
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => setTileMode('streets')}
            className={`px-3 py-1 rounded-lg text-xs font-semibold transition-colors ${
              tileMode === 'streets'
                ? 'bg-forest-700 text-white'
                : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
            }`}
          >
            Mapa Vial
          </button>
          <button
            type="button"
            onClick={() => setTileMode('satellite')}
            className={`px-3 py-1 rounded-lg text-xs font-semibold transition-colors ${
              tileMode === 'satellite'
                ? 'bg-forest-700 text-white'
                : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
            }`}
          >
            Satélite
          </button>
        </div>
      </div>

      <div className={`${height} w-full rounded-xl overflow-hidden border border-slate-200 relative`}>
        <MapContainer
          center={pins.length ? [pins[0].latitude, pins[0].longitude] : defaultCenter}
          zoom={8}
          className="h-full w-full"
          scrollWheelZoom={true}
        >
          {tileMode === 'streets' ? (
            <TileLayer
              attribution="&copy; OpenStreetMap"
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
          ) : (
            <TileLayer
              attribution="Tiles &copy; Esri"
              url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
            />
          )}

          <FitMapBounds pins={pins} />

          {pins.map((pin) => {
            const polyCoords = pin.polygon_geojson?.coordinates?.[0]?.map(([lng, lat]) => [lat, lng]);
            const color = STATUS_PIN_COLORS[pin.status] || '#196749';
            return (
              <div key={pin.id}>
                {polyCoords && (
                  <Polygon
                    positions={polyCoords}
                    pathOptions={{ color, fillColor: color, fillOpacity: 0.22, weight: 2 }}
                  />
                )}
                <Marker
                  position={[pin.latitude, pin.longitude]}
                  icon={createNumberedPin(pin.pin_number, pin.status)}
                  eventHandlers={{
                    click: () => {
                      if (onSelectPlot) onSelectPlot(pin);
                    },
                  }}
                >
                  <Popup>
                    <div className="min-w-[210px] space-y-2 py-1">
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-bold text-forest-950 text-sm">
                          #{pin.pin_number} · {pin.code}
                        </span>
                        <StatusBadge value={pin.status} />
                      </div>
                      <p className="text-xs font-semibold text-slate-800">{pin.name}</p>
                      <div className="text-xs text-slate-600 space-y-0.5">
                        <p>Agricultor: <span className="font-medium text-slate-800">{pin.farmer_name}</span></p>
                        <p>Área: <span className="font-medium text-slate-800">{pin.area_hectares} ha</span></p>
                        {pin.variety && (
                          <p>Variedad: <span className="font-medium text-slate-800">{pin.variety}</span></p>
                        )}
                        <p>Nodos en línea: <span className="font-medium text-forest-700">{pin.online_devices}</span> · Alertas: <span className="font-medium text-red-600">{pin.active_alerts}</span></p>
                      </div>
                    </div>
                  </Popup>
                </Marker>
              </div>
            );
          })}
        </MapContainer>
      </div>

      <div className="mt-3 flex flex-wrap items-center gap-4 text-xs text-slate-500">
        <span className="inline-flex items-center gap-1.5">
          <span className="w-2.5 h-2.5 rounded-full bg-forest-600" /> Estado Óptimo
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="w-2.5 h-2.5 rounded-full bg-paddy-gold" /> Advertencia / Alerta
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="w-2.5 h-2.5 rounded-full bg-red-600" /> Riesgo Crítico
        </span>
      </div>
    </div>
  );
}
