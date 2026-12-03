"use client";

import { useQueryClient } from "@tanstack/react-query";
import { createContext, useCallback, useContext, useEffect, useState } from "react";

import { api } from "./api";
import { clearTokens, getAccess, setTokens } from "./tokens";
import type { Me, Tokens } from "./types";

interface AuthContextValue {
  user: Me | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  entrarConInvitacion: (token: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

// Espejo de AUTH_HABILITADA del backend. En "false" no se pide login: se llama a /api/auth/me
// sin token y el backend resuelve el usuario por defecto. Reactivar = quitar la variable.
export const AUTH_HABILITADA = process.env.NEXT_PUBLIC_AUTH_HABILITADA !== "false";

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const qc = useQueryClient();
  const [user, setUser] = useState<Me | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let vivo = true;
    (async () => {
      if (AUTH_HABILITADA && !getAccess()) {
        // Sin sesión propia todavía puede haber sesión del portal (cookie `crc_sso`): se
        // prueba /me a secas, sin el manejo de 401 de `api` (que redirige a /login).
        try {
          const res = await fetch("/api/auth/me");
          if (res.ok && vivo) setUser((await res.json()) as Me);
        } catch {
          // sin red o sin sesión: queda deslogueado y el layout manda a /login
        } finally {
          if (vivo) setLoading(false);
        }
        return;
      }
      try {
        const me = await api<Me>("/api/auth/me");
        if (vivo) setUser(me);
      } catch {
        clearTokens();
      } finally {
        if (vivo) setLoading(false);
      }
    })();
    return () => {
      vivo = false;
    };
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    const t = await api<Tokens>("/api/auth/login", {
      method: "POST",
      body: { email, password },
      auth: false,
    });
    setTokens(t.access_token, t.refresh_token);
    // Descartar cualquier dato cacheado de una sesión anterior antes de cargar al nuevo
    // usuario (si no, un usuario vería datos del usuario previo — fuga de aislamiento).
    qc.clear();
    setUser(await api<Me>("/api/auth/me"));
  }, [qc]);

  const entrarConInvitacion = useCallback(async (token: string, password: string) => {
    const t = await api<Tokens>("/api/auth/aceptar-invitacion", {
      method: "POST",
      body: { token, password },
      auth: false,
    });
    setTokens(t.access_token, t.refresh_token);
    qc.clear();
    setUser(await api<Me>("/api/auth/me"));
  }, [qc]);

  const logout = useCallback(() => {
    clearTokens();
    setUser(null);
    qc.clear();
  }, [qc]);

  return (
    <AuthContext.Provider value={{ user, loading, login, entrarConInvitacion, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth debe usarse dentro de <AuthProvider>");
  return ctx;
}

// Helpers de roles (§14).
export function tieneRol(user: Me | null, ...roles: string[]): boolean {
  if (!user) return false;
  return user.roles.some((r) => roles.includes(r.rol));
}

export const ROL_LABEL: Record<string, string> = {
  super_admin: "Super administrador",
  editor_corporativo: "Editor corporativo",
  editor_propiedad: "Editor de propiedad",
  custodio_documental: "Custodio documental",
  lector: "Lector",
};
