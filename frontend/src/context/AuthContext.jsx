import { createContext, useCallback, useEffect, useRef, useState } from "react";
import { authService } from "../services/authService";

export const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [sessionMessage, setSessionMessage] = useState("");
  const mountedRef = useRef(true);

  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
    };
  }, []);

  const refreshUser = useCallback(async () => {
    setLoading(true);
    try {
      const data = await authService.getCurrentUser();
      if (!mountedRef.current) return;
      setUser(data.user || null);
      setSessionMessage("");
    } catch {
      if (!mountedRef.current) return;
      setUser(null);
    } finally {
      if (mountedRef.current) {
        setLoading(false);
      }
    }
  }, []);

  useEffect(() => {
    refreshUser();
  }, [refreshUser]);

  useEffect(() => {
    const handleExpired = (event) => {
      if (!mountedRef.current) return;
      setUser(null);
      setSessionMessage(
        event?.detail?.message || "Your session has expired. Please sign in again."
      );
    };
    window.addEventListener("auth:expired", handleExpired);
    return () => window.removeEventListener("auth:expired", handleExpired);
  }, []);

  const login = useCallback(async (credentials) => {
    const data = await authService.login(credentials);
    if (mountedRef.current) {
      setUser(data.user);
      setSessionMessage("");
    }
    return data;
  }, []);

  const register = useCallback(async (payload) => {
    const data = await authService.register(payload);
    if (mountedRef.current) {
      setUser(data.user);
      setSessionMessage("");
    }
    return data;
  }, []);

  const logout = useCallback(async () => {
    try {
      await authService.logout();
    } catch {
      // Clear client state even if backend session already expired
    } finally {
      if (mountedRef.current) {
        setUser(null);
      }
    }
  }, []);

  const clearSessionMessage = useCallback(() => setSessionMessage(""), []);

  return (
    <AuthContext.Provider
      value={{
        user,
        setUser,
        isAuthenticated: Boolean(user),
        loading,
        sessionMessage,
        clearSessionMessage,
        login,
        register,
        logout,
        refreshUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}
