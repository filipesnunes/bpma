import AsyncStorage from '@react-native-async-storage/async-storage';
import React, { createContext, useContext, useEffect, useMemo, useState } from 'react';

import { authApi } from '../api/endpoints';
import { setAuthToken } from '../api/client';
import { AuthTokens, UserMe } from '../types/api';

interface AuthContextValue {
  loading: boolean;
  user: UserMe | null;
  tokens: AuthTokens | null;
  signIn: (email: string, password: string) => Promise<void>;
  signOut: () => Promise<void>;
}

const STORAGE_KEY = 'bpma_auth';

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [loading, setLoading] = useState(true);
  const [user, setUser] = useState<UserMe | null>(null);
  const [tokens, setTokens] = useState<AuthTokens | null>(null);

  useEffect(() => {
    const bootstrap = async () => {
      try {
        const raw = await AsyncStorage.getItem(STORAGE_KEY);
        if (!raw) {
          return;
        }

        const parsed: AuthTokens = JSON.parse(raw);
        setTokens(parsed);
        setAuthToken(parsed.access_token);
        const me = await authApi.me();
        setUser(me);
      } catch {
        setAuthToken(null);
        await AsyncStorage.removeItem(STORAGE_KEY);
      } finally {
        setLoading(false);
      }
    };

    bootstrap();
  }, []);

  const signIn = async (email: string, password: string) => {
    const auth = await authApi.login(email, password);
    setTokens(auth);
    setAuthToken(auth.access_token);
    await AsyncStorage.setItem(STORAGE_KEY, JSON.stringify(auth));
    const me = await authApi.me();
    setUser(me);
  };

  const signOut = async () => {
    setUser(null);
    setTokens(null);
    setAuthToken(null);
    await AsyncStorage.removeItem(STORAGE_KEY);
  };

  const value = useMemo(
    () => ({
      loading,
      user,
      tokens,
      signIn,
      signOut,
    }),
    [loading, user, tokens],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

export const useAuth = (): AuthContextValue => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth deve ser usado dentro de AuthProvider');
  }
  return context;
};
