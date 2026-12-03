"use client";

import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";

import { EstadoBadge } from "./EstadoBadge";
import { UserSelect } from "./UserSelect";
import { Button, Chip, Input, Textarea } from "./ui";
import { useToast } from "./toast";
import { ApiError, api, apiDownload, guardarBlob } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { useUsuarios } from "@/lib/hooks";
import type { FirmanteOut } from "@/lib/types";

export const ROLES_SOP = ["Preparado por", "Revisado por", "Aprobado por", "Contraloría"];
export const ROLES_DESCRIPTOR = [
  "Colaborador que ocupa el puesto",
  "Jefe inmediato",
  "Aprobación superior",
  "Recursos Humanos",
  "Contraloría",
];

const EDITABLES = new Set(["borrador", "en_revision", "rechazado"]);

function err(e: unknown): string {
  return e instanceof ApiError ? e.detail : "Ocurrió un error.";
}

function fechaCorta(iso: string | null): string {
  if (!iso) return "";
  return new Date(iso).toLocaleString("es-CR", {
    timeZone: "America/Costa_Rica",
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

/**
 * Línea de aprobación electrónica de un documento (SOP o descriptor de puesto).
 * Cada firmante firma en su turno volviendo a escribir su contraseña. Cuando firma el
 * último obligatorio se emite el documento controlado (PDF con hash) y la versión queda
 * bloqueada: cualquier cambio se hace en una versión nueva.
 */
export function LineaAprobacion({
  base,
  estado,
  version,
  puedeGestionar,
  roles,
  elegiblesFirmante = false,
  conAcciones = false,
}: {
  /** `/api/sops/<id>` o `/api/descriptores/<id>` */
  base: string;
  estado: string;
  version: number;
  puedeGestionar: boolean;
  roles: string[];
  elegiblesFirmante?: boolean;
  /** Muestra "Enviar a firma" y "Nueva versión" (los SOPs ya los tienen en su barra). */
  conAcciones?: boolean;
}) {
  const qc = useQueryClient();
  const { user } = useAuth();
  const { notify } = useToast();
  const { data: usuarios } = useUsuarios();
  const { data: firmantes } = useQuery({
    queryKey: ["linea", base, version],
    queryFn: () => api<FirmanteOut[]>(`${base}/firmantes`),
  });
  const docCtrl = useQuery({
    queryKey: ["linea-doc", base, version],
    queryFn: () => api<{ version: number; hash_pdf: string }>(`${base}/documento-controlado`),
    enabled: estado === "firmado",
    retry: false,
  });

  const [rol, setRol] = useState("");
  const [usuario, setUsuario] = useState("");
  const [obligatorio, setObligatorio] = useState(true);
  const [clave, setClave] = useState("");
  const [comentario, setComentario] = useState("");
  const [ocupado, setOcupado] = useState(false);

  const nombre = new Map((usuarios ?? []).map((u) => [u.id, u.nombre]));
  const lista = [...(firmantes ?? [])].sort((a, b) => a.orden - b.orden);
  const editable = puedeGestionar && EDITABLES.has(estado);
  const usados = new Set(lista.map((f) => f.rol_firma).filter(Boolean));
  const sugerido = roles.find((r) => !usados.has(r)) ?? "";

  // Turno (igual que el servidor): se puede firmar cuando ya firmaron todos los obligatorios
  // de orden anterior.
  const turno = lista.find((f) => f.obligatorio && !f.firmado);
  const mio = lista.find((f) => f.usuario_id === user?.id && !f.firmado);
  const meToca =
    estado === "en_firma" &&
    !!mio &&
    !lista.some((f) => f.obligatorio && !f.firmado && f.orden < mio.orden);

  async function correr(fn: () => Promise<unknown>, ok: string) {
    setOcupado(true);
    try {
      await fn();
      notify(ok);
      await qc.invalidateQueries();
      return true;
    } catch (e) {
      notify(err(e), "error");
      return false;
    } finally {
      setOcupado(false);
    }
  }

  async function agregar() {
    if (!usuario) return notify("Elegí quién firma.", "error");
    const r = (rol || sugerido).trim();
    if (!r) return notify("Indicá el rol de la firma.", "error");
    const orden = Math.max(0, ...lista.map((f) => f.orden)) + 1;
    const hecho = await correr(
      () =>
        api(`${base}/firmantes`, {
          method: "POST",
          body: { usuario_id: usuario, orden, obligatorio, rol_firma: r },
        }),
      "Firmante agregado a la línea.",
    );
    if (hecho) {
      setUsuario("");
      setRol("");
    }
  }

  async function firmar() {
    if (!clave) return notify("Escribí tu contraseña para firmar.", "error");
    setOcupado(true);
    try {
      const r = await api<{ documento_controlado?: boolean }>(`${base}/firmar`, {
        method: "POST",
        body: { metodo: "clave", password: clave },
      });
      notify(
        r?.documento_controlado
          ? "Firmado. Se emitió el documento controlado y esta versión quedó bloqueada."
          : "Firma registrada.",
      );
      setClave("");
      await qc.invalidateQueries();
    } catch (e) {
      notify(err(e), "error");
    } finally {
      setOcupado(false);
    }
  }

  async function descargar() {
    try {
      const { blob, filename } = await apiDownload(`${base}/documento-controlado/descargar`);
      guardarBlob(blob, filename);
    } catch {
      notify("No se pudo descargar el PDF firmado.", "error");
    }
  }

  return (
    <div>
      <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-carbon-suave">
        Línea de aprobación
      </p>
      <p className="mb-3 text-xs text-carbon-suave">
        {estado === "firmado"
          ? "Aprobado electrónicamente. Esta versión no se puede modificar: los cambios van en una versión nueva."
          : estado === "en_firma"
            ? "En proceso de firma. El contenido está bloqueado mientras se firma."
            : "Definí quién firma y en qué orden. Contraloría firma al final."}
      </p>

      {lista.length > 0 ? (
        <ol className="space-y-2">
          {lista.map((f) => (
            <li
              key={f.id}
              className="flex items-start justify-between gap-2 rounded border border-linea px-2 py-1.5 text-sm"
            >
              <span className="min-w-0">
                <span className="block text-xs text-carbon-suave">
                  {f.orden}. {f.rol_firma || "Firmante"}
                  {!f.obligatorio && " · opcional"}
                </span>
                <span className="block truncate text-carbon">
                  {nombre.get(f.usuario_id) ?? "Usuario"}
                </span>
                {f.firmado && f.fecha_firma && (
                  <span className="block text-[11px] text-carbon-suave">
                    Firmado electrónicamente · {fechaCorta(f.fecha_firma)}
                  </span>
                )}
              </span>
              <span className="flex shrink-0 items-center gap-1">
                {f.firmado ? (
                  <EstadoBadge estado="firmado" />
                ) : (
                  <Chip>{estado === "en_firma" && turno?.id === f.id ? "Su turno" : "Pendiente"}</Chip>
                )}
                {editable && (
                  <button
                    type="button"
                    className="text-xs text-carbon-suave hover:text-red-700"
                    title="Quitar de la línea"
                    disabled={ocupado}
                    onClick={() =>
                      correr(
                        () => api(`${base}/firmantes/${f.id}`, { method: "DELETE" }),
                        "Firmante quitado.",
                      )
                    }
                  >
                    ✕
                  </button>
                )}
              </span>
            </li>
          ))}
        </ol>
      ) : (
        <p className="text-sm text-carbon-suave">Todavía no hay firmantes en la línea.</p>
      )}

      {editable && (
        <div className="mt-4 space-y-2 border-t border-linea pt-4">
          <p className="text-xs font-medium text-carbon">Agregar firmante</p>
          <Input
            list={`roles-${base}`}
            value={rol}
            placeholder={sugerido ? `Rol (ej.: ${sugerido})` : "Rol de la firma"}
            onChange={(e) => setRol(e.target.value)}
            aria-label="Rol de la firma"
          />
          <datalist id={`roles-${base}`}>
            {roles.map((r) => (
              <option key={r} value={r} />
            ))}
          </datalist>
          <UserSelect
            value={usuario}
            onChange={setUsuario}
            elegiblesFirmante={elegiblesFirmante}
            excludeIds={lista.map((f) => f.usuario_id)}
            placeholder="Quién firma…"
          />
          <label className="flex items-center gap-2 text-sm text-carbon-suave">
            <input
              type="checkbox"
              checked={obligatorio}
              onChange={(e) => setObligatorio(e.target.checked)}
            />
            Obligatorio
          </label>
          <Button onClick={agregar} disabled={ocupado}>
            Agregar a la línea
          </Button>
        </div>
      )}

      {conAcciones && editable && (
        <div className="mt-4 border-t border-linea pt-4">
          <Button
            onClick={() => {
              if (!lista.some((f) => f.obligatorio))
                return notify("Agregá al menos un firmante obligatorio.", "error");
              if (!window.confirm("Al enviar a firma el contenido queda bloqueado. ¿Continuar?")) return;
              void correr(() => api(`${base}/enviar-firma`, { method: "POST" }), "Enviado a firma.");
            }}
            disabled={ocupado || lista.length === 0}
          >
            Enviar a firma
          </Button>
        </div>
      )}

      {meToca && (
        <div className="mt-4 space-y-2 border-t border-linea pt-4">
          <p className="text-xs font-medium text-carbon">
            Te toca firmar{mio?.rol_firma ? ` como «${mio.rol_firma}»` : ""}
          </p>
          <Input
            type="password"
            autoComplete="current-password"
            value={clave}
            placeholder="Tu contraseña de Ops"
            onChange={(e) => setClave(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") void firmar();
            }}
            aria-label="Contraseña para firmar"
          />
          <Button onClick={firmar} disabled={ocupado}>
            Firmar electrónicamente
          </Button>
          <Textarea
            rows={2}
            placeholder="Si no estás de acuerdo, escribí el motivo para devolverlo…"
            value={comentario}
            onChange={(e) => setComentario(e.target.value)}
          />
          <Button
            variant="secondary"
            disabled={ocupado}
            onClick={async () => {
              if (!comentario.trim()) return notify("Escribí el motivo del rechazo.", "error");
              const ok = await correr(
                () => api(`${base}/rechazar`, { method: "POST", body: { comentario } }),
                "Documento devuelto para corrección.",
              );
              if (ok) setComentario("");
            }}
          >
            Rechazar
          </Button>
        </div>
      )}

      {estado === "firmado" && (
        <div className="mt-4 space-y-2 border-t border-linea pt-4">
          <p className="text-xs font-medium text-carbon">Documento controlado</p>
          {docCtrl.data?.hash_pdf && (
            <p className="break-all font-mono text-[11px] text-carbon-suave">
              SHA-256: {docCtrl.data.hash_pdf}
            </p>
          )}
          <Button onClick={descargar}>Descargar PDF firmado</Button>
          {conAcciones && puedeGestionar && (
            <Button
              variant="secondary"
              disabled={ocupado}
              onClick={() => {
                if (!window.confirm("La versión firmada se conserva con su PDF controlado y se abre una versión nueva en borrador para hacer los cambios. ¿Continuar?")) return;
                void correr(() => api(`${base}/nueva-version`, { method: "POST" }), "Versión nueva creada en borrador.");
              }}
            >
              Crear nueva versión
            </Button>
          )}
        </div>
      )}
    </div>
  );
}
