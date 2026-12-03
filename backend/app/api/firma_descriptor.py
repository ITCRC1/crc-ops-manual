"""Línea de aprobación electrónica de los descriptores de puesto.

Mismo modelo que los SOPs: se designan los firmantes en orden (con su rol: colaborador, jefe
inmediato, aprobación superior, Recursos Humanos, Contraloría), se envía a firma y cada uno firma
volviendo a escribir su contraseña. Con la última firma obligatoria el descriptor pasa a
'firmado', se emite el PDF controlado (guardado en la base, con hash SHA-256) y la versión queda
bloqueada: cualquier cambio exige abrir una versión nueva.
"""

import hashlib
import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel
from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import UsuarioActual, get_current_user, require_rol
from app.core.db import get_db
from app.core.rate_limit import limite_firma
from app.models.base import EstadoDocumento, RolUsuario
from app.models.puesto import (
    DescriptorPuestoMaster,
    DocumentoControladoDescriptor,
    FirmaDescriptor,
    FirmanteDescriptor,
)
from app.models.usuarios import Usuario
from app.schemas.firma import FirmanteCrear, FirmanteOut, FirmarRequest, RechazarRequest
from app.services.auditoria import auditar
from app.services.fechas import fecha_cr
from app.services.linea_aprobacion import filas_firmas, verificar_clave

router = APIRouter(prefix="/api/descriptores", tags=["firma-descriptores"])
editor = require_rol(RolUsuario.editor_corporativo, RolUsuario.super_admin)
ANTES_DE_FIRMA = {EstadoDocumento.borrador, EstadoDocumento.en_revision, EstadoDocumento.rechazado}


class PendienteDescriptor(BaseModel):
    id: uuid.UUID
    codigo: str
    titulo: str
    version_actual: int
    rol_firma: str | None = None


class DocumentoControladoDescriptorOut(BaseModel):
    version: int
    hash_pdf: str
    fecha_firma: datetime


async def _get(db: AsyncSession, desc_id: uuid.UUID) -> DescriptorPuestoMaster:
    d = (await db.execute(select(DescriptorPuestoMaster).where(DescriptorPuestoMaster.id == desc_id))).scalar_one_or_none()
    if not d or d.eliminado_en is not None:
        raise HTTPException(status_code=404, detail="Descriptor no encontrado")
    return d


async def _firmantes(db, desc_id) -> list[FirmanteDescriptor]:
    return list((await db.execute(
        select(FirmanteDescriptor).where(FirmanteDescriptor.descriptor_id == desc_id).order_by(FirmanteDescriptor.orden)
    )).scalars())


async def _firmas(db, d) -> list[FirmaDescriptor]:
    return list((await db.execute(select(FirmaDescriptor).where(
        FirmaDescriptor.descriptor_id == d.id, FirmaDescriptor.version == d.version_actual))).scalars())


@router.get("/pendientes-firma", response_model=list[PendienteDescriptor])
async def pendientes_firma(
    db: AsyncSession = Depends(get_db), actual: UsuarioActual = Depends(get_current_user),
) -> list[PendienteDescriptor]:
    """Descriptores en firma donde al usuario le toca firmar (ya firmaron los de orden anterior)."""
    mios = list((await db.execute(select(FirmanteDescriptor).where(FirmanteDescriptor.usuario_id == actual.id))).scalars())
    out = []
    for f in mios:
        d = await _get(db, f.descriptor_id)
        if d.estado != EstadoDocumento.en_firma:
            continue
        firmas = await _firmas(db, d)
        firmados = {fi.usuario_id for fi in firmas}
        if actual.id in firmados:
            continue
        antes = [x for x in await _firmantes(db, d.id) if x.obligatorio and x.orden < f.orden and x.usuario_id not in firmados]
        if antes:
            continue
        out.append(PendienteDescriptor(id=d.id, codigo=d.codigo, titulo=d.titulo, version_actual=d.version_actual, rol_firma=f.rol_firma))
    return sorted(out, key=lambda x: x.codigo)


@router.get("/{desc_id}/firmantes", response_model=list[FirmanteOut])
async def listar_firmantes(
    desc_id: uuid.UUID, db: AsyncSession = Depends(get_db), _: UsuarioActual = Depends(get_current_user),
):
    d = await _get(db, desc_id)
    firmados = {fi.usuario_id: fi.fecha_hora for fi in await _firmas(db, d)}
    return [FirmanteOut(id=f.id, usuario_id=f.usuario_id, orden=f.orden, obligatorio=f.obligatorio,
                        firmado=f.usuario_id in firmados, rol_firma=f.rol_firma, fecha_firma=firmados.get(f.usuario_id))
            for f in await _firmantes(db, desc_id)]


@router.post("/{desc_id}/firmantes", response_model=FirmanteOut, status_code=201)
async def designar_firmante(
    desc_id: uuid.UUID, datos: FirmanteCrear, request: Request,
    db: AsyncSession = Depends(get_db), actual: UsuarioActual = Depends(editor),
):
    d = await _get(db, desc_id)
    if d.estado not in ANTES_DE_FIRMA:
        raise HTTPException(status_code=409, detail="La línea de aprobación se arma antes de enviar a firma.")
    u = (await db.execute(select(Usuario).where(Usuario.id == datos.usuario_id))).scalar_one_or_none()
    if not u or not u.activo:
        raise HTTPException(status_code=404, detail="Usuario firmante no encontrado")
    if any(f.usuario_id == datos.usuario_id for f in await _firmantes(db, desc_id)):
        raise HTTPException(status_code=409, detail="Esa persona ya está en la línea de aprobación.")
    f = FirmanteDescriptor(descriptor_id=desc_id, usuario_id=datos.usuario_id, orden=datos.orden,
                           obligatorio=datos.obligatorio, rol_firma=(datos.rol_firma or "").strip() or None)
    db.add(f)
    auditar(db, actual.id, "descriptor_puesto_master", d.id, "designar_firmante",
            {"usuario_id": str(datos.usuario_id), "rol": f.rol_firma}, request.client.host)
    await db.commit()
    await db.refresh(f)
    return FirmanteOut(id=f.id, usuario_id=f.usuario_id, orden=f.orden, obligatorio=f.obligatorio,
                       firmado=False, rol_firma=f.rol_firma)


@router.delete("/{desc_id}/firmantes/{firmante_id}", status_code=204)
async def quitar_firmante(
    desc_id: uuid.UUID, firmante_id: uuid.UUID, request: Request,
    db: AsyncSession = Depends(get_db), actual: UsuarioActual = Depends(editor),
):
    d = await _get(db, desc_id)
    if d.estado not in ANTES_DE_FIRMA:
        raise HTTPException(status_code=409, detail="La línea de aprobación no se cambia mientras se firma.")
    f = (await db.execute(select(FirmanteDescriptor).where(
        FirmanteDescriptor.id == firmante_id, FirmanteDescriptor.descriptor_id == desc_id))).scalar_one_or_none()
    if not f:
        raise HTTPException(status_code=404, detail="Firmante no encontrado")
    await db.delete(f)
    auditar(db, actual.id, "descriptor_puesto_master", d.id, "quitar_firmante", {"usuario_id": str(f.usuario_id)}, request.client.host)
    await db.commit()


@router.post("/{desc_id}/enviar-firma", status_code=204)
async def enviar_firma(
    desc_id: uuid.UUID, request: Request,
    db: AsyncSession = Depends(get_db), actual: UsuarioActual = Depends(editor),
):
    d = await _get(db, desc_id)
    if d.estado not in ANTES_DE_FIRMA:
        raise HTTPException(status_code=409, detail=f"No se puede enviar a firma un descriptor en estado '{d.estado.value}'.")
    if not [f for f in await _firmantes(db, desc_id) if f.obligatorio]:
        raise HTTPException(status_code=409, detail="Armá la línea de aprobación: al menos un firmante obligatorio.")
    anterior = d.estado
    d.estado = EstadoDocumento.en_firma
    auditar(db, actual.id, "descriptor_puesto_master", d.id, f"estado:{anterior.value}->en_firma", ip=request.client.host)
    await db.commit()


@router.post("/{desc_id}/firmar", dependencies=[Depends(limite_firma)])
async def firmar(
    desc_id: uuid.UUID, datos: FirmarRequest, request: Request,
    db: AsyncSession = Depends(get_db), actual: UsuarioActual = Depends(get_current_user),
):
    d = await _get(db, desc_id)
    if d.estado != EstadoDocumento.en_firma:
        raise HTTPException(status_code=409, detail="El descriptor no está en proceso de firma.")
    firmantes = await _firmantes(db, desc_id)
    yo = next((f for f in firmantes if f.usuario_id == actual.id), None)
    if not yo:
        raise HTTPException(status_code=403, detail="No sos firmante designado de este descriptor.")
    verificar_clave(actual.usuario, datos.password)
    firmas = await _firmas(db, d)
    firmados = {fi.usuario_id for fi in firmas}
    if actual.id in firmados:
        raise HTTPException(status_code=409, detail="Ya firmaste este descriptor.")
    if [f for f in firmantes if f.obligatorio and f.orden < yo.orden and f.usuario_id not in firmados]:
        raise HTTPException(status_code=409, detail="Aún faltan firmas de orden anterior.")
    db.add(FirmaDescriptor(descriptor_id=d.id, version=d.version_actual, usuario_id=actual.id,
                           fecha_hora=datetime.now(UTC), metodo=datos.metodo, ip=request.client.host))
    await db.flush()
    firmas = await _firmas(db, d)
    firmados = {fi.usuario_id for fi in firmas}
    completo = all(f.usuario_id in firmados for f in firmantes if f.obligatorio)
    if completo:
        await _emitir(db, d, firmantes, firmas, actual)
    auditar(db, actual.id, "descriptor_puesto_master", d.id, "firma", {"version": d.version_actual}, request.client.host)
    await db.commit()
    return {"firmado": True, "documento_controlado": completo}


async def _emitir(db, d, firmantes, firmas, actual):
    """Emite el PDF controlado de la versión, lo guarda en la base y bloquea el descriptor."""
    from app.api.descriptores import _documento
    from app.export.descriptor_documento import generar_pdf

    ahora = datetime.now(UTC)
    datos, meta = await _documento(db, d.id, actual)
    meta.update(estado="firmado", fecha_firma=fecha_cr(ahora), firmas=await filas_firmas(db, firmantes, firmas))
    pdf = generar_pdf(datos, meta)
    hash_pdf = hashlib.sha256(pdf).hexdigest()
    for fi in firmas:
        fi.hash_pdf = hash_pdf
    await db.execute(update(DocumentoControladoDescriptor).where(
        DocumentoControladoDescriptor.descriptor_id == d.id, DocumentoControladoDescriptor.es_vigente.is_(True)
    ).values(es_vigente=False))
    db.add(DocumentoControladoDescriptor(descriptor_id=d.id, version=d.version_actual, pdf_contenido=pdf,
                                         hash_pdf=hash_pdf, fecha_firma=ahora, es_vigente=True))
    d.estado = EstadoDocumento.firmado


@router.post("/{desc_id}/rechazar", status_code=204, dependencies=[Depends(limite_firma)])
async def rechazar(
    desc_id: uuid.UUID, datos: RechazarRequest, request: Request,
    db: AsyncSession = Depends(get_db), actual: UsuarioActual = Depends(get_current_user),
):
    """Un firmante rechaza con comentario: el descriptor vuelve a 'rechazado' para corregirlo y se
    anulan las firmas parciales de esta versión."""
    if not datos.comentario.strip():
        raise HTTPException(status_code=422, detail="El comentario de rechazo es obligatorio.")
    d = await _get(db, desc_id)
    if d.estado != EstadoDocumento.en_firma:
        raise HTTPException(status_code=409, detail="El descriptor no está en proceso de firma.")
    if not any(f.usuario_id == actual.id for f in await _firmantes(db, desc_id)):
        raise HTTPException(status_code=403, detail="No sos firmante designado de este descriptor.")
    await db.execute(delete(FirmaDescriptor).where(
        FirmaDescriptor.descriptor_id == desc_id, FirmaDescriptor.version == d.version_actual))
    d.estado = EstadoDocumento.rechazado
    auditar(db, actual.id, "descriptor_puesto_master", d.id, "rechazo",
            {"comentario": datos.comentario, "version": d.version_actual}, request.client.host)
    await db.commit()


@router.get("/{desc_id}/documento-controlado", response_model=DocumentoControladoDescriptorOut)
async def documento_controlado(
    desc_id: uuid.UUID, db: AsyncSession = Depends(get_db), _: UsuarioActual = Depends(get_current_user),
):
    doc = (await db.execute(select(DocumentoControladoDescriptor).where(
        DocumentoControladoDescriptor.descriptor_id == desc_id, DocumentoControladoDescriptor.es_vigente.is_(True)
    ))).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="No hay documento controlado vigente.")
    return DocumentoControladoDescriptorOut(version=doc.version, hash_pdf=doc.hash_pdf, fecha_firma=doc.fecha_firma)


@router.get("/{desc_id}/documento-controlado/descargar")
async def descargar_documento_controlado(
    desc_id: uuid.UUID, db: AsyncSession = Depends(get_db), actual: UsuarioActual = Depends(get_current_user),
):
    d = await _get(db, desc_id)
    doc = (await db.execute(select(DocumentoControladoDescriptor).where(
        DocumentoControladoDescriptor.descriptor_id == desc_id, DocumentoControladoDescriptor.es_vigente.is_(True)
    ))).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="No hay documento controlado vigente.")
    auditar(db, actual.id, "descriptor_puesto_master", d.id, "descarga_controlado", {"version": doc.version})
    await db.commit()
    return Response(content=doc.pdf_contenido, media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="{d.codigo}_v{doc.version}_firmado.pdf"'})
