import { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { authApi } from '../core/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem('oryza_user');
      return saved ? JSON.parse(saved) : null;
    } catch {
      return null;
    }
  });
  const [token, setToken] = useState(() => localStorage.getItem('oryza_access_token'));
  const [loading, setLoading] = useState(Boolean(localStorage.getItem('oryza_access_token')));

  const logout = useCallback(() => {
    localStorage.removeItem('oryza_access_token');
    localStorage.removeItem('oryza_refresh_token');
    localStorage.removeItem('oryza_user');
    setToken(null);
    setUser(null);
  }, []);

  const refreshProfile = useCallback(async () => {
    const activeToken = localStorage.getItem('oryza_access_token');
    if (!activeToken) {
      setLoading(false);
      return;
    }
    try {
      const { data } = await authApi.me();
      setUser(data);
      localStorage.setItem('oryza_user', JSON.stringify(data));
    } catch {
      logout();
    } finally {
      setLoading(false);
    }
  }, [logout]);

  useEffect(() => {
    refreshProfile();
    const handleUnauth = () => logout();
    window.addEventListener('oryza:unauthorized', handleUnauth);
    return () => window.removeEventListener('oryza:unauthorized', handleUnauth);
  }, [refreshProfile, logout]);

  const login = async (email, password) => {
    const { data } = await authApi.login({ email, password });
    localStorage.setItem('oryza_access_token', data.access_token);
    localStorage.setItem('oryza_refresh_token', data.refresh_token);
    localStorage.setItem('oryza_user', JSON.stringify(data.user));
    setToken(data.access_token);
    setUser(data.user);
    return data.user;
  };

  const role = user?.role?.name?.toUpperCase() || null;

  return (
    <AuthContext.Provider
      value={{
        user,
        role,
        token,
        loading,
        isAuthenticated: Boolean(token && user),
        isAdmin: role === 'ADMIN',
        isFarmer: role === 'FARMER',
        login,
        logout,
        refreshProfile,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth debe utilizarse dentro de AuthProvider');
  return ctx;
}
