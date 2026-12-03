"use client";

import { useState } from "react";

import { LineaAprobacion, ROLES_SOP } from "./LineaAprobacion";
import { UserSelect } from "./UserSelect";
import { Button, Card, Select } from "./ui";
import { useToast } from "./toast";
import { ApiError } from "@/lib/api";
import { useInvitarColaborador } from "@/lib/hooks";
import type { SopDetalle } from "@/lib/types";

function err(e: unknown): string {
  return e instanceof ApiError ? e.detail : "Ocurrió un error.";
}

export function PanelFirmas({
  sop,
  puedeGestionar,
}: {
  sop: SopDetalle;
  puedeGestionar: boolean;
}) {
  const { notify } = useToast();
  const invitar = useInvitarColaborador(sop.id);
  const [colab, setColab] = useState("");
  const [rolColab, setRolColab] = useState("redactor");

  const puedeInvitar =
    puedeGestionar && (sop.estado === "borrador" || sop.estado === "en_revision");

  async function onInvitar() {
    if (!colab) return notify("Elegí un usuario.", "error");
    try {
      await invitar.mutateAsync({ usuario_id: colab, rol_colaboracion: rolColab });
      notify("Colaborador invitado.");
      setColab("");
    } catch (e) {
      notify(err(e), "error");
    }
  }

  return (
    <Card className="p-4">
      <LineaAprobacion
        base={`/api/sops/${sop.id}`}
        estado={sop.estado}
        version={sop.version_actual}
        puedeGestionar={puedeGestionar}
        roles={ROLES_SOP}
        elegiblesFirmante
      />

      {puedeInvitar && (
        <div className="mt-4 space-y-2 border-t border-linea pt-4">
          <p className="text-xs font-medium text-carbon">Invitar colaborador</p>
          <UserSelect value={colab} onChange={setColab} placeholder="Colaborador…" />
          <div className="flex gap-2">
            <Select
              value={rolColab}
              onChange={(e) => setRolColab(e.target.value)}
              className="w-40"
              aria-label="Rol de colaboración"
            >
              <option value="redactor">Redactor</option>
              <option value="revisor">Revisor</option>
            </Select>
            <Button variant="secondary" onClick={onInvitar} disabled={invitar.isPending}>
              Invitar
            </Button>
          </div>
        </div>
      )}
    </Card>
  );
}
