"""Descarga de un SOP o política en Word (.docx) o PDF, con la misma estructura en ambos.

Usa el mismo dibujado que los descriptores de puesto (encabezado centrado, secciones
numeradas, tablas con encabezado de color, firmas y pie con número de página). Refleja la
versión vigente en la plataforma; no es el documento controlado (ese lo emite el flujo de
firma, con hash). Si el SOP no está firmado, lleva un aviso de BORRADOR.
"""

from datetime import datetime

from app.export.descriptor_documento import ESTADOS, ORG, SUB, _lista, _txt, render_docx, render_pdf

CAMPOS_9 = [
    ("Propósito", "proposito"), ("Evaluación de riesgos", "evaluacion_riesgos"),
    ("Controles existentes", "controles_existentes"), ("Procedimiento", "procedimiento"),
    ("Responsables", "responsables"), ("Evidencia y reportes", "evidencia"),
    ("Frecuencia de revisión", "frecuencia_revision"),
]


def _filas(v) -> list[dict]:
    return [x for x in (v or []) if isinstance(x, dict)]


def _procedimiento_base(v) -> list[str]:
    if isinstance(v, dict):
        v = v.get("secciones") or v.get("contenido") or []
    if isinstance(v, list):
        return [_txt(x) for x in v if _txt(x)]
    return [_txt(v)] if _txt(v) else []


def construir_bloques_sop(sop: dict, meta: dict) -> list[tuple]:
    s = sop.get("smart") or {}
    B: list[tuple] = []
    n = 0

    def sec(titulo):
        nonlocal n
        n += 1
        B.append(("seccion", f"{n}. {titulo}"))

    es_politica = meta.get("tipo") == "politica"
    B.append(("encabezado", ORG, SUB))
    B.append(("titulo_doc", "POLÍTICA" if es_politica else "PROCEDIMIENTO OPERATIVO ESTÁNDAR (SOP)"))
    B.append(("titulo", f"{meta['codigo']} — {meta['titulo']}"))
    ficha = [("Código", meta["codigo"]), ("Nombre", meta["titulo"]), ("Área", meta.get("area") or "—"),
             ("Departamento responsable", meta.get("departamento") or "—")]
    if meta.get("afectados"):
        ficha.append(("También aplica a", ", ".join(meta["afectados"])))
    ficha += [("Estado", ESTADOS.get(meta.get("estado"), meta.get("estado") or "—")),
              ("Versión", _txt((s.get("control_versiones") or [{}])[-1].get("version")) or f"v{meta.get('version', 1)}"),
              ("Fecha de emisión", datetime.now().strftime("%d/%m/%Y"))]
    B.append(("ficha", ficha))
    if meta.get("estado") != "firmado":
        B.append(("aviso", "BORRADOR PARA REVISIÓN — Este documento no está firmado ni es un documento "
                           "controlado. La versión oficial vive en la plataforma: " + meta.get("url", "")))

    if not s:  # sin capa SMART: los 9 campos base
        for titulo, clave in CAMPOS_9:
            if clave == "procedimiento":
                pasos = _procedimiento_base(sop.get(clave))
                if pasos:
                    sec(titulo); B.append(("vinetas", pasos))
            elif _txt(sop.get(clave)):
                sec(titulo); B.append(("parrafo", _txt(sop[clave])))
        B.append(("firmas", ["Preparado por", "Revisado por", "Aprobado por", "Contraloría"]))
        return B

    if _txt(s.get("resumen_ejecutivo")):
        sec("Resumen ejecutivo"); B.append(("parrafo", _txt(s["resumen_ejecutivo"])))
    if _txt(s.get("objetivo")):
        sec("Objetivo"); B.append(("parrafo", _txt(s["objetivo"])))
    if _txt(s.get("alcance")):
        sec("Alcance"); B.append(("parrafo", _txt(s["alcance"])))
    if _filas(s.get("definiciones")):
        sec("Definiciones")
        B.append(("tabla", ["Término", "Definición"],
                  [[_txt(x.get("termino")), _txt(x.get("definicion"))] for x in _filas(s["definiciones"])], [3, 8]))
    if _filas(s.get("raci")):
        sec("Responsables (matriz RACI)")
        B.append(("tabla", ["Actividad", "Responsable (R)", "Rinde cuentas (A)", "Consultado (C)", "Informado (I)"],
                  [[_txt(x.get("actividad")), _txt(x.get("responsible")), _txt(x.get("accountable")),
                    _txt(x.get("consulted")), _txt(x.get("informed"))] for x in _filas(s["raci"])], [3.6, 2.2, 2.2, 2, 2]))
    if _filas(s.get("procedimiento")):
        sec("Procedimiento paso a paso")
        filas = []
        for x in _filas(s["procedimiento"]):
            accion = _txt(x.get("accion"))
            nombre = _txt(x.get("nombre"))
            filas.append([_txt(x.get("paso")), f"{nombre}\n{accion}".strip() if nombre else accion,
                          _txt(x.get("responsable")), _txt(x.get("evidencia")), _txt(x.get("control"))])
        B.append(("tabla", ["Paso", "Acción", "Responsable", "Evidencia", "Control"], filas, [0.7, 5.6, 2, 2.2, 2.2]))
    if _txt(s.get("frecuencia_deadlines")):
        sec("Frecuencia y plazos"); B.append(("parrafo", _txt(s["frecuencia_deadlines"])))
    sistemas = s.get("sistemas") or []
    if sistemas:
        sec("Sistemas y herramientas")
        if _filas(sistemas):
            B.append(("tabla", ["Sistema", "Uso", "Frecuencia"],
                      [[_txt(x.get("sistema")), _txt(x.get("uso")), _txt(x.get("frecuencia"))] for x in _filas(sistemas)], [3, 6.4, 1.8]))
        else:
            B.append(("vinetas", _lista(sistemas)))
    if _filas(s.get("documentos_relacionados")):
        sec("Documentos, reportes y formatos")
        B.append(("tabla", ["Documento", "Responsable", "Frecuencia", "Ubicación", "Retención"],
                  [[_txt(x.get("documento")), _txt(x.get("responsable")), _txt(x.get("frecuencia")),
                    _txt(x.get("ubicacion")), _txt(x.get("retencion"))] for x in _filas(s["documentos_relacionados"])], [3.4, 2.2, 1.8, 2, 1.8]))
    if _filas(s.get("evidencia_requerida")):
        sec("Evidencia requerida")
        B.append(("tabla", ["Evidencia", "Responsable", "Revisor", "Archivo", "Retención"],
                  [[_txt(x.get("evidencia")), _txt(x.get("responsable")), _txt(x.get("revisor")),
                    _txt(x.get("archivo")), _txt(x.get("retencion"))] for x in _filas(s["evidencia_requerida"])], [3.4, 2, 2, 2, 1.8]))
    if _filas(s.get("controles_clave")):
        sec("Controles clave")
        B.append(("tabla", ["Control", "Riesgo que mitiga", "Responsable", "Frecuencia", "Evidencia", "Acción correctiva"],
                  [[_txt(x.get("control")), _txt(x.get("riesgo")), _txt(x.get("responsable")), _txt(x.get("frecuencia")),
                    _txt(x.get("evidencia")), _txt(x.get("accion_correctiva"))] for x in _filas(s["controles_clave"])], [2.8, 2.4, 1.8, 1.5, 1.9, 2.2]))
    if _filas(s.get("kpis")):
        sec("Indicadores de cumplimiento (KPI)")
        B.append(("tabla", ["Indicador", "Meta"],
                  [[_txt(x.get("indicador") or x.get("kpi")), _txt(x.get("meta"))] for x in _filas(s["kpis"])], [7.5, 3.5]))
    if _lista(s.get("riesgos_mitigados")):
        sec("Riesgos mitigados"); B.append(("vinetas", _lista(s["riesgos_mitigados"])))
    if _filas(s.get("excepciones")):
        sec("Excepciones y escalamiento")
        B.append(("tabla", ["Excepción", "Escala a", "Aprueba", "Evidencia", "Tiempo máximo"],
                  [[_txt(x.get("excepcion")), _txt(x.get("responsable_escalar")), _txt(x.get("aprobador")),
                    _txt(x.get("evidencia")), _txt(x.get("tiempo_maximo"))] for x in _filas(s["excepciones"])], [3.4, 2, 2, 2.2, 1.6]))
    if _txt(s.get("archivo_retencion")):
        sec("Archivo y retención documental"); B.append(("parrafo", _txt(s["archivo_retencion"])))
    if _txt(s.get("entrenamiento")):
        sec("Entrenamiento requerido"); B.append(("parrafo", _txt(s["entrenamiento"])))
    if _filas(s.get("checklist")):
        sec("Lista de verificación")
        B.append(("tabla", ["#", "Punto de control", "Cumplido", "Comentarios"],
                  [[_txt(x.get("n")), _txt(x.get("punto")), _txt(x.get("cumplido")), _txt(x.get("comentarios"))]
                   for x in _filas(s["checklist"])], [0.7, 6.2, 1.5, 3]))
    if _lista(s.get("pendiente_confirmar")):
        sec("Puntos pendientes de confirmar"); B.append(("vinetas", _lista(s["pendiente_confirmar"])))
    if _filas(s.get("control_versiones")):
        sec("Control de versiones")
        B.append(("tabla", ["Versión", "Fecha", "Preparado por", "Revisado por", "Aprobado por", "Cambios"],
                  [[_txt(v.get("version")), _txt(v.get("fecha")), _txt(v.get("preparado_por")), _txt(v.get("revisado_por")),
                    _txt(v.get("aprobado_por")), _txt(v.get("cambios"))] for v in _filas(s["control_versiones"])],
                  [1.1, 1.5, 1.9, 1.9, 1.9, 4.6]))
    B.append(("firmas", ["Preparado por", "Revisado por", "Aprobado por", "Contraloría"]))
    return B


def _meta_doc(meta: dict) -> dict:
    return dict(meta, titulo_firmas="Revisión y aprobación")


def generar_pdf_sop(sop: dict, meta: dict) -> bytes:
    return render_pdf(construir_bloques_sop(sop, meta), _meta_doc(meta))


def generar_docx_sop(sop: dict, meta: dict) -> bytes:
    return render_docx(construir_bloques_sop(sop, meta), _meta_doc(meta))
