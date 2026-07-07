import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { loginUser, fetchCurrentUser } from '@/features/auth/authApi';
import { saveTokens, clearTokens, getAccessToken } from '@/lib/authStorage';
import type { MeResponse } from '@/features/auth/types';

import { decodeJwtPayload } from '@/lib/jwtUtils';

// Session lifecycle states match data-model.md
type SessionStatus =
  | 'anonymous'
  | 'authenticating'
  | 'authenticated'
  | 'refreshing'
  | 'expired';

interface AuthContextValue {
  user: MeResponse | null;
  sessionStatus: SessionStatus;
  login: (college_id: string, password: string) => Promise<MeResponse>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside <AuthProvider>');
  return ctx;
}

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<MeResponse | null>(null);
  const [sessionStatus, setSessionStatus] = useState<SessionStatus>('anonymous');

  const fetchAndMergeUser = useCallback(async () => {
    const token = getAccessToken();
    if (!token) throw new Error('No access token');
    const payload = decodeJwtPayload(token);
    const me = await fetchCurrentUser();
    return {
      ...me,
      role: payload?.role || me.role,
    } as MeResponse;
  }, []);

  // On mount: rehydrate session if an access token is already in storage
  useEffect(() => {
    const token = getAccessToken();
    if (!token) {
      setSessionStatus('anonymous');
      return;
    }
    setSessionStatus('authenticating');
    fetchAndMergeUser()
      .then((me) => {
        setUser(me);
        setSessionStatus('authenticated');
      })
      .catch(() => {
        clearTokens();
        setSessionStatus('expired');
      });
  }, [fetchAndMergeUser]);

  const login = useCallback(async (college_id: string, password: string) => {
    setSessionStatus('authenticating');
    try {
      const { access, refresh } = await loginUser({ college_id, password });
      saveTokens(access, refresh);
      const me = await fetchAndMergeUser();
      setUser(me);
      setSessionStatus('authenticated');
      return me;
    } catch (err) {
      setSessionStatus('anonymous');
      throw err; // re-throw so LoginPage can show the backend error
    }
  }, [fetchAndMergeUser]);

  const logout = useCallback(() => {
    clearTokens();
    setUser(null);
    setSessionStatus('anonymous');
  }, []);

  const contextValue = React.useMemo(
    () => ({ user, sessionStatus, login, logout }),
    [user, sessionStatus, login, logout]
  );

  return (
    <AuthContext.Provider value={contextValue}>
      {children}
    </AuthContext.Provider>
  );
};
