"use client";

import { useQueries } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { useMemo } from "react";

import { EstadoBadge } from "@/components/EstadoBadge";
import { Card, CargandoBloque, EstadoError, EstadoVacio, PageHeader } from "@/components/ui";
import { api } from "@/lib/api";
import { tieneRol, useAuth } from "@/lib/auth";
import { useDescriptores } from "@/lib/hooks";
import type { DescriptorDetalle } from "@/lib/types";

// Acceso rápido a la tanda de descriptores de Corcovado que se está terminando (documento
// «Descripciones de Puesto – Corcovado Wilderness Lodge», dic. 2026). La lista es fija y vive
// acá: cuando la tanda se firme, esta página se puede retirar o apuntar a la siguiente.
const TANDA: { codigo: string; colaborador: string }[] = [
  { codigo: "JD-021", colaborador: "Karina Segura" },
  { codigo: "JD-010", colaborador: "Adriana Castro" },
  { codigo: "JD-099", colaborador: "Luis Aguilar" },
  { codigo: "JD-020", colaborador: "—" },
  { codigo: "JD-023", colaborador: "Wilmer Espinoza" },
  { codigo: "JD-057", colaborador: "Carlos Zúñiga" },
  { codigo: "JD-022", colaborador: "Isidro Abarca y Benjamín Quirós" },
];
// Los descriptores caben en una sola página del listado (máximo que acepta la API).
const LIMIT = 200;

// Una meta cuenta como faltante si está vacía, "pendiente de confirmar" o "por definir".
const esPendiente = (v?: string) => !v || /pendiente|por definir/i.test(v);

export default function JdCorcovadoPage() {
  const router = useRouter();
  const { user } = useAuth();
  const puede = tieneRol(user, "editor_corporativo", "super_admin");

  const lista = useDescriptores({ limit: LIMIT });
  const porCodigo = useMemo(
    () => new Map((lista.data?.items ?? []).map((d) => [d.codigo, d])),
    [lista.data],
  );
  const ids = TANDA.map((t) => porCodigo.get(t.codigo)?.id);

  // El detalle trae la capa SMART, de donde salen los pendientes de cada puesto.
  const detalles = useQueries({
    queries: ids.map((id) => ({
      queryKey: ["descriptor", id],
      queryFn: () => api<DescriptorDetalle>(`/api/descriptores/${id}`),
      enabled: !!id && puede,
    })),
  });

  if (!puede) {
    return (
      <div>
        <PageHeader titulo="JDs de Corcovado" />
        <EstadoVacio
          titulo="Sin permisos"
          descripcion="Esta vista de trabajo es solo para el admin o el editor corporativo."
        />
      </div>
    );
  }

  const filas = TANDA.map((t, i) => {
    const d = detalles[i]?.data;
    const smart = d?.smart;
    const kpis = smart?.kpis ?? [];
    return {
      ...t,
      item: porCodigo.get(t.codigo),
      cargando: detalles[i]?.isLoading ?? false,
      version: smart?.control_versiones?.at(-1)?.version,
      responsabilidades: smart?.responsabilidades_smart?.length ?? 0,
      pendientes: smart?.pendiente_confirmar?.length ?? 0,
      kpisSinMeta: kpis.filter((k) => esPendiente(k.meta)).length,
      kpis: kpis.length,
    };
  });
  const firmados = filas.filter((f) => f.item?.estado === "firmado").length;
  const totalPendientes = filas.reduce((n, f) => n + f.pendientes, 0);

  return (
    <div>
      <PageHeader
        titulo="JDs de Corcovado"
        descripcion="Los descriptores de puesto de Corcovado Wilderness Lodge que se están terminando. Hacé clic en cualquiera para abrirlo y editarlo."
      />

      {lista.isLoading ? (
        <CargandoBloque />
      ) : lista.isError ? (
        <EstadoError mensaje={(lista.error as Error)?.message} />
      ) : (
        <>
          <Card className="mb-4 p-4">
            <div className="flex flex-wrap items-center gap-x-8 gap-y-3">
              <div>
                <p className="text-2xl font-semibold leading-none text-petrol-oscuro">
                  {TANDA.length}
                </p>
                <p className="mt-1 text-xs text-carbon-suave">descriptores</p>
              </div>
              <div>
                <p className="text-2xl font-semibold leading-none text-petrol-oscuro">
                  {firmados}
                  <span className="text-base font-normal text-carbon-suave"> / {TANDA.length}</span>
                </p>
                <p className="mt-1 text-xs text-carbon-suave">firmados</p>
              </div>
              <div>
                <p className="text-2xl font-semibold leading-none text-petrol-oscuro">
                  {totalPendientes}
                </p>
                <p className="mt-1 text-xs text-carbon-suave">puntos por confirmar</p>
              </div>
            </div>
          </Card>

          <Card>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-linea bg-petrol-tint/40 text-left text-xs uppercase tracking-wide text-carbon-suave">
                    <th className="px-4 py-3 font-semibold">Código</th>
                    <th className="px-4 py-3 font-semibold">Puesto</th>
                    <th className="px-4 py-3 font-semibold">Colaborador</th>
                    <th className="px-4 py-3 font-semibold">Estado</th>
                    <th className="px-4 py-3 font-semibold">Ver.</th>
                    <th className="px-4 py-3 text-right font-semibold">Responsab.</th>
                    <th className="px-4 py-3 text-right font-semibold">Por confirmar</th>
                    <th className="px-4 py-3 text-right font-semibold">KPIs sin meta</th>
                  </tr>
                </thead>
                <tbody>
                  {filas.map((f) =>
                    !f.item ? (
                      <tr key={f.codigo} className="border-b border-linea last:border-0">
                        <td className="px-4 py-3 font-mono text-xs text-carbon-suave">{f.codigo}</td>
                        <td colSpan={7} className="px-4 py-3 text-carbon-suave">
                          No se encontró este descriptor ({f.colaborador}).
                        </td>
                      </tr>
                    ) : (
                      <tr
                        key={f.codigo}
                        onClick={() => router.push(`/descriptores/${f.item!.id}`)}
                        className="cursor-pointer border-b border-linea transition-colors last:border-0 hover:bg-petrol-tint/30"
                      >
                        <td className="px-4 py-3 font-mono text-xs text-carbon-suave">{f.codigo}</td>
                        <td className="px-4 py-3 font-medium text-carbon">{f.item.titulo}</td>
                        <td className="px-4 py-3 text-carbon-suave">{f.colaborador}</td>
                        <td className="px-4 py-3">
                          <EstadoBadge estado={f.item.estado} />
                        </td>
                        <td className="px-4 py-3 text-carbon-suave">{f.version ?? "—"}</td>
                        <td className="px-4 py-3 text-right text-carbon-suave">
                          {f.cargando ? "…" : f.responsabilidades}
                        </td>
                        <td className="px-4 py-3 text-right font-semibold text-carbon">
                          {f.cargando ? "…" : f.pendientes}
                        </td>
                        <td className="px-4 py-3 text-right text-carbon-suave">
                          {f.cargando ? "…" : `${f.kpisSinMeta} de ${f.kpis}`}
                        </td>
                      </tr>
                    ),
                  )}
                </tbody>
              </table>
            </div>
          </Card>
        </>
      )}
    </div>
  );
}
