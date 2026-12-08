import {
  Activity,
  Bell,
  Cpu,
  FileSpreadsheet,
  LayoutDashboard,
  LogOut,
  MapPin,
  Menu,
  Radio,
  ScanSearch,
  Sprout,
  X,
} from 'lucide-react';
import { useState } from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { BrandLogo } from '../components/ui/BrandLogo';
import { useAuth } from '../contexts/AuthContext';
import { useTelemetry } from '../contexts/TelemetryContext';

const FARMER_NAV = [
  { to: '/farmer/dashboard', label: 'Mi Resumen', icon: LayoutDashboard },
  { to: '/farmer/plots', label: 'Mis Parcelas', icon: MapPin },
  { to: '/farmer/crops', label: 'Mis Cultivos', icon: Sprout },
  { to: '/farmer/devices', label: 'Mis Dispositivos', icon: Cpu },
  { to: '/farmer/sensors', label: 'Monitor Sensores', icon: Activity },
  { to: '/farmer/diagnosis', label: 'Diagnóstico IA', icon: ScanSearch },
  { to: '/farmer/alerts', label: 'Alertas', icon: Bell },
  { to: '/farmer/reports', label: 'Mis Reportes', icon: FileSpreadsheet },
];

export function FarmerLayout() {
  const { user, logout } = useAuth();
  const { sourceFilter, setSourceFilter, wsStatus, unreadAlertsCount } = useTelemetry();
  const [mobileOpen, setMobileOpen] = useState(false);
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const sidebarContent = (
    <div className="flex flex-col h-full bg-forest-900 text-slate-100 border-r border-forest-800">
      <div className="px-5 py-5 border-b border-forest-800 flex items-center justify-between">
        <BrandLogo darkSidebar />
        <button
          type="button"
          onClick={() => setMobileOpen(false)}
          className="lg:hidden p-1 rounded-lg text-forest-200 hover:bg-forest-800"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
        {FARMER_NAV.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              onClick={() => setMobileOpen(false)}
              className={({ isActive }) =>
                `flex items-center justify-between px-3.5 py-2.5 rounded-xl text-sm font-medium transition-all ${
                  isActive
                    ? 'bg-white text-forest-950 font-semibold shadow-sm'
                    : 'text-emerald-100/85 hover:bg-white/10 hover:text-white'
                }`
              }
            >
              <span className="flex items-center gap-3">
                <Icon className="w-4 h-4 shrink-0" />
                {item.label}
              </span>
              {item.to === '/farmer/alerts' && unreadAlertsCount > 0 && (
                <span className="px-2 py-0.5 text-[11px] font-bold rounded-full bg-amber-500 text-forest-950">
                  {unreadAlertsCount}
                </span>
              )}
            </NavLink>
          );
        })}
      </nav>

      <div className="p-4 border-t border-forest-800 bg-forest-950/40">
        <div className="flex items-center gap-3 mb-3">
          <div className="w-9 h-9 rounded-full bg-moss-500 text-white font-bold text-sm flex items-center justify-center shrink-0">
            {user?.full_name?.charAt(0) || 'F'}
          </div>
          <div className="min-w-0">
            <p className="text-sm font-semibold text-white truncate">{user?.full_name}</p>
            <p className="text-xs text-forest-200 truncate">
              {user?.farmer_profile?.farm_name || 'Productor'}
            </p>
          </div>
        </div>
        <button
          type="button"
          onClick={handleLogout}
          className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-xl bg-forest-800 hover:bg-red-950/70 text-forest-100 hover:text-red-200 text-xs font-semibold transition-colors"
        >
          <LogOut className="w-4 h-4" /> Cerrar Sesión
        </button>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen flex bg-canvas">
      <aside className="hidden lg:block w-[260px] shrink-0">{sidebarContent}</aside>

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
            <div className="flex items-center gap-3">
              <button
                type="button"
                onClick={() => setMobileOpen(!mobileOpen)}
                className="lg:hidden p-2 rounded-xl border border-borderSoft text-slate-700"
              >
                <Menu className="w-5 h-5" />
              </button>
              <div>
                <h1 className="text-sm sm:text-base font-bold text-forest-950">
                  {user?.farmer_profile?.farm_name || 'Mi Campo Arrocero'}
                </h1>
                <p className="text-xs text-slate-500 hidden sm:block">
                  Monitoreo en tiempo real de tus parcelas y cultivos
                </p>
              </div>
            </div>

            <div className="flex items-center gap-2.5 flex-wrap">
              <select
                value={sourceFilter}
                onChange={(e) => setSourceFilter(e.target.value)}
                className="px-3 py-1.5 rounded-full border border-borderSoft bg-canvas text-xs font-semibold text-slate-700"
              >
                <option value="ALL">Todas las fuentes IoT</option>
                <option value="WOKWI">Wokwi ESP32</option>
                <option value="RASPBERRY_PI">Raspberry Pi</option>
              </select>

              <div
                className={`inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-full text-xs font-semibold border ${
                  wsStatus === 'CONNECTED'
                    ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                    : 'bg-amber-50 text-amber-700 border-amber-200'
                }`}
              >
                <Radio className="w-3.5 h-3.5 animate-pulse" />
                {wsStatus === 'CONNECTED' ? 'En Vivo' : 'Reconectando'}
              </div>

              <button
                type="button"
                onClick={() => navigate('/farmer/alerts')}
                className="relative p-2 rounded-full border border-borderSoft hover:bg-forest-50 text-slate-700 transition-colors"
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

        <main className="flex-1 p-4 sm:p-6 max-w-[1500px] w-full mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

export default FarmerLayout;
