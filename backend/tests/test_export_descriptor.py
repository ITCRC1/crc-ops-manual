"""Descarga de descriptores de puesto en PDF y Word."""

import io

import pytest

pytestmark = pytest.mark.asyncio(loop_scope="session")

async def test_descarga_requiere_sesion(client):
    r = await client.get("/api/descriptores/00000000-0000-0000-0000-000000000000/export.pdf")
    assert r.status_code in (401, 403)


def test_documento_con_capa_smart():
    """La capa SMART se dibuja igual en PDF y en Word (sin depender de la base)."""
    from docx import Document

    from app.export.descriptor_documento import construir_bloques, generar_docx, generar_pdf

    smart = {
        "reporta_a": "JD-028 — Gerente Residente", "supervisa": ["Capitán de Saloneros"],
        "resumen_ejecutivo": "Dirige el restaurante.", "objetivo": "Servicio de lujo.",
        "responsabilidades_smart": [{"n": 1, "responsabilidad": "Controlar el beverage cost & <costos>.", "frecuencia": "Mensual",
                                     "evidencia": "Reporte", "kpi": "Beverage cost", "sop_relacionado": "FBS-0009"}],
        "funciones": {"diarias": ["Revisar cuentas"]},
        "kpis": [{"kpi": "Beverage cost", "meta": "≤ 33 %", "frecuencia": "Mensual", "fuente": "F&B Cost Report"}],
        "autoridad": [{"tipo_decision": "Cortesías", "puede_aprobar": "Sí", "debe_consultar": "-", "debe_escalar": "Gerente Residente"}],
        "sistemas": [{"sistema": "OPERA (PMS)", "uso": "Planeamiento", "frecuencia": "Diaria"}],
        "pendiente_confirmar": ["Metas por definir."],
        "control_versiones": [{"version": "V1.0", "fecha": "2026-12-03", "preparado_por": "Finanzas", "cambios": "Primera versión"}],
    }
    meta = {"codigo": "JD-099", "titulo": "Supervisor de Alimentos y Bebidas (Restaurante)", "estado": "borrador",
            "version": 1, "departamento": "Alimentos y Bebidas", "jefe_titulo": "Gerente Residente", "url": "https://x"}
    bloques = construir_bloques({"smart": smart}, meta)
    secciones = [b[1] for b in bloques if b[0] == "seccion"]
    assert secciones[0] == "1. Resumen ejecutivo" and any("Responsabilidades" in t for t in secciones)
    assert bloques[-1][0] == "firmas"
    assert generar_pdf({"smart": smart}, meta)[:5] == b"%PDF-"
    doc = Document(io.BytesIO(generar_docx({"smart": smart}, meta)))
    assert any(p.text == "JD-099 — Supervisor de Alimentos y Bebidas (Restaurante)" for p in doc.paragraphs)
    assert any("& <costos>" in c.text for t in doc.tables for r in t.rows for c in r.cells)


def test_sop_en_pdf_y_word():
    """Un SOP con capa SMART y uno sin ella salen en ambos formatos."""
    from docx import Document

    from app.export.sop_documento import generar_docx_sop, generar_pdf_sop

    smart = {
        "resumen_ejecutivo": "Resumen.", "objetivo": "Objetivo.", "alcance": "Alcance.",
        "definiciones": [{"termino": "PMS", "definicion": "Sistema"}],
        "raci": [{"actividad": "Recibir", "responsible": "Supervisor", "accountable": "Gerente", "consulted": "", "informed": ""}],
        "procedimiento": [{"paso": 1, "nombre": "Recepción", "accion": "Recibir al colaborador", "responsable": "Supervisor", "evidencia": "Checklist", "control": "Firma"}],
        "sistemas": ["OPERA"], "kpis": [{"indicador": "% de ingresos", "meta": "100%"}], "riesgos_mitigados": ["Riesgo"],
        "pendiente_confirmar": ["Algo"], "control_versiones": [{"version": "V1.0", "fecha": "2026-12-03", "cambios": "Inicial"}],
    }
    meta = {"codigo": "HR-0001", "titulo": "Inducción de Personal", "tipo": "sop", "estado": "borrador", "url": "https://x"}
    for datos in ({"smart": smart}, {"proposito": "P", "procedimiento": {"secciones": ["Paso"]}, "smart": None}):
        assert generar_pdf_sop(datos, meta)[:5] == b"%PDF-"
        doc = Document(io.BytesIO(generar_docx_sop(datos, meta)))
        textos = [p.text for p in doc.paragraphs]
        assert "PROCEDIMIENTO OPERATIVO ESTÁNDAR (SOP)" in textos and "HR-0001 — Inducción de Personal" in textos
