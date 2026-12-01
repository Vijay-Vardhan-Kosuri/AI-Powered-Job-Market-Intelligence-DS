import React, { createContext, useContext, useEffect, useState } from "react";
import api from "../services/api";

const AuthContext = createContext(null);

export const ROLE_HOME_ROUTES = {
  super_admin: "/dashboard/super-admin",
  platform_admin: "/dashboard/platform-admin",
  institution_admin: "/dashboard/institution",
  career_counselor: "/dashboard/counselor",
  recruiter: "/dashboard/recruiter",
  market_analyst: "/dashboard/analyst",
  candidate: "/dashboard/candidate",
};

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const fetchMe = async () => {
    const token = localStorage.getItem("cs_access_token");
    if (!token) {
      setLoading(false);
      return;
    }
    try {
      const res = await api.get("/auth/me/");
      setUser(res.data);
    } catch {
      localStorage.removeItem("cs_access_token");
      localStorage.removeItem("cs_refresh_token");
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMe();
  }, []);

  const login = async (email, password) => {
    const res = await api.post("/auth/login/", { email, password });
    localStorage.setItem("cs_access_token", res.data.access);
    localStorage.setItem("cs_refresh_token", res.data.refresh);
    setUser(res.data.user);
    return res.data.user;
  };

  const register = async (payload) => {
    const res = await api.post("/auth/register/", payload);
    localStorage.setItem("cs_access_token", res.data.access);
    localStorage.setItem("cs_refresh_token", res.data.refresh);
    setUser(res.data.user);
    return res.data.user;
  };

  const logout = async () => {
    const refresh = localStorage.getItem("cs_refresh_token");
    try {
      await api.post("/auth/logout/", { refresh });
    } catch {
      // Clear local tokens even if server call fails
    }
    localStorage.removeItem("cs_access_token");
    localStorage.removeItem("cs_refresh_token");
    setUser(null);
  };

  const hasRole = (roles) => {
    if (!user) return false;
    if (user.is_super_admin || user.primary_role_code === "super_admin") return true;
    const list = Array.isArray(roles) ? roles : [roles];
    return list.includes(user.primary_role_code);
  };

  const getDashboardPath = () => {
    if (!user) return "/login";
    return ROLE_HOME_ROUTES[user.primary_role_code] || "/dashboard/candidate";
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        login,
        register,
        logout,
        refreshUser: fetchMe,
        hasRole,
        getDashboardPath,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
