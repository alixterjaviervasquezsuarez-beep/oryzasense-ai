import { ArrowRight, Cpu, Eye, EyeOff, Lock, Mail, Radio, ShieldCheck } from 'lucide-react';
import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { BrandLogo } from '../../components/ui/BrandLogo';
import { useAuth } from '../../contexts/AuthContext';

const DEMO_ACCOUNTS = [
  { roleLabel: 'Administrador', email: 'admin@oryzasense.ai', pass: 'Admin123!' },
  { roleLabel: 'Agricultor', email: 'farmer@oryzasense.ai', pass: 'Farmer123!' },
];

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();

  const [email, setEmail] = useState('admin@oryzasense.ai');
  const [password, setPassword] = useState('Admin123!');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      const user = await login(email, password);
      const role = user?.role?.name?.toUpperCase();
      navigate(role === 'ADMIN' ? '/admin/dashboard' : '/farmer/dashboard', { replace: true });
    } catch (err) {
      setError(
        err.friendlyMessage ||
        'No se pudo iniciar sesión. Verifica tus credenciales o que el backend esté activo.'
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen grid lg:grid-cols-12 bg-canvas">
      <div className="hidden lg:flex lg:col-span-5 bg-forest-900 text-white p-10 flex-col justify-between relative overflow-hidden">
        <div className="relative z-10">
          <BrandLogo darkSidebar />
          <div className="mt-14">
            <span className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/10 text-emerald-200 text-xs font-medium mb-4">
              <Radio className="w-3.5 h-3.5 text-emerald-400" /> Plataforma IoT · Edge AI · UAV
            </span>
            <h1 className="text-3xl font-bold leading-tight">
              Monitoreo fitosanitario inteligente para cultivos de arroz
            </h1>
            <p className="text-emerald-100/80 text-sm mt-4 leading-relaxed">
              Detección temprana de patologías foliares mediante visión por computadora,
              telemetría en tiempo real con Wokwi y despliegue embebido en Raspberry Pi.
            </p>
          </div>
        </div>

        <div className="relative z-10 space-y-3">
          <div className="p-4 rounded-2xl bg-forest-950/70 border border-white/10 flex items-start gap-3">
            <Cpu className="w-5 h-5 text-emerald-400 shrink-0 mt-0.5" />
            <div>
              <div className="text-xs font-semibold text-white">Arquitectura Híbrida Edge-to-Backend</div>
              <div className="text-[11px] text-emerald-200/75 mt-0.5">
                Compatible con simulación ESP32/Wokwi y prototipos Raspberry Pi vía Mosquitto MQTT.
              </div>
            </div>
          </div>
          <div className="p-4 rounded-2xl bg-forest-950/70 border border-white/10 flex items-start gap-3">
            <ShieldCheck className="w-5 h-5 text-emerald-400 shrink-0 mt-0.5" />
            <div>
              <div className="text-xs font-semibold text-white">Control de Acceso por Roles</div>
              <div className="text-[11px] text-emerald-200/75 mt-0.5">
                Aislamiento estricto de parcelas, dispositivos y diagnósticos por cada agricultor.
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="lg:col-span-7 flex items-center justify-center p-6 sm:p-12">
        <div className="w-full max-w-md bg-white rounded-3xl border border-borderSoft shadow-sm p-8">
          <div className="lg:hidden mb-6">
            <BrandLogo darkSidebar={false} />
          </div>

          <h2 className="text-2xl font-bold text-slate-900">Iniciar sesión</h2>
          <p className="text-sm text-slate-500 mt-1">
            Ingresa tus credenciales para acceder al centro de monitoreo.
          </p>

          <div className="mt-5 p-3 rounded-2xl bg-forest-50 border border-forest-100">
            <div className="text-[11px] font-semibold text-forest-800 uppercase tracking-wider mb-2">
              Acceso rápido de demostración
            </div>
            <div className="grid grid-cols-2 gap-2">
              {DEMO_ACCOUNTS.map((demo) => (
                <button
                  key={demo.email}
                  type="button"
                  onClick={() => {
                    setEmail(demo.email);
                    setPassword(demo.pass);
                    setError('');
                  }}
                  className={`text-left p-2 rounded-xl border text-xs transition ${email === demo.email
                    ? 'bg-forest-900 text-white border-forest-900'
                    : 'bg-white text-slate-700 border-borderSoft hover:border-forest-600'
                    }`}
                >
                  <div className="font-semibold">{demo.roleLabel}</div>
                  <div className="text-[10px] opacity-80 truncate">{demo.email}</div>
                </button>
              ))}
            </div>
          </div>

          {error && (
            <div className="mt-4 p-3 rounded-xl bg-red-50 border border-red-200 text-xs text-red-700 font-medium">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-5 space-y-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                Correo electrónico
              </label>
              <div className="relative">
                <Mail className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full pl-10 pr-4 py-2.5 text-sm rounded-xl border border-borderSoft focus:outline-none focus:ring-2 focus:ring-forest-600/30"
                  required
                />
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label className="text-xs font-semibold text-slate-700">Contraseña</label>
                <Link to="/recover-password" className="text-xs font-medium text-forest-700 hover:underline">
                  ¿Olvidaste tu contraseña?
                </Link>
              </div>
              <div className="relative">
                <Lock className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full pl-10 pr-10 py-2.5 text-sm rounded-xl border border-borderSoft focus:outline-none focus:ring-2 focus:ring-forest-600/30"
                  required
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
            </div>

            <button
              type="submit"
              disabled={submitting}
              className="w-full py-2.5 px-4 rounded-xl bg-forest-800 hover:bg-forest-900 disabled:opacity-60 text-white text-sm font-semibold flex items-center justify-center gap-2 transition shadow-sm"
            >
              {submitting ? 'Verificando credenciales...' : 'Ingresar a la plataforma'}
              <ArrowRight className="w-4 h-4" />
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}

export default LoginPage;

