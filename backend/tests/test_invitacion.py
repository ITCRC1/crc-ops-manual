"""Pruebas del acceso por link de invitación: el admin genera el link, el usuario define su
contraseña con él y entra; el link es de un solo uso y solo el super_admin lo genera."""

import uuid

import pytest
from sqlalchemy import delete, select

pytestmark = pytest.mark.asyncio(loop_scope="session")

ADMIN_EMAIL = "Finance@thecostaricacollection.com"
ADMIN_PASS = "CambiarCRC2026!"


async def _headers(client, email=ADMIN_EMAIL, password=ADMIN_PASS):
    r = await client.post("/api/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


async def _borrar(email: str) -> None:
    from app.core.db import AsyncSessionLocal
    from app.models.auditoria import RegistroAuditoria
    from app.models.invitacion import InvitacionAcceso
    from app.models.usuarios import RolUsuarioAsignado, Usuario

    async with AsyncSessionLocal() as db:
        u = (await db.execute(select(Usuario).where(Usuario.email == email))).scalar_one_or_none()
        if u:
            await db.execute(delete(InvitacionAcceso).where(InvitacionAcceso.usuario_id == u.id))
            await db.execute(delete(RolUsuarioAsignado).where(RolUsuarioAsignado.usuario_id == u.id))
            await db.execute(delete(RegistroAuditoria).where(RegistroAuditoria.entidad_id == u.id))
            await db.execute(delete(Usuario).where(Usuario.id == u.id))
            await db.commit()


async def test_flujo_completo_de_invitacion(client):
    h = await _headers(client)
    email = f"invitado.{uuid.uuid4().hex[:8]}@test.crc"
    try:
        # Alta SIN contraseña: el usuario todavía no puede entrar.
        r = await client.post(
            "/api/usuarios",
            json={"nombre": "Invitado Prueba", "email": email, "roles": [{"rol": "lector"}]},
            headers=h,
        )
        assert r.status_code == 201, r.text
        uid = r.json()["id"]

        # El admin genera el link.
        r = await client.post(f"/api/usuarios/{uid}/invitacion", headers=h)
        assert r.status_code == 200, r.text
        token_viejo = r.json()["token"]

        # Generar otro anula el anterior.
        r = await client.post(f"/api/usuarios/{uid}/invitacion", headers=h)
        token = r.json()["token"]
        assert token != token_viejo
        assert (await client.get(f"/api/auth/invitacion/{token_viejo}")).status_code == 404

        # El link vigente dice a nombre de quién está (público, sin sesión).
        r = await client.get(f"/api/auth/invitacion/{token}")
        assert r.status_code == 200, r.text
        assert r.json() == {"nombre": "Invitado Prueba", "email": email}

        # Contraseña corta -> 422; el link sigue vigente.
        r = await client.post("/api/auth/aceptar-invitacion", json={"token": token, "password": "corta"})
        assert r.status_code == 422

        # Acepta: queda con sesión y con SU rol (lector), no más.
        r = await client.post(
            "/api/auth/aceptar-invitacion", json={"token": token, "password": "ClaveNueva2026!"}
        )
        assert r.status_code == 200, r.text
        hu = {"Authorization": f"Bearer {r.json()['access_token']}"}
        me = await client.get("/api/auth/me", headers=hu)
        assert me.status_code == 200
        assert me.json()["email"] == email
        assert [x["rol"] for x in me.json()["roles"]] == ["lector"]

        # Un lector no puede generar links.
        assert (await client.post(f"/api/usuarios/{uid}/invitacion", headers=hu)).status_code == 403

        # Un solo uso: el mismo link ya no sirve ni para ver ni para aceptar.
        assert (await client.get(f"/api/auth/invitacion/{token}")).status_code == 404
        r = await client.post(
            "/api/auth/aceptar-invitacion", json={"token": token, "password": "OtraClave2026!"}
        )
        assert r.status_code == 404

        # Y entra con correo + la contraseña que definió (sin importar mayúsculas del correo).
        await _headers(client, email.upper(), "ClaveNueva2026!")
    finally:
        await _borrar(email)


async def test_link_inexistente_y_sin_permiso(client):
    assert (await client.get("/api/auth/invitacion/" + "x" * 43)).status_code == 404
    r = await client.post(
        "/api/auth/aceptar-invitacion", json={"token": "x" * 43, "password": "ClaveNueva2026!"}
    )
    assert r.status_code == 404
    # Sin sesión no se generan links.
    r = await client.post(f"/api/usuarios/{uuid.uuid4()}/invitacion")
    assert r.status_code in (401, 403)


async def test_usuario_inactivo_no_recibe_ni_usa_link(client):
    h = await _headers(client)
    email = f"inactivo.{uuid.uuid4().hex[:8]}@test.crc"
    try:
        r = await client.post(
            "/api/usuarios",
            json={"nombre": "Inactivo Prueba", "email": email, "roles": [{"rol": "lector"}]},
            headers=h,
        )
        uid = r.json()["id"]
        token = (await client.post(f"/api/usuarios/{uid}/invitacion", headers=h)).json()["token"]
        r = await client.patch(f"/api/usuarios/{uid}", json={"activo": False}, headers=h)
        assert r.status_code == 200, r.text
        # Desactivado: el link pendiente deja de servir y no se le puede generar otro.
        assert (await client.get(f"/api/auth/invitacion/{token}")).status_code == 404
        assert (await client.post(f"/api/usuarios/{uid}/invitacion", headers=h)).status_code == 409
    finally:
        await _borrar(email)
