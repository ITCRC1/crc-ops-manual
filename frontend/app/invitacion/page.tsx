"use client";

import { useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";

import { Button, Card, Input, Spinner } from "@/components/ui";
import { api, ApiError } from "@/lib/api";
import { useAuth } from "@/lib/auth";

// Pantalla pública del link de acceso: /invitacion?token=... El usuario ve a nombre de quién
// está el link, define su contraseña y queda con la sesión iniciada. El link es de un solo uso.
export default function InvitacionPage() {
  const { entrarConInvitacion } = useAuth();
  const router = useRouter();
  const [token, setToken] = useState<string | null>(null);
  const [info, setInfo] = useState<{ nombre: string; email: string } | null>(null);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [password, setPassword] = useState("");
  const [repetir, setRepetir] = useState("");
  const [enviando, setEnviando] = useState(false);

  // El efecto borra el token de la URL, así que solo puede correr una vez (en desarrollo React
  // lo dispara dos veces y la segunda pasada ya no lo encontraría).
  const leido = useRef(false);

  useEffect(() => {
    if (leido.current) return;
    leido.current = true;
    const t = new URLSearchParams(window.location.search).get("token");
    if (!t) {
      setError("Falta el link de acceso. Pedile uno al administrador.");
      setCargando(false);
      return;
    }
    // El token sale de la barra de direcciones apenas se lee (no queda en el historial).
    window.history.replaceState(null, "", window.location.pathname);
    setToken(t);
    api<{ nombre: string; email: string }>(`/api/auth/invitacion/${encodeURIComponent(t)}`, {
      auth: false,
    })
      .then(setInfo)
      .catch((err) =>
        setError(
          err instanceof ApiError && err.status !== 404
            ? "No se pudo validar el link. Intentá de nuevo en unos minutos."
            : "Ese link de acceso no es válido o ya venció. Pedile uno nuevo al administrador.",
        ),
      )
      .finally(() => setCargando(false));
  }, []);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!token) return;
    if (password.length < 8) return setError("La contraseña debe tener al menos 8 caracteres.");
    if (password !== repetir) return setError("Las contraseñas no coinciden.");
    setError(null);
    setEnviando(true);
    try {
      await entrarConInvitacion(token, password);
      router.replace("/");
    } catch (err) {
      setError(
        err instanceof ApiError && err.status === 404
          ? "Ese link de acceso ya no es válido. Pedile uno nuevo al administrador."
          : "No se pudo guardar la contraseña. Intentá de nuevo.",
      );
    } finally {
      setEnviando(false);
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-fondo px-4">
      <div className="w-full max-w-sm">
        <div className="mb-6 text-center">
          <h1 className="text-lg font-semibold text-petrol-oscuro">CRC Operations Manual</h1>
          <p className="mt-1 text-sm text-carbon-suave">The Costa Rica Collection</p>
        </div>
        <Card className="p-6">
          {cargando ? (
            <div className="flex justify-center py-6">
              <Spinner className="h-6 w-6" />
            </div>
          ) : !info ? (
            <p role="alert" className="text-sm text-rechazado">
              {error}
            </p>
          ) : (
            <form onSubmit={onSubmit} className="space-y-4" noValidate>
              <div>
                <p className="text-sm font-medium text-carbon">Hola, {info.nombre}</p>
                <p className="mt-1 text-sm text-carbon-suave">
                  Definí tu contraseña para entrar con el correo <b>{info.email}</b>.
                </p>
              </div>
              <div>
                <label htmlFor="pw" className="mb-1 block text-sm font-medium text-carbon">
                  Contraseña nueva (mín. 8)
                </label>
                <Input
                  id="pw"
                  type="password"
                  autoComplete="new-password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
              </div>
              <div>
                <label htmlFor="pw2" className="mb-1 block text-sm font-medium text-carbon">
                  Repetir contraseña
                </label>
                <Input
                  id="pw2"
                  type="password"
                  autoComplete="new-password"
                  required
                  value={repetir}
                  onChange={(e) => setRepetir(e.target.value)}
                />
              </div>
              {error && (
                <p role="alert" className="text-sm text-rechazado">
                  {error}
                </p>
              )}
              <Button type="submit" disabled={enviando} className="w-full">
                {enviando ? "Guardando…" : "Guardar y entrar"}
              </Button>
            </form>
          )}
        </Card>
      </div>
    </main>
  );
}
