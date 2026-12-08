import {
  Activity,
  Bell,
  BookOpen,
  Cpu,
  FileSpreadsheet,
  LayoutDashboard,
  LogOut,
  MapPin,
  Menu,
  Radio,
  ScanSearch,
  Search,
  Users,
  Wifi,
  X,
} from 'lucide-react';
import { useState } from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { BrandLogo } from '../components/ui/BrandLogo';
import { useAuth } from '../contexts/AuthContext';
import { useTelemetry } from '../contexts/TelemetryContext';

const ADMIN_NAV = [
  { to: '/admin/dashboard', label: 'Panel General', icon: LayoutDashboard },
  { to: '/admin/farmers', label: 'Agricultores', icon: Users },
  { to: '/admin/plots', label: 'Parcelas y Mapa', icon: MapPin },
  { to: '/admin/devices', label: 'Dispositivos IoT', icon: Cpu },
  { to: '/admin/sensors', label: 'Monitor Sensores', icon: Activity },
  { to: '/admin/diagnosis', label: 'Diagnóstico IA', icon: ScanSearch },
  { to: '/admin/catalog', label: 'Catálogo Fitosanitario', icon: BookOpen },
  { to: '/admin/alerts', label: 'Alertas', icon: Bell },
  { to: '/admin/reports', label: 'Reportes PDF / XLSX', icon: FileSpreadsheet },
];

export function AdminLayout() {
  const { user, logout } = useAuth();
  const { sourceFilter, setSourceFilter, wsStatus, unreadAlertsCount } = useTelemetry();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const handleSearch = (e) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;
    navigate('/admin/plots');
  };

  const sidebarContent = (
    <div className="flex flex-col h-full bg-forest-950 text-slate-200 border-r border-forest-900">
      <div className="px-5 py-5 border-b border-forest-900/80 flex items-center justify-between">
        <BrandLogo darkSidebar />
        <button
          type="button"
          onClick={() => setMobileOpen(false)}
          className="lg:hidden p-1 rounded-lg text-forest-200 hover:bg-forest-900"
          aria-label="Cerrar menú"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
        {ADMIN_NAV.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              onClick={() => setMobileOpen(false)}
              className={({ isActive }) =>
                `flex items-center justify-between px-3.5 py-2.5 rounded-xl text-sm font-medium transition-all ${isActive
                  ? 'bg-white text-forest-950 font-semibold shadow-sm'
                  : 'text-emerald-100/85 hover:bg-white/10 hover:text-white'
                }`
              }
            >
              <span className="flex items-center gap-3">
                <Icon className="w-4 h-4 shrink-0" />
                {item.label}
              </span>
              {item.to === '/admin/alerts' && unreadAlertsCount > 0 && (
                <span className="px-2 py-0.5 text-[11px] font-bold rounded-full bg-red-500 text-white">
                  {unreadAlertsCount}
                </span>
              )}
            </NavLink>
          );
        })}
      </nav>

      <div className="px-4 pb-3">
        <div className="rounded-2xl bg-forest-900/80 border border-white/10 p-3.5">
          <div className="flex items-center justify-between mb-1">
            <span className="text-xs font-semibold text-white flex items-center gap-1.5">
              <Wifi className="w-3.5 h-3.5 text-emerald-400" /> Puente IoT · MQTT
            </span>
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
          </div>
          <p className="text-[11px] text-emerald-200/80 leading-relaxed">
            Wokwi ESP32 y Raspberry Pi listos para telemetría en vivo.
          </p>
        </div>
      </div>

      <div className="p-4 border-t border-forest-900/80 bg-forest-900/30">
        <div className="flex items-center gap-3 mb-3">
          <div className="w-9 h-9 rounded-full bg-forest-600 text-white font-bold text-sm flex items-center justify-center shrink-0">
            {user?.full_name?.charAt(0) || 'A'}
          </div>
          <div className="min-w-0">
            <p className="text-sm font-semibold text-white truncate">{user?.full_name}</p>
            <p className="text-xs text-forest-300 truncate">{user?.email}</p>
          </div>
        </div>
        <button
          type="button"
          onClick={handleLogout}
          className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-xl bg-forest-900 hover:bg-red-950/70 text-slate-200 hover:text-red-200 text-xs font-semibold transition-colors"
        >
          <LogOut className="w-4 h-4" /> Cerrar Sesión
        </button>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen flex bg-canvas">
      <aside className="hidden lg:block w-[268px] shrink-0">{sidebarContent}</aside>

      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="w-72 h-full">{sidebarContent}</div>
          <button
            type="button"
            aria-label="Cerrar menú"
            onClick={() => setMobileOpen(false)}
            className="flex-1 bg-black/50"
          />
        </div>
      )}

      <div className="flex-1 flex flex-col min-w-0">
        <header className="sticky top-0 z-30 bg-white/95 backdrop-blur border-b border-borderSoft px-4 sm:px-6 py-3">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-3 flex-1 max-w-md">
              <button
                type="button"
                onClick={() => setMobileOpen(!mobileOpen)}
                className="lg:hidden p-2 rounded-xl border border-borderSoft text-slate-700"
              >
                <Menu className="w-5 h-5" />
              </button>
              <form onSubmit={handleSearch} className="relative flex-1 hidden sm:block">
                <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Buscar parcela, agricultor o dispositivo..."
                  className="w-full pl-10 pr-4 py-1.5 text-sm bg-canvas border border-borderSoft rounded-full focus:outline-none focus:ring-2 focus:ring-forest-600/30"
                />
              </form>
            </div>

            <div className="flex items-center gap-2.5 flex-wrap">
              <div className="flex items-center gap-1 bg-canvas p-1 rounded-full border border-borderSoft">
                {[
                  { key: 'ALL', label: 'Todos' },
                  { key: 'WOKWI', label: 'Wokwi' },
                  { key: 'RASPBERRY_PI', label: 'Raspberry Pi' },
                ].map((opt) => (
                  <button
                    key={opt.key}
                    type="button"
                    onClick={() => setSourceFilter(opt.key)}
                    className={`px-3 py-1 rounded-full text-xs font-semibold transition-all ${sourceFilter === opt.key
                      ? 'bg-forest-900 text-white shadow-sm'
                      : 'text-slate-600 hover:text-slate-900'
                      }`}
                  >
                    {opt.label}
                  </button>
                ))}
              </div>

              <div
                className={`inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-full text-xs font-semibold border ${wsStatus === 'CONNECTED'
                  ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                  : 'bg-amber-50 text-amber-700 border-amber-200'
                  }`}
              >
                <Radio className="w-3.5 h-3.5 animate-pulse" />
                {wsStatus === 'CONNECTED' ? 'En Vivo' : 'Reconectando'}
              </div>

              <button
                type="button"
                onClick={() => navigate('/admin/alerts')}
                className="relative p-2 rounded-full border border-borderSoft bg-white hover:bg-forest-50 text-slate-700 transition-colors"
                aria-label="Alertas"
              >
                <Bell className="w-4 h-4" />
                {unreadAlertsCount > 0 && (
                  <span className="absolute -top-1 -right-1 w-4 h-4 rounded-full bg-red-600 text-white text-[10px] font-bold flex items-center justify-center">
                    {unreadAlertsCount}
                  </span>
                )}
              </button>
            </div>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 max-w-[1600px] w-full mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

export default AdminLayout;


