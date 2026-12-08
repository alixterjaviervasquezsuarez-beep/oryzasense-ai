import { Navigate, Route, Routes } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { AdminLayout } from '../layouts/AdminLayout';
import { FarmerLayout } from '../layouts/FarmerLayout';
import CatalogPage from '../pages/admin/CatalogPage';
import DashboardAdmin from '../pages/admin/DashboardAdmin';
import DevicesPage from '../pages/admin/DevicesPage';
import FarmersPage from '../pages/admin/FarmersPage';
import PlotsPage from '../pages/admin/PlotsPage';
import { LoginPage } from '../pages/auth/LoginPage';
import { RecoverPasswordPage } from '../pages/auth/RecoverPasswordPage';
import DashboardFarmer from '../pages/farmer/DashboardFarmer';
import MyCropsPage from '../pages/farmer/MyCropsPage';
import MyDevicesPage from '../pages/farmer/MyDevicesPage';
import MyPlotsPage from '../pages/farmer/MyPlotsPage';
import AlertsPage from '../pages/shared/AlertsPage';
import ReportsPage from '../pages/shared/ReportsPage';
import SensorsMonitorPage from '../pages/shared/SensorsMonitorPage';
import SmartDiagnosisPage from '../pages/shared/SmartDiagnosisPage';
import { ProtectedRoute } from './ProtectedRoute';

function RootRedirect() {
  const { isAuthenticated, role, loading } = useAuth();
  if (loading) return null;
  if (!isAuthenticated) return <Navigate to="/login" replace />;
  return <Navigate to={role === 'ADMIN' ? '/admin/dashboard' : '/farmer/dashboard'} replace />;
}

export function AppRouter() {
  return (
    <Routes>
      <Route path="/" element={<RootRedirect />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/recover-password" element={<RecoverPasswordPage />} />

      {/* Rutas protegidas: ADMIN */}
      <Route element={<ProtectedRoute allowedRoles={['ADMIN']} />}>
        <Route path="/admin" element={<AdminLayout />}>
          <Route index element={<Navigate to="/admin/dashboard" replace />} />
          <Route path="dashboard" element={<DashboardAdmin />} />
          <Route path="farmers" element={<FarmersPage />} />
          <Route path="plots" element={<PlotsPage />} />
          <Route path="devices" element={<DevicesPage />} />
          <Route path="catalog" element={<CatalogPage />} />
          <Route path="sensors" element={<SensorsMonitorPage />} />
          <Route path="diagnosis" element={<SmartDiagnosisPage />} />
          <Route path="alerts" element={<AlertsPage />} />
          <Route path="reports" element={<ReportsPage />} />
        </Route>
      </Route>

      {/* Rutas protegidas: FARMER */}
      <Route element={<ProtectedRoute allowedRoles={['FARMER']} />}>
        <Route path="/farmer" element={<FarmerLayout />}>
          <Route index element={<Navigate to="/farmer/dashboard" replace />} />
          <Route path="dashboard" element={<DashboardFarmer />} />
          <Route path="plots" element={<MyPlotsPage />} />
          <Route path="crops" element={<MyCropsPage />} />
          <Route path="devices" element={<MyDevicesPage />} />
          <Route path="sensors" element={<SensorsMonitorPage />} />
          <Route path="diagnosis" element={<SmartDiagnosisPage />} />
          <Route path="alerts" element={<AlertsPage />} />
          <Route path="reports" element={<ReportsPage />} />
        </Route>
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export default AppRouter;

