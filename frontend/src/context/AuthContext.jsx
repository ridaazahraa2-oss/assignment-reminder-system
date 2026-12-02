import { createContext, useContext, useEffect, useMemo, useState } from "react";
import api from "../api/client";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem("ars_access");
    if (!token) {
      setLoading(false);
      return;
    }
    api
      .get("/auth/me/")
      .then((res) => setUser(res.data))
      .catch(() => {
        localStorage.removeItem("ars_access");
        localStorage.removeItem("ars_refresh");
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, []);

  const saveSession = (data) => {
    localStorage.setItem("ars_access", data.access);
    if (data.refresh) localStorage.setItem("ars_refresh", data.refresh);
    setUser(data.user);
  };

  const login = async (email, password) => {
    const res = await api.post("/auth/login/", { email, password });
    saveSession(res.data);
    return res.data.user;
  };

  const register = async (payload) => {
    const res = await api.post("/auth/register/", payload);
    saveSession(res.data);
    return res.data.user;
  };

  const logout = () => {
    localStorage.removeItem("ars_access");
    localStorage.removeItem("ars_refresh");
    setUser(null);
  };

  const refreshUser = async () => {
    const res = await api.get("/auth/me/");
    setUser(res.data);
    return res.data;
  };

  const value = useMemo(
    () => ({ user, loading, login, register, logout, refreshUser, setUser }),
    [user, loading]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
