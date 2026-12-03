"""Exporta el contenido del manual desde la base de datos al repo (copia de respaldo legible).

La base de datos sigue siendo la fuente de verdad: esto es una FOTO de un momento, para tener
respaldo fuera de Railway y poder leer/comparar los documentos como texto. No se actualiza sola:
hay que volver a correrlo después de cada tanda de cambios.

Qué exporta (solo contenido de documentos; nunca usuarios, contraseñas ni firmas):
  exports/manual/descriptores/<CODIGO>.md   un archivo legible por descriptor de puesto
  exports/manual/sops/<CODIGO>.md           un archivo legible por SOP / política
  exports/manual/capacitacion/<depto>.md    un archivo legible por manual de capacitación
  exports/manual/json/*.json                los mismos datos completos, para restaurar
  exports/manual/README.md                  índice y fecha de la exportación

Solo lee (la sesión se abre en modo de solo lectura).

Uso, desde una carpeta vinculada al proyecto de Railway (`railway link`):
    railway variables --service Postgres --json | backend\\.venv\\Scripts\\python.exe scripts\\exportar_manual.py
o con la URL en una variable de entorno:
    set EXPORT_DATABASE_URL=postgresql://...   y luego   python scripts\\exportar_manual.py
"""
import asyncio
import json
import os
import re
import shutil
import sys
import unicodedata
from datetime import date, datetime
from pathlib import Path
from uuid import UUID

import asyncpg

RAIZ = Path(__file__).resolve().parent.parent
DEST = RAIZ / "exports" / "manual"

ETIQUETA = {
    "resumen_ejecutivo": "Resumen ejecutivo", "resumen_puesto": "Resumen del puesto", "objetivo": "Objetivo",
    "alcance": "Alcance", "definiciones": "Definiciones", "perfil_exito": "Perfil de éxito",
    "reporta_a": "Reporta a", "supervisa": "Supervisa", "responsabilidades_smart": "Responsabilidades SMART",
    "procedimiento": "Procedimiento", "raci": "Matriz RACI", "funciones": "Funciones por frecuencia",
    "kpis": "Indicadores (KPIs)", "autoridad": "Autoridad y nivel de decisión",
    "controles_clave": "Controles clave", "riesgos_mitigados": "Riesgos mitigados",
    "evidencia_requerida": "Evidencia requerida", "frecuencia_deadlines": "Frecuencia y plazos",
    "sops_relacionados": "SOPs relacionados", "matriz_jd_sop": "Matriz JD–SOP",
    "sops_recomendados": "SOPs recomendados (sin SOP en el índice)", "documentos_relacionados": "Documentos relacionados",
    "sistemas": "Sistemas", "documentos": "Documentos", "experiencia_formacion": "Experiencia y formación",
    "competencias_tecnicas": "Competencias técnicas", "competencias_conductuales": "Competencias conductuales",
    "relaciones_internas": "Relaciones internas", "relaciones_externas": "Relaciones externas",
    "estandares_servicio": "Estándares de servicio", "horario_condiciones": "Horario y condiciones",
    "cumplimiento_confidencialidad": "Cumplimiento y confidencialidad", "entrenamiento": "Entrenamiento",
    "excepciones": "Excepciones", "archivo_retencion": "Archivo y retención", "checklist": "Checklist",
    "ciclo_revision": "Ciclo de revisión", "pendiente_confirmar": "Pendiente de confirmar",
    "control_versiones": "Control de versiones",
}
ORDEN = list(ETIQUETA)
OMITIR_SMART = {"codigo", "titulo", "nombre", "formato", "departamento"}


def titulo_de(clave):
    return ETIQUETA.get(clave) or clave.replace("_", " ").capitalize()


def celda(v):
    if v is None or v == "":
        return "—"
    if isinstance(v, bool):
        return "Sí" if v else "No"
    if isinstance(v, (list, dict)):
        v = "; ".join(str(x) for x in v) if isinstance(v, list) else json.dumps(v, ensure_ascii=False)
    return str(v).replace("|", "\\|").replace("\r", "").replace("\n", "<br>")


def tabla(filas):
    cols = []
    for f in filas:
        for k in f:
            if k not in cols:
                cols.append(k)
    out = ["| " + " | ".join(titulo_de(c) for c in cols) + " |", "|" + "---|" * len(cols)]
    for f in filas:
        out.append("| " + " | ".join(celda(f.get(c)) for c in cols) + " |")
    return out


def bloque(valor, nivel):
    """Markdown de un valor cualquiera (texto, lista, lista de filas, diccionario)."""
    if valor is None or valor == "" or valor == [] or valor == {}:
        return ["—"]
    if isinstance(valor, str):
        return [valor.replace("\r", "")]
    if isinstance(valor, (int, float, bool)):
        return [celda(valor)]
    if isinstance(valor, list):
        if all(isinstance(x, dict) for x in valor):
            return tabla(valor)
        return ["- " + (celda(x) if not isinstance(x, str) else x.replace("\r", "").replace("\n", " ")) for x in valor]
    out = []
    for k, v in valor.items():
        out += ["", "#" * min(nivel, 6) + " " + titulo_de(k), ""] + bloque(v, nivel + 1)
    return out


def secciones(smart):
    claves = [k for k in ORDEN if k in smart] + sorted(k for k in smart if k not in ORDEN and k not in OMITIR_SMART)
    out = []
    for k in claves:
        out += ["", "## " + titulo_de(k), ""] + bloque(smart[k], 3)
    return out


def ficha(pares):
    return ["| Campo | Valor |", "|---|---|"] + [f"| {a} | {celda(b)} |" for a, b in pares]


def md_descriptor(d):
    out = [f"# {d['codigo']} — {d['titulo']}", ""] + ficha([
        ("Estado", d["estado"]), ("Versión del documento", d["version_actual"]),
        ("Departamento", d["departamento"]), ("Reporta a", d["reporta_a"]),
        ("Categoría", d["categoria"]), ("Nivel jerárquico", d["nivel_jerarquico"]),
        ("Formato", (d["smart"] or {}).get("formato") or "Formato base (sin capa SMART)"),
        ("Última modificación", str(d["actualizado_en"])[:10]),
    ])
    if d["smart"]:
        out += secciones(d["smart"])
    out += ["", "---", "", "## Formato base (campos originales)", ""]
    for k, nombre in (("proposito", "Propósito"), ("responsabilidades", "Responsabilidades"),
                      ("nivel_autoridad", "Nivel de autoridad"), ("kpis", "KPIs"), ("requisitos", "Requisitos")):
        out += ["### " + nombre, ""] + bloque(d[k], 4) + [""]
    return "\n".join(out).rstrip() + "\n"


def md_sop(s):
    out = [f"# {s['codigo']} — {s['nombre']}", ""] + ficha([
        ("Tipo", s["tipo"]), ("Estado", s["estado"]), ("Versión del documento", s["version_actual"]),
        ("Área", s["area"]), ("Departamento", s["departamento"]),
        ("Frecuencia de revisión", s["frecuencia_revision"]),
        ("Formato", (s["smart"] or {}).get("formato") or "Formato de 9 campos (sin capa SMART)"),
        ("Última modificación", str(s["actualizado_en"])[:10]),
    ])
    if s["smart"]:
        out += secciones(s["smart"])
    out += ["", "---", "", "## Formato base (9 campos originales)", ""]
    for k, nombre in (("proposito", "Propósito"), ("evaluacion_riesgos", "Evaluación de riesgos"),
                      ("controles_existentes", "Controles existentes"), ("procedimiento", "Procedimiento"),
                      ("responsables", "Responsables"), ("evidencia", "Evidencia")):
        out += ["### " + nombre, ""] + bloque(s[k], 4) + [""]
    return "\n".join(out).rstrip() + "\n"


def md_manual(m):
    out = [f"# {m['titulo']}", ""] + ficha([
        ("Departamento", m["departamento"]), ("Secciones", len(m["secciones"])),
        ("Última modificación", str(m["actualizado_en"])[:10]),
    ])
    if m.get("descripcion"):
        out += ["", m["descripcion"]]
    if m["smart"]:
        out += secciones(m["smart"])
    for sec in m["secciones"]:
        nombre = sec.get("titulo") or sec.get("nombre") or f"Sección {sec.get('orden', '')}"
        resto = {k: v for k, v in sec.items() if k not in ("titulo", "nombre", "orden")}
        out += ["", f"## Sección: {nombre}", ""] + bloque(resto if len(resto) != 1 else next(iter(resto.values())), 3)
    return "\n".join(out).rstrip() + "\n"


def limpio(v):
    if isinstance(v, (datetime, date)):
        return v.isoformat()
    if isinstance(v, UUID):
        return str(v)
    return v


def fila(r, json_cols=()):
    d = {k: limpio(v) for k, v in dict(r).items()}
    for k in json_cols:
        if isinstance(d.get(k), str):
            d[k] = json.loads(d[k])
    return d


def archivo(nombre):
    """Nombre de archivo seguro: sin tildes ni espacios (Recepción -> Recepcion)."""
    plano = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9._-]+", "-", plano).strip("-")


async def conectar():
    url = os.environ.get("EXPORT_DATABASE_URL")
    if not url and not sys.stdin.isatty():
        v = json.load(sys.stdin)
        url = v.get("DATABASE_PUBLIC_URL") or v.get("DATABASE_URL")
    if not url:
        sys.exit("Falta la conexión: definí EXPORT_DATABASE_URL o pasá por stdin `railway variables --service Postgres --json`.")
    c = await asyncpg.connect(url.replace("postgresql+asyncpg://", "postgresql://"), timeout=30)
    await c.execute("SET default_transaction_read_only = on")
    return c


async def columnas(c, tabla_):
    return [r[0] for r in await c.fetch(
        "select column_name from information_schema.columns where table_schema='public' and table_name=$1 order by ordinal_position", tabla_)]


async def main():
    c = await conectar()
    desc = [fila(r, ("responsabilidades", "kpis", "smart")) for r in await c.fetch("""
        select m.id, m.codigo, m.titulo, m.estado::text estado, m.version_actual, m.categoria, m.nivel_jerarquico,
               d.nombre departamento, j.codigo || ' — ' || j.titulo reporta_a,
               m.proposito, m.responsabilidades::text responsabilidades, m.nivel_autoridad, m.kpis::text kpis,
               m.requisitos, m.smart::text smart, m.creado_en, m.actualizado_en
        from descriptor_puesto_master m
        left join departamentos d on d.id = m.departamento_id
        left join descriptor_puesto_master j on j.id = m.reporta_a_id
        where m.eliminado_en is null order by m.codigo""")]
    sops = [fila(r, ("procedimiento", "smart")) for r in await c.fetch("""
        select s.id, s.codigo, s.nombre, s.tipo::text tipo, s.estado::text estado, s.version_actual,
               a.codigo area, d.nombre departamento, s.proposito, s.evaluacion_riesgos, s.controles_existentes,
               s.procedimiento::text procedimiento, s.responsables, s.evidencia,
               s.frecuencia_revision::text frecuencia_revision, s.smart::text smart, s.creado_en, s.actualizado_en
        from sop_master s
        left join areas a on a.id = s.area_id
        left join departamentos d on d.id = s.departamento_id
        where s.eliminado_en is null order by s.codigo""")]
    cols_sec = [k for k in await columnas(c, "training_seccion")
                if k not in ("id", "training_manual_id", "creado_en", "actualizado_en", "creado_por", "eliminado_en")]
    orden_sec = "orden" if "orden" in cols_sec else cols_sec[0]
    manuales = []
    for r in await c.fetch("""
        select t.id, t.titulo, t.descripcion, d.nombre departamento, t.smart::text smart, t.creado_en, t.actualizado_en
        from training_manual t left join departamentos d on d.id = t.departamento_id
        where t.eliminado_en is null order by d.nombre, t.titulo"""):
        m = fila(r, ("smart",))
        secs = await c.fetch(
            f"select {', '.join(cols_sec)} from training_seccion where training_manual_id = $1 order by {orden_sec}", r["id"])
        m["secciones"] = []
        for s in secs:
            sd = {k: limpio(v) for k, v in dict(s).items()}
            for k, v in sd.items():
                if isinstance(v, str) and v[:1] in "[{":
                    try:
                        sd[k] = json.loads(v)
                    except ValueError:
                        pass
            m["secciones"].append(sd)
        manuales.append(m)
    await c.close()

    if DEST.exists():
        shutil.rmtree(DEST)
    for sub in ("descriptores", "sops", "capacitacion", "json"):
        (DEST / sub).mkdir(parents=True)

    def escribir(ruta, texto):
        ruta.write_text(texto, encoding="utf-8", newline="\n")

    for d in desc:
        escribir(DEST / "descriptores" / f"{archivo(d['codigo'])}.md", md_descriptor(d))
    for s in sops:
        escribir(DEST / "sops" / f"{archivo(s['codigo'])}.md", md_sop(s))
    for m in manuales:
        escribir(DEST / "capacitacion" / f"{archivo(m['departamento'] or m['titulo'])}.md", md_manual(m))
    for nombre, datos in (("descriptores", desc), ("sops", sops), ("manuales_capacitacion", manuales)):
        escribir(DEST / "json" / f"{nombre}.json", json.dumps(datos, ensure_ascii=False, indent=1) + "\n")

    def conteo(items):
        c_ = {}
        for x in items:
            c_[x["estado"]] = c_.get(x["estado"], 0) + 1
        return ", ".join(f"{n} {e}" for e, n in sorted(c_.items()))

    idx = [
        "# Copia del manual (exportada desde la base de datos)", "",
        f"**Fecha de la exportación:** {date.today().isoformat()}", "",
        "> La base de datos de producción es la fuente de verdad. Esto es una foto de ese momento: un respaldo",
        "> legible, que **no se actualiza solo**. Para refrescarla, correr `scripts/exportar_manual.py`.", "",
        "| Contenido | Cantidad | Estados | Carpeta |", "|---|---|---|---|",
        f"| Descriptores de puesto | {len(desc)} | {conteo(desc)} | [descriptores/](descriptores/) |",
        f"| SOPs y políticas | {len(sops)} | {conteo(sops)} | [sops/](sops/) |",
        f"| Manuales de capacitación | {len(manuales)} | — | [capacitacion/](capacitacion/) |", "",
        "Los datos completos, para restaurar, están en [json/](json/).", "",
        "## Descriptores de puesto", "", "| Código | Puesto | Departamento | Estado | SMART |", "|---|---|---|---|---|",
    ]
    idx += [f"| [{d['codigo']}](descriptores/{archivo(d['codigo'])}.md) | {celda(d['titulo'])} | {celda(d['departamento'])} | {d['estado']} | {'Sí' if d['smart'] else 'No'} |" for d in desc]
    idx += ["", "## SOPs y políticas", "", "| Código | Nombre | Departamento | Tipo | Estado | SMART |", "|---|---|---|---|---|---|"]
    idx += [f"| [{s['codigo']}](sops/{archivo(s['codigo'])}.md) | {celda(s['nombre'])} | {celda(s['departamento'])} | {s['tipo']} | {s['estado']} | {'Sí' if s['smart'] else 'No'} |" for s in sops]
    idx += ["", "## Manuales de capacitación", "", "| Departamento | Manual | Secciones |", "|---|---|---|"]
    idx += [f"| {celda(m['departamento'])} | [{celda(m['titulo'])}](capacitacion/{archivo(m['departamento'] or m['titulo'])}.md) | {len(m['secciones'])} |" for m in manuales]
    escribir(DEST / "README.md", "\n".join(idx) + "\n")
    print(f"Exportado a {DEST}: {len(desc)} descriptores, {len(sops)} SOPs, {len(manuales)} manuales de capacitación.")


asyncio.run(main())
