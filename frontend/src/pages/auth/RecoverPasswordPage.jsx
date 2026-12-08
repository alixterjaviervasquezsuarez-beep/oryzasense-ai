import { ArrowLeft, CheckCircle2, KeyRound, Mail } from 'lucide-react';
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { BrandLogo } from '../../components/ui/BrandLogo';
import { authApi } from '../../core/api';

export function RecoverPasswordPage() {
  const [step, setStep] = useState(1);
  const [email, setEmail] = useState('farmer@oryzasense.ai');
  const [recoveryCode, setRecoveryCode] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [infoMsg, setInfoMsg] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleRequestCode = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const { data } = await authApi.recoverPassword({ email });
      setInfoMsg(data.message);
      if (data.demo_recovery_code) setRecoveryCode(data.demo_recovery_code);
      setStep(2);
    } catch (err) {
      setError(err.friendlyMessage || 'Error al solicitar recuperación');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const { data } = await authApi.resetPassword({
        email,
        recovery_code: recoveryCode,
        new_password: newPassword,
      });
      setInfoMsg(data.message);
      setStep(3);
    } catch (err) {
      setError(err.friendlyMessage || 'Error al restablecer contraseña');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-canvas p-6">
      <div className="w-full max-w-md bg-white rounded-3xl border border-borderSoft shadow-sm p-8 space-y-5">
        <BrandLogo darkSidebar={false} />

        <div>
          <h1 className="text-xl font-bold text-slate-900">Recuperar contraseña</h1>
          <p className="text-sm text-slate-500 mt-1">
            Restablece el acceso a tu cuenta OryzaSense AI.
          </p>
        </div>

        {error && (
          <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-xs text-red-700 font-medium">
            {error}
          </div>
        )}
        {infoMsg && (
          <div className="p-3 rounded-xl bg-forest-50 border border-forest-100 text-xs text-forest-800 font-medium">
            {infoMsg}
          </div>
        )}

        {step === 1 && (
          <form onSubmit={handleRequestCode} className="space-y-4">
            <div className="relative">
              <Mail className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full pl-10 pr-4 py-2.5 text-sm rounded-xl border border-borderSoft"
                required
              />
            </div>
            <button
              type="submit"
              disabled={loading}
              className="w-full py-2.5 px-4 rounded-xl bg-forest-800 hover:bg-forest-900 text-white text-sm font-semibold"
            >
              {loading ? 'Enviando...' : 'Solicitar código'}
            </button>
          </form>
        )}

        {step === 2 && (
          <form onSubmit={handleReset} className="space-y-4">
            <div className="relative">
              <KeyRound className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={recoveryCode}
                onChange={(e) => setRecoveryCode(e.target.value)}
                placeholder="Código de recuperación"
                className="w-full pl-10 pr-4 py-2.5 text-sm rounded-xl border border-borderSoft"
                required
              />
            </div>
            <input
              type="password"
              minLength={6}
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              placeholder="Nueva contraseña (mínimo 6 caracteres)"
              className="w-full px-4 py-2.5 text-sm rounded-xl border border-borderSoft"
              required
            />
            <button
              type="submit"
              disabled={loading}
              className="w-full py-2.5 px-4 rounded-xl bg-forest-800 hover:bg-forest-900 text-white text-sm font-semibold"
            >
              {loading ? 'Actualizando...' : 'Actualizar contraseña'}
            </button>
          </form>
        )}

        {step === 3 && (
          <div className="text-center py-4 space-y-3">
            <CheckCircle2 className="w-12 h-12 text-emerald-600 mx-auto" />
            <p className="text-sm text-slate-700 font-medium">Contraseña actualizada correctamente.</p>
          </div>
        )}

        <Link to="/login" className="inline-flex items-center gap-2 text-xs font-semibold text-forest-700 hover:underline">
          <ArrowLeft className="w-3.5 h-3.5" /> Volver al inicio de sesión
        </Link>
      </div>
    </div>
  );
}

export default RecoverPasswordPage;
