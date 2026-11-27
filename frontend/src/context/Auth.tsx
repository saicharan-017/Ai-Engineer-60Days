import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { authApi, setUnauthorizedHandler } from "../lib/api";
import type { AuthPayload, AuthSummary, UserProfile } from "../types";

interface AuthContextValue {
  user: UserProfile | null;
  summary: AuthSummary | null;
  loading: boolean;
  isAdmin: boolean;
  login: (email: string, password: string) => Promise<AuthPayload>;
  register: (payload: { email: string; password: string; display_name: string }) => Promise<AuthPayload>;
  logout: () => Promise<void>;
  refresh: () => Promise<void>;
  updateProfile: (payload: Parameters<typeof authApi.updateProfile>[0]) => Promise<AuthPayload>;
  applySession: (payload: AuthPayload) => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [summary, setSummary] = useState<AuthSummary | null>(null);
  const [loading, setLoading] = useState(true);

  const applySession = useCallback((payload: AuthPayload) => {
    setUser(payload.user);
    setSummary(payload.summary);
  }, []);

  const refresh = useCallback(async () => {
    try {
      const payload = await authApi.me();
      applySession(payload);
    } catch {
      setUser(null);
      setSummary(null);
    }
  }, [applySession]);

  useEffect(() => {
    let active = true;
    setUnauthorizedHandler(() => {
      setUser(null);
      setSummary(null);
    });
    (async () => {
      try {
        const payload = await authApi.me();
        if (active) applySession(payload);
      } catch {
        if (active) {
          setUser(null);
          setSummary(null);
        }
      } finally {
        if (active) setLoading(false);
      }
    })();
    return () => {
      active = false;
      setUnauthorizedHandler(null);
    };
  }, [applySession]);

  const login = useCallback(
    async (email: string, password: string) => {
      const payload = await authApi.login(email, password);
      applySession(payload);
      return payload;
    },
    [applySession],
  );

  const register = useCallback(
    async (input: { email: string; password: string; display_name: string }) => {
      const payload = await authApi.register(input);
      applySession(payload);
      return payload;
    },
    [applySession],
  );

  const logout = useCallback(async () => {
    try {
      await authApi.logout();
    } finally {
      setUser(null);
      setSummary(null);
    }
  }, []);

  const updateProfile = useCallback(
    async (input: Parameters<typeof authApi.updateProfile>[0]) => {
      const payload = await authApi.updateProfile(input);
      applySession(payload);
      return payload;
    },
    [applySession],
  );

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      summary,
      loading,
      isAdmin: user?.role === "admin",
      login,
      register,
      logout,
      refresh,
      updateProfile,
      applySession,
    }),
    [user, summary, loading, login, register, logout, refresh, updateProfile, applySession],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used inside AuthProvider");
  return context;
}
