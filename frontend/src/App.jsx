import { BrowserRouter } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import { TelemetryProvider } from './contexts/TelemetryContext';
import AppRouter from './routes/AppRouter';

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <TelemetryProvider>
          <AppRouter />
        </TelemetryProvider>
      </AuthProvider>
    </BrowserRouter>
  );
}
