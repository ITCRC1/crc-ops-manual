"""Descarga de un Descriptor de Puesto en Word (.docx) o PDF, con la misma estructura en ambos.

El contenido se arma una sola vez como una lista de bloques (título, ficha, sección, párrafo,
viñetas, tabla, firmas) y cada formato los dibuja a su manera. Así Word y PDF salen iguales:
encabezado centrado, secciones numeradas, tablas con encabezado de color y espacio para firmas.

Refleja la versión vigente en la plataforma; no es el documento controlado (ese lo emite el
flujo de firma). Si el descriptor no está firmado, lleva un aviso de BORRADOR.
"""

import io
import re
from datetime import datetime
from xml.sax.saxutils import escape as _esc

ORG = "The Costa Rica Collection"
SUB = "Manual de Operaciones"
PETROL = "1F7A8C"
PETROL_OSCURO = "155E6D"
GRIS = "6B7A76"
FILA_ALTERNA = "F4F8F7"
BORDE = "C9D6D2"

ESTADOS = {
    "borrador": "Borrador", "en_revision": "En revisión", "en_firma": "En firma",
    "firmado": "Firmado", "rechazado": "Rechazado", "archivado": "Archivado",
}


# --------------------------------------------------------------------------- contenido

def _txt(v) -> str:
    if v is None:
        return ""
    if isinstance(v, list):
        return "; ".join(_txt(x) for x in v if _txt(x))
    return str(v).strip()


def _lista(v) -> list[str]:
    return [_txt(x) for x in (v or []) if _txt(x)]


def construir_bloques(d: dict, meta: dict) -> list[tuple]:
    """Devuelve los bloques del documento. `d` es el descriptor (campos base + `smart`)."""
    s = d.get("smart") or {}
    B: list[tuple] = []
    n = 0

    def sec(titulo):
        nonlocal n
        n += 1
        B.append(("seccion", f"{n}. {titulo}"))

    B.append(("encabezado", ORG, SUB))
    B.append(("titulo_doc", "DESCRIPTOR DE PUESTO"))
    B.append(("titulo", f"{meta['codigo']} — {meta['titulo']}"))
    supervisa = _lista(s.get("supervisa"))
    B.append(("ficha", [
        ("Código", meta["codigo"]),
        ("Puesto", meta["titulo"]),
        ("Departamento", meta.get("departamento") or "—"),
        ("Reporta a", _txt(s.get("reporta_a")) or meta.get("reporta_a") or "—"),
        ("Estado", ESTADOS.get(meta.get("estado"), meta.get("estado") or "—")),
        ("Versión", _txt((s.get("control_versiones") or [{}])[-1].get("version")) or f"v{meta.get('version', 1)}"),
        ("Fecha de emisión", datetime.now().strftime("%d/%m/%Y")),
    ]))
    B.append(("aviso", aviso_estado(meta)))

    if not s:  # sin capa SMART: campos base
        if _txt(d.get("proposito")):
            sec("Propósito del puesto"); B.append(("parrafo", _txt(d["proposito"])))
        if _lista(d.get("responsabilidades")):
            sec("Responsabilidades"); B.append(("vinetas", _lista(d["responsabilidades"])))
        if _txt(d.get("nivel_autoridad")):
            sec("Nivel de autoridad"); B.append(("parrafo", _txt(d["nivel_autoridad"])))
        if _lista(d.get("kpis")):
            sec("Indicadores de desempeño"); B.append(("vinetas", _lista(d["kpis"])))
        if _txt(d.get("requisitos")):
            sec("Requisitos"); B.append(("parrafo", _txt(d["requisitos"])))
        B.append(("firmas", meta.get("firmas") or _roles_descriptor(meta)))
        return B

    if _txt(s.get("resumen_ejecutivo")):
        sec("Resumen ejecutivo"); B.append(("parrafo", _txt(s["resumen_ejecutivo"])))
    if _txt(s.get("objetivo")):
        sec("Objetivo del puesto"); B.append(("parrafo", _txt(s["objetivo"])))
    if _txt(s.get("resumen_puesto")):
        sec("Descripción general"); B.append(("parrafo", _txt(s["resumen_puesto"])))
    if _txt(s.get("reporta_a")) or supervisa:
        sec("Línea de reporte")
        B.append(("subtitulo", "Reporta a"))
        B.append(("parrafo", _txt(s.get("reporta_a")) or "—"))
        if supervisa:
            B.append(("subtitulo", "Supervisa"))
            B.append(("vinetas", supervisa))

    R = s.get("responsabilidades_smart") or []
    if R:
        sec("Responsabilidades")
        B.append(("tabla", ["#", "Responsabilidad", "Frecuencia", "Evidencia", "Indicador", "SOP"],
                  [[_txt(r.get("n")), _txt(r.get("responsabilidad")), _txt(r.get("frecuencia")),
                    _txt(r.get("evidencia")), _txt(r.get("kpi")), _txt(r.get("sop_relacionado"))] for r in R],
                  [0.75, 5.1, 1.6, 2.4, 2.2, 1.45]))

    f = s.get("funciones") or {}
    if any(_lista(f.get(k)) for k in ("diarias", "semanales", "mensuales", "por_evento")):
        sec("Funciones por frecuencia")
        for k, t in (("diarias", "Diarias"), ("semanales", "Semanales"), ("mensuales", "Mensuales"), ("por_evento", "Por evento")):
            if _lista(f.get(k)):
                B.append(("subtitulo", t)); B.append(("vinetas", _lista(f[k])))

    K = s.get("kpis") or []
    if K:
        sec("Indicadores de desempeño (KPI)")
        B.append(("tabla", ["Indicador", "Meta", "Frecuencia", "Fuente"],
                  [[_txt(k.get("kpi")), _txt(k.get("meta")), _txt(k.get("frecuencia")), _txt(k.get("fuente"))] for k in K],
                  [5, 2.6, 1.6, 2.6]))

    A = s.get("autoridad") or []
    if A:
        sec("Autoridad y nivel de decisión")
        B.append(("tabla", ["Decisión", "Puede aprobar", "Debe consultar", "Debe escalar a"],
                  [[_txt(a.get("tipo_decision")), _txt(a.get("puede_aprobar")), _txt(a.get("debe_consultar")),
                    _txt(a.get("debe_escalar"))] for a in A], [3.4, 3, 2.2, 2.8]))

    RI, RE = s.get("relaciones_internas") or [], _lista(s.get("relaciones_externas"))
    if RI or RE:
        sec("Relaciones de trabajo")
        if RI:
            B.append(("subtitulo", "Internas"))
            B.append(("tabla", ["Área o puesto", "Motivo", "Frecuencia"],
                      [[_txt(x.get("area_puesto")), _txt(x.get("motivo")), _txt(x.get("frecuencia"))] for x in RI],
                      [3.4, 5.6, 1.8]))
        if RE:
            B.append(("subtitulo", "Externas")); B.append(("vinetas", RE))

    SI = [x for x in (s.get("sistemas") or []) if isinstance(x, dict)]
    if SI:
        sec("Sistemas y herramientas")
        B.append(("tabla", ["Sistema", "Uso", "Frecuencia"],
                  [[_txt(x.get("sistema")), _txt(x.get("uso")), _txt(x.get("frecuencia"))] for x in SI], [3, 6.4, 1.8]))

    SR = s.get("sops_relacionados") or []
    if SR:
        sec("Procedimientos (SOP) relacionados")
        B.append(("tabla", ["Código", "Procedimiento", "Rol del puesto"],
                  [[_txt(x.get("codigo_sop")), _txt(x.get("nombre_sop")), _txt(x.get("rol"))] for x in SR], [1.4, 6.4, 3]))

    req, ct, cc = _txt(s.get("experiencia_formacion")), _lista(s.get("competencias_tecnicas")), _lista(s.get("competencias_conductuales"))
    if req or ct or cc:
        sec("Perfil del puesto")
        if req:
            B.append(("subtitulo", "Formación y experiencia")); B.append(("parrafo", req))
        if ct:
            B.append(("subtitulo", "Competencias técnicas")); B.append(("vinetas", ct))
        if cc:
            B.append(("subtitulo", "Competencias conductuales")); B.append(("vinetas", cc))
    if _txt(s.get("horario_condiciones")):
        sec("Horario y condiciones de trabajo"); B.append(("parrafo", _txt(s["horario_condiciones"])))
    if _txt(s.get("perfil_exito")):
        sec("Perfil de éxito"); B.append(("parrafo", _txt(s["perfil_exito"])))
    if _lista(s.get("pendiente_confirmar")):
        sec("Puntos pendientes de confirmar"); B.append(("vinetas", _lista(s["pendiente_confirmar"])))
    CV = s.get("control_versiones") or []
    if CV:
        sec("Control de versiones")
        B.append(("tabla", ["Versión", "Fecha", "Preparado por", "Cambios"],
                  [[_txt(v.get("version")), _txt(v.get("fecha")), _txt(v.get("preparado_por")), _txt(v.get("cambios"))] for v in CV],
                  [1.1, 1.5, 2.4, 6.8]))
    B.append(("firmas", meta.get("firmas") or _roles_descriptor(meta)))
    return B


def _puesto(titulo: str | None) -> str | None:
    """'GERENTE DE OPERACIONES (Operations Manager)' -> 'Gerente de Operaciones'."""
    if not titulo:
        return None
    t = re.sub(r"\s*\(.*?\)\s*$", "", titulo).strip()
    if t.isupper():
        menores = {"de", "del", "la", "el", "y", "a", "en"}
        t = " ".join(w if w.startswith("(") else (w.lower() if i and w.lower() in menores else w.capitalize())
                     for i, w in enumerate(t.lower().split()))
    return t


def aviso_estado(meta: dict) -> str:
    """Aviso bajo la ficha: borrador, en firma o documento controlado (firmado)."""
    estado = meta.get("estado")
    if estado == "firmado":
        cuando = meta.get("fecha_firma") or ""
        return ("DOCUMENTO CONTROLADO — Aprobado mediante firma electrónica" + (f" el {cuando}" if cuando else "")
                + ". Esta versión no puede modificarse: cualquier cambio se hace en una nueva versión.")
    if estado == "en_firma":
        return ("EN PROCESO DE FIRMA — La línea de aprobación electrónica está en curso; el documento no "
                "puede modificarse mientras se firma. Plataforma: " + meta.get("url", ""))
    return ("BORRADOR PARA REVISIÓN — Este documento no está firmado ni es un documento "
            "controlado. La versión oficial vive en la plataforma: " + meta.get("url", ""))


def fila_firma(x, vacio: str) -> list[str]:
    """Una fila de la tabla de firmas: un rol (para firmar a mano) o una tupla
    (rol, nombre, firma, fecha) con la firma electrónica registrada."""
    if isinstance(x, (list, tuple)):
        return [x[0] or vacio, x[1] or vacio, x[2] or vacio, x[3] or vacio]
    return [x, vacio, vacio, vacio]


def _roles_descriptor(meta: dict) -> list[str]:
    roles = ["Colaborador que ocupa el puesto", f"Jefe inmediato ({_puesto(meta.get('jefe_titulo')) or 'por definir'})"]
    if meta.get("superior_titulo"):
        roles.append(f"Aprobación superior ({_puesto(meta['superior_titulo'])})")
    return roles + ["Recursos Humanos", "Contraloría"]


def _pie(meta: dict) -> str:
    # Corto a propósito: con títulos largos de SOP el pie no debe desbordar la página.
    return f"{meta['codigo']} · {ORG} · Generado el {datetime.now().strftime('%d/%m/%Y %H:%M')}"


# --------------------------------------------------------------------------- PDF

def generar_pdf(d: dict, meta: dict) -> bytes:
    return render_pdf(construir_bloques(d, meta), meta)


def render_pdf(bloques: list[tuple], meta: dict) -> bytes:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    ancho = letter[0] - 4 * cm
    c = lambda h: colors.HexColor("#" + h)  # noqa: E731
    ss = getSampleStyleSheet()
    st = {
        "org": ParagraphStyle("org", parent=ss["Normal"], fontName="Helvetica-Bold", fontSize=11, alignment=TA_CENTER, textColor=c(PETROL_OSCURO), leading=14),
        "sub": ParagraphStyle("sub", parent=ss["Normal"], fontSize=9, alignment=TA_CENTER, textColor=c(GRIS), leading=12),
        "tdoc": ParagraphStyle("tdoc", parent=ss["Normal"], fontName="Helvetica-Bold", fontSize=10, alignment=TA_CENTER, textColor=c(PETROL), leading=13, spaceBefore=10),
        "titulo": ParagraphStyle("titulo", parent=ss["Normal"], fontName="Helvetica-Bold", fontSize=16, alignment=TA_CENTER, textColor=c(PETROL_OSCURO), leading=20, spaceBefore=2, spaceAfter=10),
        "sec": ParagraphStyle("sec", parent=ss["Normal"], fontName="Helvetica-Bold", fontSize=12, textColor=c(PETROL_OSCURO), leading=15, spaceBefore=12, spaceAfter=5, keepWithNext=1),
        "subt": ParagraphStyle("subt", parent=ss["Normal"], fontName="Helvetica-Bold", fontSize=9.5, textColor=c(PETROL), leading=12, spaceBefore=5, spaceAfter=2, keepWithNext=1),
        "p": ParagraphStyle("p", parent=ss["Normal"], fontSize=9.5, leading=13.5, alignment=4),
        "li": ParagraphStyle("li", parent=ss["Normal"], fontSize=9.5, leading=13, leftIndent=12, bulletIndent=2),
        "th": ParagraphStyle("th", parent=ss["Normal"], fontName="Helvetica-Bold", fontSize=8, leading=10, textColor=colors.white),
        "td": ParagraphStyle("td", parent=ss["Normal"], fontSize=8, leading=10.5),
        "aviso": ParagraphStyle("aviso", parent=ss["Normal"], fontSize=8.5, leading=11, textColor=c("8A5A00"), alignment=TA_CENTER),
    }

    def P(t, k):
        return Paragraph(_esc(t or "—").replace("\n", "<br/>"), st[k])

    def tabla(cols, filas, pesos, cabecera=True):
        tot = sum(pesos)
        data = ([[Paragraph(_esc(x), st["th"]) for x in cols]] if cabecera else []) + [[P(v, "td") for v in f] for f in filas]
        t = Table(data, colWidths=[ancho * p / tot for p in pesos], repeatRows=1 if cabecera else 0)
        estilo = [("GRID", (0, 0), (-1, -1), 0.4, c(BORDE)), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                  ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                  ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]
        if cabecera:
            estilo += [("BACKGROUND", (0, 0), (-1, 0), c(PETROL)), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, c(FILA_ALTERNA)])]
        t.setStyle(TableStyle(estilo))
        return t

    el = []
    for b in bloques:
        k = b[0]
        if k == "encabezado":
            el += [P(b[1], "org"), P(b[2], "sub")]
        elif k == "titulo_doc":
            el.append(P(b[1], "tdoc"))
        elif k == "titulo":
            el.append(P(b[1], "titulo"))
        elif k == "ficha":
            t = Table([[Paragraph(f"<b>{_esc(a)}</b>", st["td"]), P(v, "td")] for a, v in b[1]],
                      colWidths=[ancho * 0.28, ancho * 0.72])
            t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, c(BORDE)), ("BACKGROUND", (0, 0), (0, -1), c(FILA_ALTERNA)),
                                   ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
            el.append(t)
        elif k == "aviso":
            t = Table([[P(b[1], "aviso")]], colWidths=[ancho])
            t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), c("FFF6E5")), ("BOX", (0, 0), (-1, -1), 0.7, c("E0B050")),
                                   ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
            el += [Spacer(1, 0.3 * cm), t]
        elif k == "seccion":
            el.append(P(b[1], "sec"))
        elif k == "subtitulo":
            el.append(P(b[1], "subt"))
        elif k == "parrafo":
            el.append(P(b[1], "p"))
        elif k == "vinetas":
            el += [Paragraph(_esc(x), st["li"], bulletText="•") for x in b[1]]
        elif k == "tabla":
            el.append(tabla(b[1], b[2], b[3]))
        elif k == "firmas":
            V = " "  # celda en blanco para firmar (sin guion)
            filas = [["Rol", "Nombre", "Firma", "Fecha"]] + [fila_firma(x, V) for x in b[1]]
            t = tabla(filas[0], filas[1:], [3.6, 3.2, 2.8, 1.6])
            t.setStyle(TableStyle([("TOPPADDING", (0, 1), (-1, -1), 14), ("BOTTOMPADDING", (0, 1), (-1, -1), 14)]))
            el.append(KeepTogether([P(meta.get("titulo_firmas", "Aprobación y recibido"), "sec"), t]))

    def pagina(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(c(GRIS))
        canvas.drawCentredString(letter[0] / 2, 1.2 * cm, _pie(meta))
        canvas.drawRightString(letter[0] - 2 * cm, 1.2 * cm, f"Página {doc.page}")
        canvas.restoreState()

    buf = io.BytesIO()
    SimpleDocTemplate(buf, pagesize=letter, topMargin=1.8 * cm, bottomMargin=2 * cm, leftMargin=2 * cm, rightMargin=2 * cm,
                      title=f"{meta['codigo']} {meta['titulo']}", author=ORG).build(el, onFirstPage=pagina, onLaterPages=pagina)
    return buf.getvalue()


# --------------------------------------------------------------------------- Word

def generar_docx(d: dict, meta: dict) -> bytes:
    return render_docx(construir_bloques(d, meta), meta)


def render_docx(bloques: list[tuple], meta: dict) -> bytes:
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    doc = Document()
    sec0 = doc.sections[0]
    sec0.page_width, sec0.page_height = Cm(21.59), Cm(27.94)  # carta
    for lado in ("left_margin", "right_margin"):
        setattr(sec0, lado, Cm(2))
    sec0.top_margin, sec0.bottom_margin = Cm(1.8), Cm(2)
    ancho = 21.59 - 4

    normal = doc.styles["Normal"]
    normal.font.name, normal.font.size = "Calibri", Pt(10)
    normal.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Calibri")
    normal.paragraph_format.space_after = Pt(4)
    for nombre, tam, color, antes in (("Heading 1", 13, PETROL_OSCURO, 14), ("Heading 2", 10.5, PETROL, 6)):
        h = doc.styles[nombre]
        h.font.name, h.font.size, h.font.bold = "Calibri", Pt(tam), True
        h.font.color.rgb = RGBColor.from_string(color)
        rf = h.element.get_or_add_rPr().get_or_add_rFonts()
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rf.set(qn(a), "Calibri")
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
            if rf.get(qn(a)) is not None:
                del rf.attrib[qn(a)]
        h.paragraph_format.space_before, h.paragraph_format.space_after = Pt(antes), Pt(4)
        h.paragraph_format.keep_with_next = True

    def sombrear(celda, color):
        tcPr = celda._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), color)
        tcPr.append(shd)

    def bordes(tabla):
        tblPr = tabla._tbl.tblPr
        b = OxmlElement("w:tblBorders")
        for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement(f"w:{lado}")
            e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), BORDE)
            b.append(e)
        tblPr.append(b)

    def no_partir(fila):
        trPr = fila._tr.get_or_add_trPr()
        e = OxmlElement("w:cantSplit"); e.set(qn("w:val"), "true"); trPr.append(e)

    def repetir_encabezado(fila):
        trPr = fila._tr.get_or_add_trPr()
        e = OxmlElement("w:tblHeader"); e.set(qn("w:val"), "true"); trPr.append(e)

    def texto_celda(celda, t, negrita=False, blanco=False, tam=8.5):
        celda.text = ""
        par = celda.paragraphs[0]
        par.paragraph_format.space_after = Pt(0)
        run = par.add_run(t or "—")
        run.font.size, run.bold = Pt(tam), negrita
        if blanco:
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    def parrafo(t, tam=10, negrita=False, color=None, centro=False, antes=0, despues=4, justificado=False):
        par = doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER if centro else (WD_ALIGN_PARAGRAPH.JUSTIFY if justificado else None)
        par.paragraph_format.space_before, par.paragraph_format.space_after = Pt(antes), Pt(despues)
        run = par.add_run(t)
        run.font.size, run.bold = Pt(tam), negrita
        if color:
            run.font.color.rgb = RGBColor.from_string(color)
        return par

    def tabla(cols, filas, pesos, alto=None):
        t = doc.add_table(rows=1, cols=len(cols))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        bordes(t)
        tot = sum(pesos)
        anchos = [Cm(ancho * p / tot) for p in pesos]
        for i, x in enumerate(cols):
            texto_celda(t.rows[0].cells[i], x, negrita=True, blanco=True)
            sombrear(t.rows[0].cells[i], PETROL)
            # El encabezado no queda solo al pie de una página: va con la primera fila.
            t.rows[0].cells[i].paragraphs[0].paragraph_format.keep_with_next = True
        repetir_encabezado(t.rows[0])
        for j, f in enumerate(filas):
            celdas = t.add_row().cells
            for i, v in enumerate(f):
                texto_celda(celdas[i], v)
                if j % 2 == 1:
                    sombrear(celdas[i], FILA_ALTERNA)
            if alto:
                t.rows[-1].height = alto
        for fila in t.rows:
            no_partir(fila)
            for i, celda in enumerate(fila.cells):
                celda.width = anchos[i]
        doc.add_paragraph().paragraph_format.space_after = Pt(2)
        return t

    for b in bloques:
        k = b[0]
        if k == "encabezado":
            parrafo(b[1], 11, True, PETROL_OSCURO, True, despues=0)
            parrafo(b[2], 9, False, GRIS, True, despues=0)
        elif k == "titulo_doc":
            parrafo(b[1], 10, True, PETROL, True, antes=10, despues=0)
        elif k == "titulo":
            parrafo(b[1], 16, True, PETROL_OSCURO, True, despues=10)
        elif k == "ficha":
            t = doc.add_table(rows=0, cols=2)
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            t.autofit = False
            bordes(t)
            for a, v in b[1]:
                celdas = t.add_row().cells
                texto_celda(celdas[0], a, negrita=True, tam=9); sombrear(celdas[0], FILA_ALTERNA)
                texto_celda(celdas[1], v, tam=9)
            for fila in t.rows:
                fila.cells[0].width, fila.cells[1].width = Cm(ancho * 0.28), Cm(ancho * 0.72)
            doc.add_paragraph().paragraph_format.space_after = Pt(2)
        elif k == "aviso":
            t = doc.add_table(rows=1, cols=1)
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            celda = t.rows[0].cells[0]
            sombrear(celda, "FFF6E5")
            texto_celda(celda, b[1], tam=8.5)
            celda.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            celda.paragraphs[0].runs[0].font.color.rgb = RGBColor.from_string("8A5A00")
            doc.add_paragraph().paragraph_format.space_after = Pt(2)
        elif k == "seccion":
            doc.add_heading(b[1], level=1)
        elif k == "subtitulo":
            doc.add_heading(b[1], level=2)
        elif k == "parrafo":
            parrafo(b[1], justificado=True)
        elif k == "vinetas":
            for x in b[1]:
                par = doc.add_paragraph(x, style="List Bullet")
                par.paragraph_format.space_after = Pt(2)
        elif k == "tabla":
            tabla(b[1], b[2], b[3])
        elif k == "firmas":
            doc.add_heading(meta.get("titulo_firmas", "Aprobación y recibido"), level=1)
            tabla(["Rol", "Nombre", "Firma", "Fecha"], [fila_firma(x, " ") for x in b[1]],
                  [3.6, 3.2, 2.8, 1.6], alto=Cm(1.2))

    # Pie de página centrado con número de página.
    pie = sec0.footer.paragraphs[0]
    pie.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = pie.add_run(_pie(meta) + " · Página ")
    r.font.size, r.font.color.rgb = Pt(7.5), RGBColor.from_string(GRIS)
    for tipo, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        run = pie.add_run()
        run.font.size = Pt(7.5)
        if tipo:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tipo); run._r.append(e)
        else:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt; run._r.append(e)

    doc.core_properties.title = f"{meta['codigo']} {meta['titulo']}"
    doc.core_properties.author = ORG
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
