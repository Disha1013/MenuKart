"use client";

import { createContext, useContext, useEffect, useState, ReactNode } from "react";
import { api, auth as authStore, UserMe } from "@/lib/api";
import { useCart } from "@/context/CartContext";

interface AuthContextValue {
  user: UserMe | null;
  loading: boolean;
  refresh: () => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const { clear: clearCart } = useCart();
  const [user, setUser] = useState<UserMe | null>(null);
  const [loading, setLoading] = useState(true);

  const refresh = async () => {
    if (!authStore.token) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      setUser(await api.get<UserMe>("/api/v1/auth/me"));
    } catch {
      authStore.token = null;
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { refresh(); }, []);

  const logout = () => {
    authStore.token = null;
    setUser(null);
    clearCart();
  };

  return (
    <AuthContext.Provider value={{ user, loading, refresh, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
